import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.time.Instant;
import java.util.*;
import org.eclipse.edc.connector.controlplane.catalog.spi.policy.CatalogPolicyContext;
import org.eclipse.edc.connector.controlplane.contract.spi.policy.*;
import org.eclipse.edc.connector.controlplane.contract.spi.types.agreement.ContractAgreement;
import org.eclipse.edc.connector.policy.monitor.spi.PolicyMonitorContext;
import org.eclipse.edc.policy.engine.PolicyEngineImpl;
import org.eclipse.edc.policy.engine.spi.*;
import org.eclipse.edc.policy.engine.spi.plan.step.AtomicConstraintStep;
import org.eclipse.edc.policy.model.*;
import org.eclipse.edc.spi.result.Result;

/**
 * What if one clause has two functions? The preview and the decision each look for the function on their own.
 * Each test starts a fresh policy engine with the connector's own registrations, adds one function of ours for a clause, and records
 *   - whether the printed preview changes, and which function it names
 *   - which function the engine calls. Every function sits in a counter, the connector's own ones too
 *   - the decision, without and with the added function
 * The second function is always ours. The mode "shipped" looks whether the connector itself ever registers two.
 * The policy engine alone: no connector is started, and no data is delivered.
 */
@SuppressWarnings({"unchecked", "rawtypes"})
public final class TwoFunctions {
    static final String ADDED = "AddedFunction";
    static final List<String> PHASES = PreviewAndContracts.PHASES;
    static final Map<String, Integer> CALLS = new TreeMap<>();
    static void count(String name) { CALLS.merge(name, 1, Integer::sum); }

    // ---------------------------------------------------------------- the counters
    /** Hands everything on to the connector's own function and counts the calls. The name stays, so the preview stays. */
    record Counted(AtomicConstraintRuleFunction own) implements AtomicConstraintRuleFunction {
        public boolean evaluate(Operator o, Object value, Rule rule, PolicyContext c) { count(own.name()); return own.evaluate(o, value, rule, c); }
        public Result<Void> validate(Operator o, Object value, Rule rule) { return own.validate(o, value, rule); }
        public String name() { return own.name(); }
    }
    /** The same for a function that chooses its clauses itself. */
    record CountedChooser(DynamicAtomicConstraintRuleFunction own) implements DynamicAtomicConstraintRuleFunction {
        public boolean evaluate(Object key, Operator o, Object value, Rule rule, PolicyContext c) { count(own.name()); return own.evaluate(key, o, value, rule, c); }
        public boolean canHandle(Object key) { return own.canHandle(key); }
        public Result<Void> validate(Object key, Operator o, Object value, Rule rule) { return own.validate(key, o, value, rule); }
        public String name() { return own.name(); }
    }
    static List<Object> registered(String list) throws Exception { var f = PolicyEngineImpl.class.getDeclaredField(list); f.setAccessible(true); return (List<Object>) f.get(ReleaseCheck.engine); }
    static Object part(Object entry, String name) throws Exception { var m = entry.getClass().getDeclaredMethod(name); m.setAccessible(true); return m.invoke(entry); }

    /** A fresh engine with the connector's own registrations, and a counter around each function. */
    static void fresh() throws Exception {
        ReleaseCheck.start(); CALLS.clear();
        for (var name : List.of("constraintFunctions", "dynamicConstraintFunctions")) {
            var list = registered(name);
            for (int i = 0; i < list.size(); i++) {
                var entry = list.get(i); var parts = entry.getClass().getRecordComponents(); var values = new Object[parts.length]; var types = new Class<?>[parts.length];
                for (int k = 0; k < parts.length; k++) {
                    types[k] = parts[k].getType(); values[k] = part(entry, parts[k].getName());
                    if (values[k] instanceof AtomicConstraintRuleFunction own) values[k] = new Counted(own);
                    if (values[k] instanceof DynamicAtomicConstraintRuleFunction own) values[k] = new CountedChooser(own);
                }
                var make = entry.getClass().getDeclaredConstructor(types); make.setAccessible(true); list.set(i, make.newInstance(values));
            }
        }
    }

    // ---------------------------------------------------------------- the added function
    interface Answer { boolean says(Object value, PolicyContext c); }
    static Class<? extends PolicyContext> context(String phase) { return switch (phase) { case "catalog" -> CatalogPolicyContext.class; case "contract.negotiation" -> ContractNegotiationPolicyContext.class; case "transfer.process" -> TransferProcessPolicyContext.class; default -> PolicyMonitorContext.class; }; }
    static Class<? extends Rule> kind(String rule) { return switch (rule) { case "permission" -> Permission.class; case "prohibition" -> Prohibition.class; default -> Duty.class; }; }
    static void add(String phase, String rule, String clause, boolean first, Answer answer) throws Exception {
        ReleaseCheck.engine.registerFunction((Class) context(phase), (Class) kind(rule), ReleaseCheck.NS + clause, new AtomicConstraintRuleFunction() {
            public boolean evaluate(Operator o, Object value, Rule r, PolicyContext c) { count(ADDED); return answer.says(value, c); }
            public String name() { return ADDED; }
        });
        if (first) Collections.rotate(registered("constraintFunctions"), 1);               // as if it had been registered before the connector's own functions
    }

    // ---------------------------------------------------------------- preview and decision
    static String printed(Policy p, String phase) throws Exception {
        var old = System.out; var bytes = new ByteArrayOutputStream();
        try (var to = new PrintStream(bytes, true, StandardCharsets.UTF_8)) { System.setOut(to); SamePreview.print(ReleaseCheck.engine.createEvaluationPlan(phase, p), "plan", ""); } finally { System.setOut(old); }
        return bytes.toString(StandardCharsets.UTF_8);
    }
    static AtomicConstraintStep step(Policy p, String phase, String rule) {
        var plan = ReleaseCheck.engine.createEvaluationPlan(phase, p);
        return (AtomicConstraintStep) (rule.equals("permission") ? plan.getPermissionSteps() : rule.equals("prohibition") ? plan.getProhibitionSteps() : plan.getObligationSteps()).get(0).getConstraintSteps().get(0);
    }
    static String decision(Policy p, PolicyContext c) { return ReleaseCheck.engine.evaluate(p, c).succeeded() ? "accepted" : "refused"; }

    /** One line of the result: preview and decision before and after a function is added. "own" is the name that the preview shows before. */
    static String compare(Policy p, String phase, String rule, String clause, String own, PolicyContext c, boolean first, Answer answer) throws Exception {
        fresh();
        var before = printed(p, phase); var without = decision(p, c);
        add(phase, rule, clause, first, answer); CALLS.clear();
        var after = printed(p, phase); if (!CALLS.isEmpty()) throw new AssertionError("the preview has called a function");
        var shows = after.contains(": " + ADDED) ? after.contains(": " + own) ? "both" : "the added function" : after.contains(": " + own) ? "the connector's own function" : "neither";
        var with = decision(p, c);
        return String.join("\t", before.equals(after) ? "unchanged" : "changed", shows, "" + CALLS.getOrDefault(own, 0), "" + CALLS.getOrDefault(ADDED, 0), without, with);
    }
    static final String COLUMNS = "printed preview\tpreview names\tcalls to the connector's own function\tcalls to the added function\tdecision without the added function\tdecision with the added function";

    /** Every clause form alone, in every phase in which the preview selects it. */
    static void everyClause(Path cases, boolean first) throws Exception {
        System.out.println("rule\tclause\tphase\tthe function in the preview\tregistered\tadded function says\t" + COLUMNS);
        for (var line : Files.readAllLines(cases)) for (var phase : PHASES) {
            var c = line.split("\t"); fresh();
            var p = PreviewAndContracts.one(c[0], phase.equals("catalog") ? ReleaseCheck.NS + "access" : ReleaseCheck.ODRL + "use", ReleaseCheck.clause(c[1], c[2], c[3]));
            var s = step(p, phase, c[0]); if (s.isFiltered()) continue;
            var fixed = false; for (var e : registered("constraintFunctions")) fixed |= part(e, "key").equals(ReleaseCheck.NS + c[1]) && part(e, "type").equals(kind(c[0])) && ((Class<?>) part(e, "contextType")).isAssignableFrom(context(phase));
            if (first && !fixed) continue;
            for (var says : List.of(true, false)) System.out.println(String.join("\t", c[0], c[1], phase, s.functionName(), fixed ? "under a fixed name" : "chooses its clauses itself", says ? "yes" : "no",
                    compare(p, phase, c[0], c[1], s.functionName(), ReleaseCheck.context(phase, ReleaseCheck.MEMBER, ReleaseCheck.EARLY, p), first, (v, x) -> says)));
        }
    }

    /** Contract B in the negotiation, and the 30 days at two times on the last day. The added function for the 30 days counts 30 times 24 hours from the second of the signing. */
    static void wholeContracts(Path contracts) throws Exception {
        System.out.println("contract\tphase\trequest at\tthe function in the preview\tadded function\t" + COLUMNS);
        var m = new HashMap<String, List<Constraint>>();
        for (var line : Files.readAllLines(contracts)) { var c = line.split("\t"); if (c[0].equals("B")) m.computeIfAbsent(c[1], k -> new ArrayList<>()).add(PreviewAndContracts.asReceived(c[2], c[3], c[4])); }
        var b = ReleaseCheck.policy(ReleaseCheck.ODRL + "use", ReleaseCheck.and(m.get("permission")), ReleaseCheck.and(m.get("prohibition")), ReleaseCheck.and(m.get("obligation")));
        for (var says : List.of(true, false)) System.out.println("B: do not pass the data on\tcontract.negotiation\t\tUsageRestrictionConstraintFunction\tsays " + (says ? "yes" : "no") + "\t" + compare(b, "contract.negotiation", "prohibition", "UsageRestriction", "UsageRestrictionConstraintFunction",
                ReleaseCheck.context("contract.negotiation", ReleaseCheck.MEMBER, ReleaseCheck.EARLY, b), false, (v, x) -> says));
        var days = AskTheEngine.contract("permission", "DataUsageEndDurationDays", "30"); var signed = Instant.parse("2027-03-15T16:45:00Z");
        var deal = ContractAgreement.Builder.newInstance().id("a").agreementId("a").providerId("p").consumerId("c").assetId("x").policy(days).contractSigningDate(signed.getEpochSecond()).participantContextId("p").build();
        Answer hours = (v, x) -> { var a = (AgreementPolicyContext) x; return !a.now().isAfter(Instant.ofEpochSecond(a.contractAgreement().getContractSigningDate()).plusSeconds(Long.parseLong(v.toString()) * 24 * 3600)); };
        for (var at : List.of("2027-04-14T09:00:00Z", "2027-04-14T16:46:00Z")) System.out.println("use for 30 days, signed 2027-03-15T16:45:00Z\ttransfer.process\t" + at + "\tDataUsageEndDurationDaysConstraintFunction\tcounts 720 hours\t"
                + compare(days, "transfer.process", "permission", "DataUsageEndDurationDays", "DataUsageEndDurationDaysConstraintFunction", new TransferProcessPolicyContext(ReleaseCheck.MEMBER, deal, Instant.parse(at)), false, hours));
    }

    /** Does the connector itself register two functions under one name, for the same phase and kind of rule? And do the counters change anything? */
    static void shipped(Path cases) throws Exception {
        System.out.println("what\tcount"); ReleaseCheck.start(); var names = new TreeMap<String, Integer>(); var entries = registered("constraintFunctions");
        for (var e : entries) for (var phase : PHASES) if (((Class<?>) part(e, "contextType")).isAssignableFrom(context(phase))) names.merge(phase + " " + ((Class<?>) part(e, "type")).getSimpleName() + " " + part(e, "key"), 1, Integer::sum);
        System.out.println("registrations under a fixed name\t" + entries.size() + "\ndifferent combinations of phase, rule and name\t" + names.size() + "\ncombinations with two or more functions\t" + names.values().stream().filter(n -> n > 1).count());
        var choosers = registered("dynamicConstraintFunctions"); int two = 0, pairs = 0, differ = 0;
        for (var line : Files.readAllLines(cases)) for (var phase : PHASES) {
            var c = line.split("\t"); int n = names.getOrDefault(phase + " " + kind(c[0]).getSimpleName() + " " + ReleaseCheck.NS + c[1], 0);
            for (var e : choosers) if (((Class<?>) part(e, "contextType")).isAssignableFrom(context(phase)) && part(e, "type").equals(kind(c[0])) && ((DynamicAtomicConstraintRuleFunction) part(e, "function")).canHandle(ReleaseCheck.NS + c[1])) n++;
            if (n > 1) two++;
        }
        System.out.println("registrations of functions that choose their clauses themselves\t" + choosers.size() + "\nclause forms and phases with two or more functions of any kind\t" + two);
        for (var line : Files.readAllLines(cases)) for (var phase : PHASES) {
            var c = line.split("\t"); var p = PreviewAndContracts.one(c[0], phase.equals("catalog") ? ReleaseCheck.NS + "access" : ReleaseCheck.ODRL + "use", ReleaseCheck.clause(c[1], c[2], c[3])); var results = new ArrayList<String>();
            for (var counted : List.of(false, true)) {
                if (counted) fresh(); else ReleaseCheck.start();
                String d; try { d = decision(p, ReleaseCheck.context(phase, ReleaseCheck.MEMBER, ReleaseCheck.EARLY, p)); } catch (NullPointerException e) { d = "crash of the older engine, no function"; }
                results.add(printed(p, phase) + d);
            }
            pairs++; if (!results.get(0).equals(results.get(1))) differ++;
        }
        System.out.println("clause forms and phases compared with and without counters\t" + pairs + "\nof these, another preview or another decision\t" + differ);
    }
    public static void main(String[] a) throws Exception {
        switch (a[0]) { case "shipped" -> shipped(Path.of(a[1])); case "every" -> everyClause(Path.of(a[1]), false); case "first" -> everyClause(Path.of(a[1]), true); default -> wholeContracts(Path.of(a[1])); }
    }
}
