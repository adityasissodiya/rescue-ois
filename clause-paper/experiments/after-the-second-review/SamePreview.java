// Prints the complete preview ("evaluation plan") of one contract per deadline clause, with every field, so that two releases can be compared word for word.
import java.lang.reflect.Modifier;
import java.util.*;
import org.eclipse.edc.policy.model.*;

public final class SamePreview {
    static void print(Object o, String name, String pad) throws Exception {
        if (o == null || o instanceof String || o instanceof Boolean || o instanceof Number) { System.out.println(pad + name + ": " + o); return; }
        if (o instanceof Collection<?> c) { System.out.println(pad + name + ": " + c.size() + " entries"); for (var x : c) print(x, "-", pad + "  "); return; }
        if (!o.getClass().getName().contains(".engine.spi.plan.")) { System.out.println(pad + name + ": " + (o instanceof Constraint || o instanceof Rule ? o.toString().replaceAll("@[0-9a-f]+", "") : o.getClass().getSimpleName())); return; }
        System.out.println(pad + name + ": " + o.getClass().getSimpleName());
        var m = new ArrayList<>(List.of(o.getClass().getMethods())); m.sort(Comparator.comparing(x -> x.getName()));
        for (var x : m) if (x.getParameterCount() == 0 && !Modifier.isStatic(x.getModifiers()) && x.getDeclaringClass() != Object.class && !Set.of("hashCode", "toString").contains(x.getName())) { x.setAccessible(true); print(x.invoke(o), x.getName(), pad + "  "); }
    }
    public static void main(String[] a) throws Exception {
        ReleaseCheck.start();
        String[][] terms = {{"permission", "DataUsageEndDate", "2036-01-01T00:00:00Z"}, {"permission", "DataUsageEndDurationDays", "3650"}, {"obligation", "DataProvisioningEndDate", "2036-01-01T00:00:00Z"}, {"obligation", "DataProvisioningEndDurationDays", "3650"}};
        for (var t : terms) for (var phase : List.of("contract.negotiation", "transfer.process", "policy.monitor")) {
            var term = PreviewAndContracts.asReceived(t[1], "eq", t[2]); var base = new ArrayList<Constraint>(List.of(PreviewAndContracts.asReceived("FrameworkAgreement", "eq", "DataExchangeGovernance:1.0"), PreviewAndContracts.asReceived("UsagePurpose", "isAnyOf", "cx.circular.dpp:1")));
            var duty = t[0].equals("obligation"); if (!duty) base.add(term);
            var p = ReleaseCheck.policy(ReleaseCheck.ODRL + "use", ReleaseCheck.and(base), List.of(), duty ? List.of(term) : List.of());
            System.out.println("##### " + t[1] + " @ " + phase); print(ReleaseCheck.engine.createEvaluationPlan(phase, p), "plan", "");
        }
    }
}
