import org.eclipse.edc.connector.controlplane.contract.spi.policy.TransferProcessPolicyContext;
import org.eclipse.edc.connector.controlplane.contract.spi.types.agreement.ContractAgreement;
import org.eclipse.edc.connector.policy.monitor.spi.PolicyMonitorContext;
import org.eclipse.edc.policy.engine.spi.plan.step.AtomicConstraintStep;
import org.eclipse.edc.policy.model.*;
import java.nio.file.*;
import java.time.Instant;
import java.util.*;

/**
 * Asks the released policy engine and the released clause checks about contracts with one deadline.
 * answers:  the decision for each planned moment, at the start of a delivery and while a delivery runs
 * previews: what the connector's own preview says about each kind of deadline
 * sketch:   what our old sketch of the clause record says
 * reversed: like answers, but the check of the end date at the start is turned around on purpose. The comparison has to notice it.
 */
public class AskTheEngine {
    static final Map<String, String> MOMENTS = new LinkedHashMap<>() { { put("negotiation", "contract.negotiation"); put("start", "transfer.process"); put("running", "policy.monitor"); } };

    static Constraint clause(String name, String value) { return PreviewAndContracts.asReceived(name, "eq", value); }

    /** A usual contract: general rules, purpose, and one deadline. If the deadline is a duty of the provider, the data may be used until 2036. */
    static Policy contract(String rule, String name, String value) {
        var permission = new ArrayList<Constraint>(List.of(clause("FrameworkAgreement", "DataExchangeGovernance:1.0"), PreviewAndContracts.asReceived("UsagePurpose", "isAnyOf", "cx.circular.dpp:1")));
        var duty = rule.equals("obligation");
        permission.add(duty ? clause("DataUsageEndDate", "2036-01-01T00:00:00Z") : clause(name, value));
        return ReleaseCheck.policy(ReleaseCheck.ODRL + "use", ReleaseCheck.and(permission), List.of(), duty ? List.of(clause(name, value)) : List.of());
    }
    static String ask(Policy contract, String moment, Instant signed, Instant now) {
        var deal = ContractAgreement.Builder.newInstance().id("a").agreementId("a").providerId("p").consumerId("c").assetId("x").policy(contract).contractSigningDate(signed.getEpochSecond()).participantContextId("p").build();
        var r = moment.equals("start") ? ReleaseCheck.engine.evaluate(contract, new TransferProcessPolicyContext(ReleaseCheck.MEMBER, deal, now)) : ReleaseCheck.engine.evaluate(contract, new PolicyMonitorContext(now, deal));
        return r.succeeded() ? "yes" : "no";
    }
    static void answers(List<String> cases) {
        System.out.println("contract\tplanned\tcan be offered\tmoment\tanswer\tasked 8 hours before the signature");
        for (var line : cases) {
            var c = line.split("\t"); var contract = contract(c[1], c[2], c[3]); var signed = Instant.parse(c[4]); var now = Instant.parse(c[5]);
            for (var moment : List.of("start", "running"))
                System.out.println(String.join("\t", c[0], c[5], ReleaseCheck.engine.validate(contract).succeeded() ? "yes" : "no", moment, ask(contract, moment, signed, now), ask(contract, moment, signed.minusSeconds(8 * 3600), now)));
        }
    }
    static void previews(List<String> cases) {
        System.out.println("clause\tmoment\tleft out\tfunction\treasons"); var seen = new HashSet<String>();
        for (var line : cases) {
            var c = line.split("\t"); if (!seen.add(c[2])) continue;
            for (var m : MOMENTS.entrySet()) {
                var plan = ReleaseCheck.engine.createEvaluationPlan(m.getValue(), PreviewAndContracts.one(c[1], ReleaseCheck.ODRL + "use", clause(c[2], c[3])));
                var step = (AtomicConstraintStep) (c[1].equals("obligation") ? plan.getObligationSteps() : plan.getPermissionSteps()).get(0).getConstraintSteps().get(0);
                System.out.println(String.join("\t", c[2], m.getKey(), step.isFiltered() ? "yes" : "no", String.valueOf(step.functionName()), String.join("; ", step.filteringReasons()).replace(ReleaseCheck.NS, "")));
            }
        }
    }
    static void sketch(List<String> cases) {
        System.out.println("clause\tvalue\tmoment\tthe sketch says"); var seen = new HashSet<String>();
        for (var line : cases) {
            var c = line.split("\t"); if (!seen.add(c[2] + c[3])) continue;
            for (var moment : List.of("start", "running")) System.out.println(String.join("\t", c[2], c[3], moment, ClauseRecord.look(c[1], (AtomicConstraint) clause(c[2], c[3]), MOMENTS.get(moment))));
        }
    }
    public static void main(String[] a) throws Exception {
        ReleaseCheck.start(); var cases = Files.readAllLines(Path.of(a[1]));
        switch (a[0]) {
            case "previews" -> previews(cases);
            case "sketch" -> sketch(cases);
            case "reversed" -> {
                ReleaseCheck.engine.registerFunction(TransferProcessPolicyContext.class, Permission.class, ReleaseCheck.NS + "DataUsageEndDate", (o, v, rule, context) -> context.now().isAfter(Instant.parse(v.toString())));
                answers(cases);
            }
            default -> answers(cases);
        }
    }
}
