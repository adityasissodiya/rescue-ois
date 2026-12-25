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
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.channels.FileChannel;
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
 * Two complete connectors sign five contracts on the same afternoon. Then the clock is set to the last days of the contracts.
 * Does a delivery start? Does a running delivery go on? Can the partner read the data?
 * <p>
 * The connectors take every date from the computer's clock. The library set-clock.so shows this test program another date.
 * Nothing else is changed. The control contract shows whether the jump itself does any harm.
 * <p>
 * The test does not know what should happen. It writes down what it sees, one line per event, in build/thirty-days.tsv.
 * It fails only when it could not look.
 */
@EndToEndTest
public class ThirtyDaysTest {

    private static final Duration PATIENCE = Duration.ofSeconds(90);
    private static final Path LOG = Path.of("build", "thirty-days.tsv");
    private static final String RUN = realTime();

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

    /** The number of seconds by which the clock of this program is ahead. set-clock.so reads the same file. */
    private static final Path CLOCK = Path.of(System.getenv("TEST_CLOCK_FILE"));

    @Test
    void thirtyDays() throws Exception {
        JsonObject file;
        try (var in = getClass().getResourceAsStream("/thirty-days.json")) {
            file = Json.createReader(new StringReader(new String(in.readAllBytes(), StandardCharsets.UTF_8))).readObject();
        }
        setClock("2027-03-15T16:45:00Z");
        var signed = new LinkedHashMap<String, String>();
        for (var c : file.getJsonArray("contracts").getValuesAs(JsonObject.class)) {
            signed.put(c.getString("id"), sign(c.getString("id"), c.getJsonObject("contract")));
        }
        setClock("2027-04-13T23:50:00Z");                              // the last evening before midnight
        var evening = startAll("start, 13 April 23:50", signed);
        stillRunning("running, 13 April 23:50", evening, 12);
        setClock("2027-04-14T00:00:30Z");
        stillRunning("running, 14 April 00:00", evening, 25);
        setClock("2027-04-14T09:00:00Z");                              // the last day, before the hour of the signature
        var morning = startAll("start, 14 April 09:00", signed);
        setClock("2027-04-14T16:46:00Z");                              // more than 30 times 24 hours after the signature
        stillRunning("running, 14 April 16:46", morning, 25);
        startAll("start, 14 April 16:46", signed);
    }

    private static long ahead() throws IOException {
        return ByteBuffer.wrap(Files.readAllBytes(CLOCK)).order(ByteOrder.LITTLE_ENDIAN).getLong();
    }

    private static void setClock(String time) throws Exception {
        var wanted = Instant.parse(time);
        var real = Instant.now().getEpochSecond() - ahead();
        try (var file = FileChannel.open(CLOCK, StandardOpenOption.WRITE)) {
            file.write(ByteBuffer.allocate(8).order(ByteOrder.LITTLE_ENDIAN).putLong(wanted.getEpochSecond() - real).flip(), 0);
        }
        if (Duration.between(wanted, Instant.now()).abs().toSeconds() > 2) {
            throw new IllegalStateException("the clock could not be set, nothing can be concluded: " + Instant.now());
        }
        note("-", "both", "the clock is set to", time);
    }

    private Map<String, String> startAll(String question, Map<String, String> signed) throws Exception {
        var running = new LinkedHashMap<String, String>();
        for (var c : signed.entrySet()) {
            var transferId = start(c.getKey(), c.getValue(), question);
            running.put(c.getKey(), transferId == null ? "" : transferId);
        }
        return running;
    }

    /** Watches all deliveries at the same time. The monitor of the provider looks at them every few seconds. */
    private void stillRunning(String question, Map<String, String> deliveries, int seconds) throws Exception {
        var consumerTransfers = CONSUMER_RUNTIME.getService(TransferProcessService.class);
        Thread.sleep(seconds * 1000L);
        for (var d : deliveries.entrySet()) {
            var now = d.getValue().isEmpty() ? null : consumerTransfers.findById(d.getValue());
            note(d.getKey(), "both", "outcome: " + question, now == null ? "no delivery" : now.stateAsString().equals("STARTED") ? "yes"
                    : now.stateAsString().equals("TERMINATED") ? "no" : "inconclusive: " + now.stateAsString());
            if (now != null && now.getErrorDetail() != null) {
                note(d.getKey(), "consumer", "reason", now.getErrorDetail());
            }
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

    /** The partner asks for the data. Returns the id of the delivery, or null if it was refused. */
    private String start(String id, String agreementId, String question) throws Exception {
        var transferId = CONSUMER.initiateTransfer(PROVIDER, agreementId, null, httpDataDestination(), "HttpData-PULL");
        var consumerTransfers = CONSUMER_RUNTIME.getService(TransferProcessService.class);
        var providerTransfers = PROVIDER_RUNTIME.getService(TransferProcessService.class);
        Supplier<TransferProcess> atProvider = () -> providerTransfers.search(QuerySpec.max()).getContent().stream()
                .filter(t -> transferId.equals(t.getCorrelationId())).findFirst().orElse(null);
        var state = watch(id, "delivery", PATIENCE, List.of("STARTED", "TERMINATED"), () -> consumerTransfers.findById(transferId), atProvider);
        if (state == null) {
            note(id, "both", "outcome: " + question, "inconclusive: no start and no end after " + PATIENCE.toSeconds() + " seconds");
            throw new IllegalStateException("contract " + id + ": nothing can be concluded");
        }
        if (state.equals("TERMINATED")) {
            note(id, "consumer", "reads the data: " + question, "no, there is no delivery. Requests that reached the provider's data so far: " + REQUESTS.get());
            note(id, "both", "outcome: " + question, "no");
            return null;
        }
        try {
            var answer = CONSUMER.data().pullDataRequest(CONSUMER.edrs().waitForEdr(transferId), Map.of()).extract();
            note(id, "consumer", "reads the data: " + question, (answer.statusCode() == 200 ? "yes" : "no") + ", answer " + answer.statusCode() + ": " + answer.body().asString() + ". Requests that reached the provider's data so far: " + REQUESTS.get());
        } catch (AssertionError | RuntimeException e) {
            note(id, "consumer", "reads the data: " + question, "unknown, the test could not ask: " + e);
        }
        note(id, "both", "outcome: " + question, "yes");
        return transferId;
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
            Files.writeString(LOG, "run\treal time\ttime for the connectors\tcontract\tside\tevent\tvalue\n");
        }
        var now = Instant.now().truncatedTo(ChronoUnit.MILLIS);
        var line = String.join("\t", RUN, now.minusSeconds(ahead()).toString(), now.toString(), id, side, event, String.valueOf(value).replaceAll("\\s+", " ")) + "\n";
        Files.writeString(LOG, line, StandardOpenOption.APPEND);
        System.out.print("THIRTY-DAYS " + line);
    }

    private static String realTime() {
        try {
            return Instant.now().minusSeconds(ByteBuffer.wrap(Files.readAllBytes(Path.of(System.getenv("TEST_CLOCK_FILE")))).order(ByteOrder.LITTLE_ENDIAN).getLong()).truncatedTo(ChronoUnit.SECONDS).toString();
        } catch (IOException e) {
            throw new IllegalStateException(e);
        }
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
