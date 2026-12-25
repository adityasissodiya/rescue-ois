import org.eclipse.edc.policy.engine.spi.plan.step.AtomicConstraintStep;
import org.eclipse.edc.policy.model.*;
import java.nio.file.*;
import java.util.*;

/**
 * A first sketch of the remedy: what both parties could see about every clause before they sign.
 * The rule behind it: a check counts as a check only if it has been seen to say yes and to say no.
 */
public class ClauseRecord {
    static final Map<String, String> PHASES = new LinkedHashMap<>() { { put("contract.negotiation", "can never be agreed"); put("transfer.process", "can be agreed, but the delivery never starts"); put("policy.monitor", "the running delivery will be ended"); } };
    static final String CHECKED = "checked", NOT = "not looked at", YES = "announced, but always says yes", NO = "always refuses";

    /** Asks the connector's own check about a partner with and without certificates, the day after signing and years later. */
    static String look(String rule, AtomicConstraint clause, String phase) {
        var p = PreviewAndContracts.one(rule, ReleaseCheck.ODRL + "use", clause);
        var kept = ReleaseCheck.engine.filter(p, phase); var rules = new ArrayList<Rule>(); rules.addAll(kept.getPermissions()); rules.addAll(kept.getProhibitions()); rules.addAll(kept.getObligations());
        if (rules.stream().allMatch(r -> r.getConstraints().isEmpty())) return NOT;
        boolean yes = false, no = false;
        for (var partner : List.of(ReleaseCheck.MEMBER, ReleaseCheck.UNKNOWN)) for (var now : List.of(ReleaseCheck.EARLY, ReleaseCheck.LATE)) {
            if (ReleaseCheck.engine.evaluate(p, ReleaseCheck.context(phase, partner, now, p)).succeeded()) yes = true; else no = true;
        }
        return yes && no ? CHECKED : yes ? YES : NO;
    }
    /** What the connector's own preview, its evaluation plan, says about the same clause. */
    static boolean announced(String rule, AtomicConstraint clause, String phase) {
        var plan = ReleaseCheck.engine.createEvaluationPlan(phase, PreviewAndContracts.one(rule, ReleaseCheck.ODRL + "use", clause));
        var steps = rule.equals("permission") ? plan.getPermissionSteps() : rule.equals("prohibition") ? plan.getProhibitionSteps() : plan.getObligationSteps();
        return !((AtomicConstraintStep) steps.get(0).getConstraintSteps().get(0)).isFiltered();
    }
    static String shorten(String s) { return s.length() > 34 ? s.substring(0, 31) + "..." : s; }

    /** contracts: one line per clause (contract, rule, clause, operator, value). names: who answers for a clause that no software checks (contract, clause, who). */
    public static void main(String[] a) throws Exception {
        ReleaseCheck.start();
        var options = List.of(a); if (options.contains("repaired")) PreviewAndContracts.repair();
        var names = new HashMap<String, String>(); if (a.length > 1 && a[1].endsWith(".tsv")) for (var l : Files.readAllLines(Path.of(a[1]))) { var c = l.split("\t"); names.put(c[0] + "\t" + c[1], c[2]); }
        var all = new LinkedHashMap<String, List<String[]>>(); for (var l : Files.readAllLines(Path.of(a[0]))) { var c = l.split("\t"); all.computeIfAbsent(c[0], k -> new ArrayList<>()).add(c); }
        if (options.contains("short")) System.out.println("contract\tannounced checks\tof these, real checks\trecord\tbecause");
        for (var e : all.entrySet()) {
            var stop = new ArrayList<String>(); var open = new ArrayList<String>(); int announced = 0, real = 0; var table = new StringBuilder();
            for (var c : e.getValue()) {
                var clause = PreviewAndContracts.asReceived(c[2], c[3], c[4]); var found = new ArrayList<String>();
                for (var phase : PHASES.keySet()) {
                    var r = look(c[1], clause, phase); found.add(r);
                    if (announced(c[1], clause, phase)) announced++; if (r.equals(CHECKED)) real++;
                    if (r.equals(NO)) stop.add(c[2] + ": " + PHASES.get(phase));
                }
                var who = found.contains(CHECKED) ? "the provider's connector" : names.getOrDefault(e.getKey() + "\t" + c[2], "NOBODY YET");
                if (who.equals("NOBODY YET")) open.add(c[2]);
                table.append(String.format("  %-12s %-32s %-34s | %-31s | %-31s | %-31s | %s%n", c[1], c[2], shorten(c[4]), found.get(0), found.get(1), found.get(2), who));
            }
            var verdict = !stop.isEmpty() ? "DO NOT OFFER" : !open.isEmpty() ? "NAMES MISSING" : "READY TO SIGN"; var because = !stop.isEmpty() ? String.join("; ", new LinkedHashSet<>(stop)) : String.join(", ", open);
            if (options.contains("short")) System.out.println(String.join("\t", e.getKey(), "" + announced, "" + real, verdict, because));
            else System.out.printf("Contract %s: %s%s%n  %-12s %-32s %-34s | %-31s | %-31s | %-31s | %s%n%s%n", e.getKey(), verdict, because.isEmpty() ? "" : " (" + because + ")", "rule", "clause", "value", "in the negotiation", "at the start", "while the delivery runs", "who answers for it", table);
        }
    }
}
