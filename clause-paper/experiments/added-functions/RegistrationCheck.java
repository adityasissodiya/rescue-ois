import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.time.Instant;
import java.util.*;
import org.eclipse.edc.policy.model.*;
import org.eclipse.edc.policy.engine.spi.AtomicConstraintRuleFunction;
import org.eclipse.edc.connector.controlplane.contract.spi.policy.ContractNegotiationPolicyContext;

// First check of this folder: what do additional constant functions change in release 0.13.0? Started by constant_functions.py.
// Written by ChatGPT (OpenAI) on 28 December 2026. Only this comment is ours. The seven constant functions are older: PreviewAndContracts.repair(), 25 December.
// Reuse each Policy instance within a comparison. Never compare Java object IDs across JVMs.
public final class RegistrationCheck {
    static final List<String> phases = List.of("contract.negotiation","transfer.process","policy.monitor");
    static final Map<String,Policy> policies = new LinkedHashMap<>();
    static int calls;

    static void readPolicies(Path file) throws IOException {
        var groups = new LinkedHashMap<String,Map<String,List<Constraint>>>();
        for (String line : Files.readAllLines(file)) {
            String[] c = line.split("\t");
            groups.computeIfAbsent(c[0], k -> new HashMap<>()).computeIfAbsent(c[1], k -> new ArrayList<>())
                .add(PreviewAndContracts.asReceived(c[2], c[3], c[4]));
        }
        groups.forEach((id, m) -> policies.put(id, ReleaseCheck.policy(ReleaseCheck.ODRL + "use",
            ReleaseCheck.and(m.get("permission")), ReleaseCheck.and(m.get("prohibition")),
            ReleaseCheck.and(m.get("obligation")))));
    }
    interface Writer { void print() throws Exception; }
    static String capture(Writer action) throws Exception {
        var old = System.out;
        var stream = new ByteArrayOutputStream();
        try (var ps = new PrintStream(stream, true, StandardCharsets.UTF_8)) {
            System.setOut(ps);
            action.print();
        } finally { System.setOut(old); }
        return stream.toString(StandardCharsets.UTF_8);
    }
    static String printed(Policy p, String phase) throws Exception {
        return capture(() -> SamePreview.print(ReleaseCheck.engine.createEvaluationPlan(phase, p), "plan", ""));
    }
    static String decision(Policy p, String phase) {
        return ReleaseCheck.engine.evaluate(p, ReleaseCheck.context(phase, ReleaseCheck.MEMBER, ReleaseCheck.EARLY, p))
            .succeeded() ? "accepted" : "refused";
    }
    // Hold the extra registration site and key fixed. Vary only the returned Boolean.
    // Use a freshly initialized engine for each arm.
    static void control(boolean value) throws Exception {
        ReleaseCheck.start();
        Policy p = policies.get("B");
        String phase = phases.get(0);
        String plan = printed(p,phase), before = decision(p,phase);
        calls = 0;
        ReleaseCheck.engine.registerFunction(ContractNegotiationPolicyContext.class, Prohibition.class,
            ReleaseCheck.NS + "UsageRestriction",
            new AtomicConstraintRuleFunction<Prohibition,ContractNegotiationPolicyContext>() {
                public String name() { return "RegistrationProbe"; }
                public boolean evaluate(Operator op, Object v, Prohibition rule, ContractNegotiationPolicyContext ctx) {
                    calls++;
                    return value;
                }
            });
        String afterPlan = printed(p,phase);
        int plannerCalls = calls;
        String displayed = afterPlan.lines().filter(line -> line.contains("UsageRestrictionConstraintFunction")
            || line.contains("RegistrationProbe")).map(String::strip).reduce((a,b) -> a + " | " + b).orElse("(absent)");
        String after = decision(p,phase);
        System.out.println("control\t" + value + "\t" + plan.equals(afterPlan) + "\t" + before + "\t" + after
            + "\t" + plannerCalls + "\t" + (calls-plannerCalls) + "\t" + displayed);
    }
    public static void main(String[] args) throws Exception {
        ReleaseCheck.start();
        readPolicies(Path.of(args[0]));
        var plans = new LinkedHashMap<String,String>();
        var decisions = new LinkedHashMap<String,String>();
        for (var entry : policies.entrySet()) for (String phase : phases) {
            var key = entry.getKey() + "\t" + phase;
            plans.put(key,printed(entry.getValue(),phase));
            decisions.put(key,decision(entry.getValue(),phase));
        }
        var grid = Files.readAllLines(Path.of(args[1]));
        var signed = Instant.parse("2027-03-15T16:45:00Z");
        var now = Instant.parse("2027-04-14T09:00:00Z");
        var duration = AskTheEngine.contract("permission","DataUsageEndDurationDays","30");
        var timestamp = AskTheEngine.contract("permission","DataUsageEndDate","2027-04-14T16:45:00Z");
        for (String arm : List.of("original","changed")) {
            if (arm.equals("changed")) PreviewAndContracts.repair();
            Files.writeString(Path.of(args[2], arm + ".tsv"),capture(() -> AskTheEngine.answers(grid)));
            System.out.println("morning\t" + arm + "\t" + AskTheEngine.ask(duration,"start",signed,now)
                + "\t" + AskTheEngine.ask(timestamp,"start",signed,now));
            for (var entry : policies.entrySet()) for (String phase : phases) {
                var key = entry.getKey() + "\t" + phase;
                var same = plans.get(key).equals(printed(entry.getValue(),phase));
                var outcome = decision(entry.getValue(),phase);
                if (arm.equals("original")) {
                    if (!same || !outcome.equals(decisions.get(key))) throw new AssertionError("Unstable baseline " + key);
                } else {
                    System.out.println("pair\t" + key + "\t" + same + "\t" + decisions.get(key) + "\t" + outcome);
                }
            }
        }
        control(true);
        control(false);
    }
}
