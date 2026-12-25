/*
 * The set-up of the two connectors is copied from PolicyMonitorEndToEndTest of Eclipse Tractus-X EDC 0.13.0
 * (Apache License 2.0, https://www.apache.org/licenses/LICENSE-2.0). The rest was written for a study of contract clauses.
 *
 * SPDX-License-Identifier: Apache-2.0
 */

package org.eclipse.tractusx.edc.tests.policy;

import com.sun.net.httpserver.HttpServer;
import jakarta.json.Json;
import jakarta.json.JsonObject;
import org.eclipse.edc.connector.controlplane.contract.spi.types.negotiation.ContractNegotiation;
import org.eclipse.edc.connector.controlplane.services.spi.contractnegotiation.ContractNegotiationService;
import org.eclipse.edc.connector.controlplane.services.spi.transferprocess.TransferProcessService;
import org.eclipse.edc.connector.controlplane.transfer.spi.types.TransferProcess;
import org.eclipse.edc.jsonld.spi.JsonLd;
import org.eclipse.edc.junit.annotations.EndToEndTest;
import org.eclipse.edc.junit.extensions.RuntimeExtension;
import org.eclipse.edc.spi.entity.StatefulEntity;
import org.eclipse.edc.spi.query.QuerySpec;
import org.eclipse.tractusx.edc.tests.participant.TransferParticipant;
import org.eclipse.tractusx.edc.tests.runtimes.PostgresExtension;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Order;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.RegisterExtension;

import java.io.IOException;
import java.io.StringReader;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.time.Duration;
import java.time.Instant;
import java.time.temporal.ChronoUnit;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.function.Supplier;

import static jakarta.json.Json.createObjectBuilder;
import static org.eclipse.edc.jsonld.spi.JsonLdKeywords.CONTEXT;
import static org.eclipse.edc.jsonld.spi.JsonLdKeywords.TYPE;
import static org.eclipse.edc.jsonld.spi.JsonLdKeywords.VOCAB;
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

/**
 * Two complete connectors sign contracts. Then the end date passes. Only then does the partner ask for the data.
 * Does the delivery start, and can the partner then read the data? And what did the provider's own connector say beforehand
 * about the start?
 * <p>
 * The test does not know what should happen. It writes down what it sees, one line per event, in
 * build/start-after-the-end-date.tsv. It fails only when it could not look, for example when the end date had passed
 * before all contracts were signed.
 */
@EndToEndTest
public class StartAfterTheEndDateTest {

    private static final Duration PATIENCE = Duration.ofSeconds(90);
    private static final Path LOG = Path.of("build", "start-after-the-end-date.tsv");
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

    /** The provider's data: a small web server that answers every request with the same words, and counts the requests. */
    private static final AtomicInteger REQUESTS = new AtomicInteger();
    private static final HttpServer DATA = dataOfTheProvider();

    @BeforeEach
    void setup() {
        CONSUMER.setJsonLd(CONSUMER_RUNTIME.getService(JsonLd.class));
    }

    @Test
    void startAfterTheEndDate() throws Exception {
        JsonObject file;
        try (var in = getClass().getResourceAsStream("/start-after-the-end-date.json")) {
            file = Json.createReader(new StringReader(new String(in.readAllBytes(), StandardCharsets.UTF_8))).readObject();
        }
        var end = Instant.parse(file.getString("END"));
        note("-", "both", "end date of the contracts", end);

        // 1. every contract is offered, previewed and signed before the end date
        var signed = new LinkedHashMap<String, String>();
        for (var c : file.getJsonArray("contracts").getValuesAs(JsonObject.class)) {
            signed.put(c.getString("id"), sign(c.getString("id"), c.getJsonObject("contract")));
        }
        if (!Instant.now().isBefore(end)) {
            note("-", "both", "outcome", "inconclusive: the end date passed before all contracts were signed");
            throw new IllegalStateException("nothing can be concluded: choose a later end date");
        }

        // 2. the end date passes
        while (Instant.now().isBefore(end.plusSeconds(3))) {
            Thread.sleep(200);
        }

        // 3. only now the partner asks for the data
        for (var c : signed.entrySet()) {
            start(c.getKey(), c.getValue());
        }
    }

    private String sign(String id, JsonObject contract) throws Exception {
        var assetId = UUID.randomUUID().toString();
        PROVIDER.createAsset(assetId, Map.of(), Map.of(
                "name", "transfer-test",
                "baseUrl", "http://localhost:" + DATA.getAddress().getPort() + "/data",
                "type", "HttpData",
                "contentType", "application/json",
                "proxyQueryParams", "true"));
        var policyId = PROVIDER.createPolicyDefinition(contract);
        PROVIDER.createContractDefinition(assetId, UUID.randomUUID().toString(), PROVIDER.createPolicyDefinition(emptyPolicy()), policyId);
        for (var phase : List.of("contract.negotiation", "transfer.process", "policy.monitor")) {
            note(id, "provider", "complete preview for " + phase, preview(policyId, phase));
        }
        var negotiationId = CONSUMER.initContractNegotiation(PROVIDER, assetId);
        var consumerNegotiations = CONSUMER_RUNTIME.getService(ContractNegotiationService.class);
        var providerNegotiations = PROVIDER_RUNTIME.getService(ContractNegotiationService.class);
        Supplier<ContractNegotiation> atProvider = () -> providerNegotiations.search(QuerySpec.max()).getContent().stream()
                .filter(n -> negotiationId.equals(n.getCorrelationId())).findFirst().orElse(null);
        var state = watch(id, "negotiation", PATIENCE, List.of("FINALIZED", "TERMINATED"), () -> consumerNegotiations.findbyId(negotiationId), atProvider);
        if (!"FINALIZED".equals(state)) {
            throw new IllegalStateException("contract " + id + " was not signed, nothing can be concluded: " + state);
        }
        note(id, "both", "signed", "yes");
        return consumerNegotiations.findbyId(negotiationId).getContractAgreement().getId();
    }

    /** The provider asks its own connector over the normal management interface, and keeps the whole answer. */
    private String preview(String policyId, String phase) {
        return PROVIDER.baseManagementRequest()
                .contentType("application/json")
                .body(createObjectBuilder()
                        .add(CONTEXT, createObjectBuilder().add(VOCAB, EDC_NAMESPACE))
                        .add(TYPE, "PolicyEvaluationPlanRequest")
                        .add("policyScope", phase)
                        .build().toString())
                .post("/v3/policydefinitions/" + policyId + "/evaluationplan")
                .then().statusCode(200).extract().body().asString();
    }

    private void start(String id, String agreementId) throws Exception {
        note(id, "consumer", "asks for the data", "");
        var transferId = CONSUMER.initiateTransfer(PROVIDER, agreementId, null, httpDataDestination(), "HttpData-PULL");
        var consumerTransfers = CONSUMER_RUNTIME.getService(TransferProcessService.class);
        var providerTransfers = PROVIDER_RUNTIME.getService(TransferProcessService.class);
        Supplier<TransferProcess> atProvider = () -> providerTransfers.search(QuerySpec.max()).getContent().stream()
                .filter(t -> transferId.equals(t.getCorrelationId())).findFirst().orElse(null);
        var state = watch(id, "delivery", PATIENCE, List.of("STARTED", "TERMINATED"), () -> consumerTransfers.findById(transferId), atProvider);
        if (state == null) {
            note(id, "both", "outcome", "inconclusive: no start and no end after " + PATIENCE.toSeconds() + " seconds");
            throw new IllegalStateException("contract " + id + ": nothing can be concluded");
        }
        if (state.equals("TERMINATED")) {
            note(id, "consumer", "reads the data", "no, there is no delivery. Requests that reached the provider's data so far: " + REQUESTS.get());
            note(id, "both", "outcome", "never starts");
            return;
        }
        try {
            var answer = CONSUMER.data().pullDataRequest(CONSUMER.edrs().waitForEdr(transferId), Map.of()).extract();
            note(id, "consumer", "reads the data", (answer.statusCode() == 200 ? "yes" : "no") + ", answer " + answer.statusCode() + ": " + answer.body().asString() + ". Requests that reached the provider's data so far: " + REQUESTS.get());
        } catch (AssertionError | RuntimeException e) {
            note(id, "consumer", "reads the data", "unknown, the test could not ask: " + e);
        }
        var stopped = watch(id, "running delivery", Duration.ofSeconds(20), List.of("TERMINATED"), () -> consumerTransfers.findById(transferId), atProvider);
        note(id, "both", "outcome", stopped == null ? "starts, keeps running" : "starts, then ended by the monitor");
    }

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

    private static synchronized void note(String id, String side, String event, Object value) throws IOException {
        Files.createDirectories(LOG.getParent());
        if (!Files.exists(LOG)) {
            Files.writeString(LOG, "run\ttime\tcontract\tside\tevent\tvalue\n");
        }
        var line = String.join("\t", RUN, Instant.now().truncatedTo(ChronoUnit.MILLIS).toString(), id, side, event, String.valueOf(value).replaceAll("\\s+", " ")) + "\n";
        Files.writeString(LOG, line, StandardOpenOption.APPEND);
        System.out.print("START-AFTER-THE-END-DATE " + line);
    }

    private static HttpServer dataOfTheProvider() {
        try {
            var server = HttpServer.create(new InetSocketAddress("localhost", 0), 0);
            server.createContext("/data", request -> {
                REQUESTS.incrementAndGet();
                var words = "the data of the battery passport".getBytes(StandardCharsets.UTF_8);
                request.sendResponseHeaders(200, words.length);
                try (var out = request.getResponseBody()) {
                    out.write(words);
                }
            });
            server.start();
            return server;
        } catch (IOException e) {
            throw new IllegalStateException(e);
        }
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
