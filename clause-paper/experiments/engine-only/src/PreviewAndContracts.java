import org.eclipse.edc.policy.engine.spi.plan.step.*;
import org.eclipse.edc.policy.model.*;
import java.nio.file.*;
import java.util.*;

/** What the connector announces, what happens when an offer is created, and whole contracts. Same unchanged engine and clause checks as ReleaseCheck. */
public class PreviewAndContracts {
    static final List<String> PHASES = List.of("catalog", "contract.negotiation", "transfer.process", "policy.monitor");
    static final List<Constraint> NONE = List.of();

    /** The value as the connector's web interface hands it to the checks: a list of entries with a "@value". */
    static AtomicConstraint asReceived(String name, String op, String value) {
        var c = ReleaseCheck.clause(name, op, value);
        if (!op.startsWith("is")) return c;
        var list = new ArrayList<Object>();
        for (var v : value.split("\\|")) list.add(Map.of("@value", (jakarta.json.JsonString) () -> v));
        return AtomicConstraint.Builder.newInstance().leftExpression(c.getLeftExpression()).operator(c.getOperator()).rightExpression(new LiteralExpression(list)).build();
    }
    static Policy one(String rule, String action, Constraint c) { var l = List.of(c); return ReleaseCheck.policy(action, rule.equals("permission") ? l : NONE, rule.equals("prohibition") ? l : NONE, rule.equals("obligation") ? l : NONE); }

    /** What the engine says in advance about each clause, next to whether it really leaves the clause out. */
    static void plan(Path file) throws Exception {
        System.out.println("rule\tclause\tphase\tplan: left out\tplan: check named\tplan: reasons\treally left out");
        for (var line : Files.readAllLines(file)) { var c = line.split("\t"); for (var phase : PHASES) {
            var p = one(c[0], phase.equals("catalog") ? ReleaseCheck.NS + "access" : ReleaseCheck.ODRL + "use", ReleaseCheck.clause(c[1], c[2], c[3]));
            var plan = ReleaseCheck.engine.createEvaluationPlan(phase, p);
            List<? extends RuleStep<? extends Rule>> steps = c[0].equals("permission") ? plan.getPermissionSteps() : c[0].equals("prohibition") ? plan.getProhibitionSteps() : plan.getObligationSteps();
            var s = (AtomicConstraintStep) steps.get(0).getConstraintSteps().get(0);
            var kept = ReleaseCheck.engine.filter(p, phase); var rules = new ArrayList<Rule>(); rules.addAll(kept.getPermissions()); rules.addAll(kept.getProhibitions()); rules.addAll(kept.getObligations());
            var there = rules.stream().anyMatch(r -> !r.getConstraints().isEmpty());
            System.out.println(String.join("\t", c[0], c[1], phase, "" + s.isFiltered(), "" + s.functionName(), String.join("; ", s.filteringReasons()).replace(ReleaseCheck.NS, ""), "" + !there));
        } }
    }
    /** Does the check at the creation of an offer let each clause pass, and what is the answer in the negotiation then? */
    static void creation(Path file) throws Exception {
        System.out.println("rule\tclause\tvalue\tcreation\tnegotiation\tproblem");
        for (var line : Files.readAllLines(file)) { var c = line.split("\t"); 
            var p = one(c[0], ReleaseCheck.ODRL + "use", asReceived(c[1], c[2], c[3])); var v = ReleaseCheck.engine.validate(p);
            var r = ReleaseCheck.engine.evaluate(p, ReleaseCheck.context("contract.negotiation", ReleaseCheck.MEMBER, ReleaseCheck.EARLY, p));
            System.out.println(String.join("\t", c[0], c[1], c[3], v.succeeded() ? "ALLOWED" : "REJECTED", r.succeeded() ? "ACCEPTED" : "REFUSED", v.succeeded() ? "" : v.getFailureDetail().replaceAll("\\s+", " ")));
        }
    }
    /** Whole contracts, one line per clause, in the three phases after the offer: one day after signing, and for the monitor also in 2040. */
    static void contracts(Path file) throws Exception {
        var all = new LinkedHashMap<String, Map<String, List<Constraint>>>();
        for (var line : Files.readAllLines(file)) { var c = line.split("\t"); all.computeIfAbsent(c[0], k -> new HashMap<>()).computeIfAbsent(c[1], k -> new ArrayList<>()).add(asReceived(c[2], c[3], c[4])); }
        System.out.println("contract\tcreation\tcontract.negotiation\ttransfer.process\tpolicy.monitor\tpolicy.monitor in 2040");
        for (var e : all.entrySet()) { var m = e.getValue(); var out = new ArrayList<String>(List.of(e.getKey()));
            var p = ReleaseCheck.policy(ReleaseCheck.ODRL + "use", ReleaseCheck.and(m.get("permission")), ReleaseCheck.and(m.get("prohibition")), ReleaseCheck.and(m.get("obligation")));
            var v = ReleaseCheck.engine.validate(p); out.add(v.succeeded() ? "ALLOWED" : "REJECTED: " + v.getFailureDetail().replaceAll("\\s+", " "));
            for (var phase : PHASES.subList(1, 4)) out.add(ReleaseCheck.engine.evaluate(p, ReleaseCheck.context(phase, ReleaseCheck.MEMBER, ReleaseCheck.EARLY, p)).succeeded() ? "ACCEPTED" : "REFUSED");
            out.add(ReleaseCheck.engine.evaluate(p, ReleaseCheck.context("policy.monitor", ReleaseCheck.MEMBER, ReleaseCheck.LATE, p)).succeeded() ? "ACCEPTED" : "REFUSED");
            System.out.println(String.join("\t", out));
        }
    }
    /** The two obvious repairs: the monitor gets the missing check, and the placeholder for bans says "not violated". Neither checks anything. */
    static void repair() {
        ReleaseCheck.engine.registerFunction(org.eclipse.edc.connector.policy.monitor.spi.PolicyMonitorContext.class, Permission.class, ReleaseCheck.NS + "DataUsageEndDefinition", (o, v, rule, ctx) -> true);
        for (var n : List.of("UsageRestriction", "AffiliatesRegion", "AffiliatesBpnl")) {
            ReleaseCheck.engine.registerFunction(org.eclipse.edc.connector.controlplane.contract.spi.policy.ContractNegotiationPolicyContext.class, Prohibition.class, ReleaseCheck.NS + n, (o, v, rule, ctx) -> false);
            ReleaseCheck.engine.registerFunction(org.eclipse.edc.connector.controlplane.contract.spi.policy.TransferProcessPolicyContext.class, Prohibition.class, ReleaseCheck.NS + n, (o, v, rule, ctx) -> false);
        }
    }
    public static void main(String[] a) throws Exception { ReleaseCheck.start(); if (a.length > 2) repair(); switch (a[0]) { case "plan" -> plan(Path.of(a[1])); case "creation" -> creation(Path.of(a[1])); default -> contracts(Path.of(a[1])); } }
}
