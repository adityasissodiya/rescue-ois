/*
 * The set-up of the two connectors is copied from PolicyMonitorEndToEndTest of Eclipse Tractus-X EDC 0.13.0
 * (Apache License 2.0, https://www.apache.org/licenses/LICENSE-2.0). The rest was written for a study of contract clauses.
 *
 * SPDX-License-Identifier: Apache-2.0
 */

package org.eclipse.tractusx.edc.tests.policy;

import jakarta.json.Json;
import jakarta.json.JsonObject;
import org.eclipse.edc.connector.controlplane.contract.spi.types.negotiation.ContractNegotiation;
import org.eclipse.edc.connector.controlplane.services.spi.contractnegotiation.ContractNegotiationService;
import org.eclipse.edc.connector.controlplane.services.spi.policydefinition.PolicyDefinitionService;
import org.eclipse.edc.connector.controlplane.services.spi.transferprocess.TransferProcessService;
import org.eclipse.edc.connector.controlplane.transfer.spi.types.TransferProcess;
import org.eclipse.edc.jsonld.spi.JsonLd;
import org.eclipse.edc.junit.annotations.EndToEndTest;
import org.eclipse.edc.junit.extensions.RuntimeExtension;
import org.eclipse.edc.policy.engine.spi.plan.step.AtomicConstraintStep;
import org.eclipse.edc.policy.engine.spi.plan.step.ConstraintStep;
import org.eclipse.edc.policy.engine.spi.plan.step.MultiplicityConstraintStep;
import org.eclipse.edc.policy.engine.spi.plan.step.RuleStep;
import org.eclipse.edc.policy.model.AtomicConstraint;
import org.eclipse.edc.policy.model.Constraint;
import org.eclipse.edc.policy.model.MultiplicityConstraint;
import org.eclipse.edc.policy.model.Policy;
import org.eclipse.edc.policy.model.Rule;
import org.eclipse.edc.spi.entity.StatefulEntity;
import org.eclipse.edc.spi.query.QuerySpec;
import org.eclipse.tractusx.edc.tests.participant.TransferParticipant;
import org.eclipse.tractusx.edc.tests.runtimes.PostgresExtension;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Order;
import org.junit.jupiter.api.extension.RegisterExtension;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.Arguments;
import org.junit.jupiter.params.provider.MethodSource;

import java.io.IOException;
import java.io.StringReader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.time.Duration;
import java.time.Instant;
import java.time.temporal.ChronoUnit;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.function.Supplier;
import java.util.stream.Stream;

import static jakarta.json.Json.createObjectBuilder;
import static org.eclipse.edc.jsonld.spi.JsonLdKeywords.TYPE;
import static org.eclipse.edc.spi.constants.CoreConstants.EDC_NAMESPACE;
import static org.eclipse.tractusx.edc.tests.TestRuntimeConfiguration.CONSUMER_BPN;
import static org.eclipse.tractusx.edc.tests.TestRuntimeConfiguration.CONSUMER_DID;
import static org.eclipse.tractusx.edc.tests.TestRuntimeConfiguration.CONSUMER_NAME;
import static org.eclipse.tractusx.edc.tests.TestRuntimeConfiguration.DSP_2025;
import static org.eclipse.tractusx.edc.tests.TestRuntimeConfiguration.DSP_2025_PATH;
import static org.eclipse.tractusx.edc.tests.TestRuntimeConfiguration.PROVIDER_BPN;
import static org.eclipse.tractusx.edc.tests.TestRuntimeConfiguration.PROVIDER_DID;
import static org.eclipse.tractusx.edc.tests.TestRuntimeConfiguration.PROVIDER_NAME;
import static org.eclipse.tractusx.edc.tests.helpers.PolicyHelperFunctions.emptyPolicy;
import static org.eclipse.tractusx.edc.tests.runtimes.Runtimes.pgRuntime;
import static org.junit.jupiter.api.Assumptions.assumeTrue;

/**
 * Two complete connectors and many contracts that differ in one clause: what happens between the offer and the running
 * delivery, and what is each side told?
 * <p>
 * The test does not know what should happen. It writes down what it sees, one line per event, in build/clause-lifecycle.tsv.
 * It fails only when it could not look, for example when a negotiation reaches no end in time.
 */
@EndToEndTest
public class ClauseLifecycleEndToEndTest {

    private static final Duration PATIENCE = Duration.ofSeconds(90);
    private static final Path LOG = Path.of("build", "clause-lifecycle.tsv");
    private static final String RUN = Instant.now().truncatedTo(ChronoUnit.SECONDS).toString();

    private static final TransferParticipant CONSUMER = TransferParticipant.Builder.newInstance()
            .name(CONSUMER_NAME)
            .id(CONSUMER_DID)
            .bpn(CONSUMER_BPN)
            .protocol(DSP_2025)
            .protocolVersionPath(DSP_2025_PATH)
            .build();

    private static final TransferParticipant PROVIDER = TransferParticipant.Builder.newInstance()
            .name(PROVIDER_NAME)
            .id(PROVIDER_DID)
            .bpn(PROVIDER_BPN)
            .protocol(DSP_2025)
            .protocolVersionPath(DSP_2025_PATH)
            .build();

    @RegisterExtension
    @Order(0)
    private static final PostgresExtension POSTGRES = new PostgresExtension(CONSUMER.getName(), PROVIDER.getName());

    @RegisterExtension
    private static final RuntimeExtension CONSUMER_RUNTIME = pgRuntime(CONSUMER, POSTGRES);

    @RegisterExtension
    private static final RuntimeExtension PROVIDER_RUNTIME = pgRuntime(PROVIDER, POSTGRES);

    static Stream<Arguments> first() throws IOException {
        return contracts("first");
    }

    static Stream<Arguments> every() throws IOException {
        return contracts("every");
    }

    static Stream<Arguments> official() throws IOException {
        return contracts("official");
    }

    /** The contracts lie in src/test/resources, so that every tool uses the same ones. */
    private static Stream<Arguments> contracts(String group) throws IOException {
        var file = group.equals("official") ? "/official-examples.json" : "/clause-contracts.json";
        try (var in = ClauseLifecycleEndToEndTest.class.getResourceAsStream(file)) {
            if (in == null) {
                return Stream.of(Arguments.of("none", "src/test/resources" + file + " is missing", ""));
            }
            var text = new String(in.readAllBytes(), StandardCharsets.UTF_8);
            return Json.createReader(new StringReader(text)).readArray().stream().map(v -> v.asJsonObject())
                    .filter(c -> c.getString("group").equals(group))
                    .map(c -> Arguments.of(c.getString("id"), c.getString("text"), c.getJsonObject("contract").toString()))
                    .toList().stream();
        }
    }

    @BeforeEach
    void setup() {
        CONSUMER.setJsonLd(CONSUMER_RUNTIME.getService(JsonLd.class));
    }

    /** The decisive experiment: a control, two contracts that differ from it in one clause, and a control for the monitor. */
    @ParameterizedTest(name = "contract {0}: {1}")
    @MethodSource("first")
    void fourContracts(String id, String text, String contract) throws Exception {
        observe(id, contract, Duration.ofSeconds(60));
    }

    /** One contract for each other clause of the standard. The monitor looks every 5 seconds in this set-up. */
    @ParameterizedTest(name = "contract {0}: {1}")
    @MethodSource("every")
    void everyClause(String id, String text, String contract) throws Exception {
        observe(id, contract, Duration.ofSeconds(20));
    }

    /** The worked examples of the official guidance. Its text is protected, so the file has to be made first: engine-only/official_examples.py. */
    @ParameterizedTest(name = "contract {0}: {1}")
    @MethodSource("official")
    void officialExamples(String id, String text, String contract) throws Exception {
        assumeTrue(!id.equals("none"), text);
        observe(id, contract, Duration.ofSeconds(20));
    }

    private void observe(String id, String contract, Duration watchDelivery) throws Exception {
        var soon = Instant.now().plusSeconds(30).truncatedTo(ChronoUnit.SECONDS).toString();
        var policy = Json.createReader(new StringReader(contract.replace("NOW+30s", soon))).readObject();
        var assetId = UUID.randomUUID().toString();
        PROVIDER.createAsset(assetId, Map.of(), Map.of(
                "name", "transfer-test",
                "baseUrl", "http://localhost:8080",
                "type", "HttpData",
                "contentType", "application/json",
                "proxyQueryParams", "true"));
        String policyId;
        try {
            policyId = PROVIDER.createPolicyDefinition(policy);
        } catch (AssertionError e) {
            note(id, "provider", "offer", "not created because: " + e.getMessage());
            note(id, "both", "outcome", "the offer cannot be created");
            return;
        }
        PROVIDER.createContractDefinition(assetId, UUID.randomUUID().toString(), PROVIDER.createPolicyDefinition(emptyPolicy()), policyId);

        // before anybody signs: what is on offer, and what does the provider's connector say that it will check?
        var policies = PROVIDER_RUNTIME.getService(PolicyDefinitionService.class);
        var stored = policies.findById(policyId).getPolicy();
        note(id, "provider", "clauses of the offer", clauses(stored));
        for (var phase : List.of("contract.negotiation", "transfer.process", "policy.monitor")) {
            note(id, "provider", "announced for " + phase, announced(policies, phase, stored));
        }
        note(id, "consumer", "offer as seen by the partner", CONSUMER.getDatasetForAsset(PROVIDER, assetId));

        // the negotiation, seen from both sides
        var negotiationId = CONSUMER.initContractNegotiation(PROVIDER, assetId);
        var consumerNegotiations = CONSUMER_RUNTIME.getService(ContractNegotiationService.class);
        var providerNegotiations = PROVIDER_RUNTIME.getService(ContractNegotiationService.class);
        Supplier<ContractNegotiation> atProvider = () -> providerNegotiations.search(QuerySpec.max()).getContent().stream()
                .filter(n -> negotiationId.equals(n.getCorrelationId())).findFirst().orElse(null);
        var end = watch(id, "negotiation", PATIENCE, List.of("FINALIZED", "TERMINATED"), () -> consumerNegotiations.findbyId(negotiationId), atProvider);
        if (end == null) {
            note(id, "both", "outcome", "inconclusive: no end of the negotiation after " + PATIENCE.toSeconds() + " seconds");
            throw new IllegalStateException("contract " + id + ": the negotiation reached no end, nothing can be concluded");
        }
        if (atProvider.get() == null) {
            note(id, "provider", "negotiation", "no record of it");
        }
        if (end.equals("TERMINATED")) {
            note(id, "both", "outcome", "refused in the negotiation");
            return;
        }
        var agreement = consumerNegotiations.findbyId(negotiationId).getContractAgreement();
        note(id, "consumer", "clauses of the signed contract", clauses(agreement.getPolicy()));
        note(id, "provider", "clauses of the signed contract", clauses(atProvider.get().getContractAgreement().getPolicy()));

        // the delivery, seen from both sides, long enough for several rounds of the monitor
        var transferId = CONSUMER.initiateTransfer(PROVIDER, agreement.getId(), null, httpDataDestination(), "HttpData-PULL");
        var consumerTransfers = CONSUMER_RUNTIME.getService(TransferProcessService.class);
        var providerTransfers = PROVIDER_RUNTIME.getService(TransferProcessService.class);
        Supplier<TransferProcess> transferAtProvider = () -> providerTransfers.search(QuerySpec.max()).getContent().stream()
                .filter(t -> transferId.equals(t.getCorrelationId())).findFirst().orElse(null);
        var started = watch(id, "delivery", PATIENCE, List.of("STARTED", "TERMINATED"), () -> consumerTransfers.findById(transferId), transferAtProvider);
        if (started == null) {
            note(id, "both", "outcome", "inconclusive: the delivery did not start after " + PATIENCE.toSeconds() + " seconds");
            throw new IllegalStateException("contract " + id + ": the delivery did not start, nothing can be concluded");
        }
        if (started.equals("TERMINATED")) {
            // a very short delivery can start and end between two looks: the lines above show which one it was
            note(id, "both", "outcome", "agreed, never starts");
            return;
        }
        var stopped = watch(id, "running delivery", watchDelivery, List.of("TERMINATED"), () -> consumerTransfers.findById(transferId), transferAtProvider);
        note(id, "both", "outcome", stopped == null ? "agreed, keeps running" : "agreed, started, then ended by the monitor");
        note(id, "both", "watched for", watchDelivery.toSeconds() + " seconds after the start");
    }

    /** Writes down every change of state on both sides until the consumer's side reaches one of the given states. */
    private static String watch(String id, String what, Duration limit, List<String> ends, Supplier<? extends StatefulEntity<?>> consumer, Supplier<? extends StatefulEntity<?>> provider) throws Exception {
        String lastConsumer = null;
        String lastProvider = null;
        for (var until = Instant.now().plus(limit); Instant.now().isBefore(until); Thread.sleep(200)) {
            lastProvider = change(id, "provider", what, provider.get(), lastProvider);
            var now = consumer.get();
            lastConsumer = change(id, "consumer", what, now, lastConsumer);
            if (now != null && ends.contains(now.stateAsString())) {
                Thread.sleep(1500);                                    // let the other side catch up, then look once more
                change(id, "provider", what, provider.get(), lastProvider);
                change(id, "consumer", what, consumer.get(), lastConsumer);
                return now.stateAsString();
            }
        }
        return null;
    }

    private static String change(String id, String side, String what, StatefulEntity<?> entity, String last) throws IOException {
        var now = entity == null ? null : entity.stateAsString() + (entity.getErrorDetail() == null ? "" : " because: " + entity.getErrorDetail());
        if (now != null && !now.equals(last)) {
            note(id, side, what, now);
        }
        return now;
    }

    /** The connector's own preview ("evaluation plan"): one entry per clause, checked by which function, or left out. */
    private static String announced(PolicyDefinitionService policies, String phase, Policy policy) {
        var plan = policies.createEvaluationPlan(phase, policy).getContent();
        var out = new ArrayList<String>();
        plan.getPermissionSteps().forEach(s -> announced("permission", s, out));
        plan.getProhibitionSteps().forEach(s -> announced("prohibition", s, out));
        plan.getObligationSteps().forEach(s -> announced("obligation", s, out));
        return String.join("; ", out);
    }

    private static void announced(String kind, RuleStep<? extends Rule> rule, List<String> out) {
        rule.getConstraintSteps().forEach(s -> announced(kind, s, out));
    }

    private static void announced(String kind, ConstraintStep step, List<String> out) {
        if (step instanceof MultiplicityConstraintStep<?> several) {
            several.getConstraintSteps().forEach(s -> announced(kind, s, out));
        } else if (step instanceof AtomicConstraintStep one) {
            out.add(kind + " " + shortName(one.constraint()) + " = " + (one.isFiltered() ? "left out" : "checked by " + one.functionName()));
        }
    }

    private static String clauses(Policy policy) {
        var out = new ArrayList<String>();
        policy.getPermissions().forEach(r -> r.getConstraints().forEach(c -> clauses("permission", c, out)));
        policy.getProhibitions().forEach(r -> r.getConstraints().forEach(c -> clauses("prohibition", c, out)));
        policy.getObligations().forEach(r -> r.getConstraints().forEach(c -> clauses("obligation", c, out)));
        return String.join("; ", out);
    }

    private static void clauses(String kind, Constraint constraint, List<String> out) {
        if (constraint instanceof MultiplicityConstraint several) {
            several.getConstraints().forEach(c -> clauses(kind, c, out));
        } else if (constraint instanceof AtomicConstraint one) {
            out.add(kind + " " + shortName(one));
        }
    }

    private static String shortName(AtomicConstraint constraint) {
        return constraint.getLeftExpression().toString().replaceAll("^'|'$", "").replaceAll("^.*[/#]", "");
    }

    private static synchronized void note(String id, String side, String event, Object value) throws IOException {
        Files.createDirectories(LOG.getParent());
        if (!Files.exists(LOG)) {
            Files.writeString(LOG, "run\ttime\tcontract\tside\tevent\tvalue\n");
        }
        var line = String.join("\t", RUN, Instant.now().truncatedTo(ChronoUnit.MILLIS).toString(), id, side, event, String.valueOf(value).replaceAll("\\s+", " ")) + "\n";
        Files.writeString(LOG, line, StandardOpenOption.APPEND);
        System.out.print("CLAUSE-LIFECYCLE " + line);
    }

    private static JsonObject httpDataDestination() {
        return createObjectBuilder()
                .add(TYPE, EDC_NAMESPACE + "DataAddress")
                .add(EDC_NAMESPACE + "type", "HttpData")
                .add(EDC_NAMESPACE + "properties", createObjectBuilder()
                        .add(EDC_NAMESPACE + "baseUrl", "http://localhost:8080")
                        .build())
                .build();
    }
}
