/*
 * Offline companion to the connector review. JDK 17+.
 * Copy this file to review_package/2-evidence/experiments/engine-only.
 * Run on Linux or macOS with a JDK, from that folder.
 *
 *   mkdir -p probe-classes
 *   javac -cp engine-0.13.0.jar -d probe-classes ExpiryProbe.java
 *   java -cp probe-classes:engine-0.13.0.jar ExpiryProbe
 *   java -cp probe-classes:engine-0.12.4.jar ExpiryProbe
 *
 * On Windows use a semicolon in the quoted runtime classpath. Compile first,
 * because the harness has package-private methods. No connector or network is
 * started. The engine is the one in the chosen JAR. Every phase is queried
 * independently. "pass" is a policy decision, never proof of a payload read.
 */
import java.time.Instant;
import java.util.List;
import org.eclipse.edc.policy.model.*;
import org.eclipse.edc.connector.controlplane.contract.spi.types.agreement.ContractAgreement;
import org.eclipse.edc.connector.controlplane.contract.spi.policy.TransferProcessPolicyContext;
import org.eclipse.edc.connector.policy.monitor.spi.PolicyMonitorContext;

public final class ExpiryProbe {
    private static final String START = "transfer.process";
    private static final String MONITOR = "policy.monitor";

    static void run(String name, String kind, String limit, Instant signed, Instant... times) {
        var term = PreviewAndContracts.asReceived(kind, "eq", limit);
        List<Constraint> terms = List.of(
            PreviewAndContracts.asReceived("FrameworkAgreement", "eq", "DataExchangeGovernance:1.0"),
            PreviewAndContracts.asReceived("UsagePurpose", "isAnyOf", "cx.circular.dpp:1"),
            term);
        var policy = ReleaseCheck.policy(ReleaseCheck.ODRL + "use",
                                         ReleaseCheck.and(terms), List.of(), List.of());
        var engine = ReleaseCheck.engine;
        System.out.println("\n" + name + "    signed " + signed + "    " + kind + " = " + limit);
        System.out.println("engine.validate " + engine.validate(policy).succeeded()
                + "    negotiation " + engine.evaluate(policy, ReleaseCheck.context(
                "contract.negotiation", ReleaseCheck.MEMBER, signed, policy)).succeeded());
        // The prototype assumes signing at its own fixed time. Only compare like for like.
        if (signed.equals(ReleaseCheck.SIGNED)) {
            for (String phase : List.of(START, MONITOR)) {
                System.out.println("record " + phase + "    " +
                        ClauseRecord.look("permission", term, phase));
            }
        }
        var deal = ContractAgreement.Builder.newInstance().id("a").agreementId("a")
                .providerId("p").consumerId("c").assetId("x").policy(policy)
                .contractSigningDate(signed.getEpochSecond()).participantContextId("p").build();
        System.out.println("time (UTC)              start    monitor");
        for (var now : times) {
            var start = engine.evaluate(policy, new TransferProcessPolicyContext(
                    ReleaseCheck.MEMBER, deal, now));
            var monitor = engine.evaluate(policy, new PolicyMonitorContext(now, deal));
            System.out.printf("%-23s %-8s %s%n", now, start.succeeded() ? "pass" : "refuse",
                              monitor.succeeded() ? "pass" : "refuse");
        }
    }

    public static void main(String[] args) throws Exception {
        ReleaseCheck.start();
        System.out.println("Prototype samples " + ReleaseCheck.EARLY + " and " + ReleaseCheck.LATE);
        for (String year : List.of("2036", "2050")) {
            var t = Instant.parse(year + "-01-01T00:00:00Z");
            run("A / " + year, "DataUsageEndDate", t.toString(), ReleaseCheck.SIGNED,
                t.minusSeconds(1), t, t.plusSeconds(1));
        }
        Instant s = ReleaseCheck.SIGNED;
        run("18 / one day", "DataUsageEndDurationDays", "1", s,
            s.plusSeconds(43200), s.plusSeconds(86399), s.plusSeconds(86400),
            s.plusSeconds(86401));
        // Stress the meaning of "day" without assuming a legal interpretation.
        Instant late = Instant.parse("2026-01-01T23:59:00Z");
        run("18 / one day, late signing", "DataUsageEndDurationDays", "1", late,
            late.plusSeconds(59), late.plusSeconds(60), late.plusSeconds(61), late.plusSeconds(86400));
    }
}
