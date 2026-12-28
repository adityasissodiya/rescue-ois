"""Where can each statement of the paper about code and manuals be checked? Looks up a piece of text in the released sources and writes down the file and the line.
Usage: python3 find_lines.py <folder with the sources>        Writes places.csv. Exit code 1 if a text is missing.
The folder holds the public repositories at these tags: tractusx-edc-0.12.4, tractusx-edc-0.13.0 (eclipse-tractusx/tractusx-edc), edc-0.15.1, edc-0.17.0
(eclipse-edc/Connector, the base of the older and of the newer release), and main-branch/docs/policies.md (tractusx-edc, commit 53862d1c, docs/architecture/policies.md)."""
import csv, sys
from pathlib import Path
me = Path(__file__).resolve().parent; root = Path(sys.argv[1])
old, new, base_old, base_new = "tractusx-edc-0.12.4", "tractusx-edc-0.13.0", "edc-0.15.1", "edc-0.17.0"
cx = "edc-extensions/cx-policy/src/main/java/org/eclipse/tractusx/edc/policy/cx/"; manual = "docs/usage/management-api-walkthrough/02_policies.md"; cp = "core/control-plane/"; api = "extensions/control-plane/api/management-api/policy-definition-api/src/main/java/org/eclipse/edc/connector/controlplane/api/management/policy/v3/PolicyDefinitionApiV3Controller.java"
monitor = "core/policy-monitor/policy-monitor-core/src/main/java/org/eclipse/edc/connector/policy/monitor/"
engine = "core/common/lib/policy-engine-lib/src/main/java/org/eclipse/edc/policy/engine/"; evaluator = "core/common/lib/policy-evaluator-lib/src/main/java/org/eclipse/edc/policy/evaluator/PolicyEvaluator.java"
plan_record = "docs/developer/decision-records/2024-08-16-policy-validation/README.md"; stored_rules = "docs/developer/decision-records/2026-01-27-adopt-cel-expressions/README.md"
step = "spi/common/policy-engine-spi/src/main/java/org/eclipse/edc/policy/engine/spi/plan/step/AtomicConstraintStep.java"
wanted = [
 ("The receiver's connector only compares the contract with the offer", (base_old, base_new), cp + "control-plane-contract/src/main/java/org/eclipse/edc/connector/controlplane/contract/validation/ContractValidationServiceImpl.java", ["if (!policyEquality.test(agreement.getPolicy()"]),
 ("The monitor belongs to the provider's connector", (base_old, base_new), monitor + "subscriber/StartMonitoring.java", ["PROVIDER.name().equals(started.getType())"]),
 ("By default, the monitor of the newer release checks every hour", (base_new,), monitor + "PolicyMonitorConfiguration.java", ['defaultValue = "PT1H"']),
 ("In the developers' tests, it checks every five seconds", (new,), "edc-tests/e2e-fixtures/src/testFixtures/java/org/eclipse/tractusx/edc/tests/participant/TractusxParticipantBase.java", ['"edc.policy.monitor.period", "PT5S"']),
 ("Placeholders return a fixed value", (old, new), cx + "common/BaseConstraintFunction.java", ["return true;"]),
 ("The code calls them placeholders (all of them: ../complete-connectors/results/placeholders-*.csv)", (old, new), cx + "usage/UsagePurposeConstraintFunction.java", ["This is a placeholder constraint function"]),
 ("The function for the purpose always says yes", (old, new), cx + "usage/UsagePurposeConstraintFunction.java", ["extends BaseConstraintFunction"]),
 ("Calendar days in UTC count, and the day of signing is the first", (new,), cx + "common/AbstractDataEndDurationDaysConstraintFunction.java", [".truncatedTo(ChronoUnit.DAYS)", ".plus(rightValue, ChronoUnit.DAYS))", "context.now().truncatedTo(ChronoUnit.DAYS).isBefore(expiryDate)"]),
 ("'No end date' is switched on for the monitor", (new,), cx + "CxPolicyExtension.java", ["var namesInPolicyMonitorScope = Set.of(", "                withCxPolicyNsPrefix(DATA_USAGE_END_DEFINITION),", "registerBindingSet(registry, namesInPolicyMonitorScope, POLICY_MONITOR_SCOPE);"]),
 ("Functions for the monitor exist only for the four deadlines", (new,), cx + "CxPolicyExtension.java", ["engine.registerFunction(PolicyMonitorContext.class"]),
 ("The refusal says 'agreement not found or not valid'", (base_old, base_new), cp + "control-plane-aggregate-services/src/main/java/org/eclipse/edc/connector/controlplane/services/transferprocess/TransferProcessProtocolServiceImpl.java", ["agreement not found or not valid"]),
 ("The manual: what cannot be evaluated counts as fulfilled", (old, new), manual, ["the Connector interprets policies it can't evaluate as true by default"]),
 ("The newer manual: the purpose is checked in the negotiation", (new,), manual, ["`UsagePurpose` constraints in the Usage Policy are evaluated during contract negotiation"]),
 ("The newest documentation: many clauses cannot be enforced technically", ("main-branch",), "docs/policies.md", ["it cannot enforce them technically"]),
 ("The newest documentation marks four types as checked", ("main-branch",), "docs/policies.md", ["checked against the partner's"]),
 ("The connector offers a preview and a check of the form, but no trial run", (base_old, base_new), api, ['@Path("{id}/validate")', '@Path("{id}/evaluationplan")']),
 ("The partner is told only the version of the protocol", (base_old, base_new), "spi/common/protocol-spi/src/main/java/org/eclipse/edc/protocol/spi/ProtocolVersion.java", ["public record ProtocolVersion(String version, String path, String binding)"]),
 # added for the revised text
 ("The developers call the connector the reference implementation for Catena-X", (new,), "docs/development/decision-records/2024-10-07-azure-distribution/README.md", ["Tractus-X Connector is the reference implementation for Catena-X"]),
 ("To make the preview, the engine asks each registered function for its name", (base_old, base_new), engine + "plan/PolicyEvaluationPlanner.java", [".map(entry -> entry.function.name())"]),
 ("The preview gives different reasons for 'outside the phase' and 'no function'", (base_old, base_new), engine + "plan/PolicyEvaluationPlanner.java", ["is not bound to scope '%s'\".formatted(leftValue, scope)", "is not bound to any function within scope '%s'"]),
 ("A clause outside the phase is taken out before the check", (base_old, base_new), engine + "ScopeFilter.java", ["registry.isInScope(literalExpression.asString(), scope) ? constraint : null"]),
 ("In the newer release, a clause that belongs to the phase but has no function counts as broken", (base_new,), evaluator, ["No evaluation function found"]),
 ("A ban fails when its function says yes", (base_old, base_new), evaluator, ["(result && ruleContext instanceof Prohibition)", "Prohibited constraint evaluated true"]),
 ("One broken permission or ban is enough for a no", (base_old, base_new), evaluator, ["return ruleProblems.isEmpty();"]),
 ("If the engine says no, the monitor ends the delivery", (base_old,), monitor + "manager/PolicyMonitorManagerImpl.java", ["new TerminateTransferCommand("]),
 ("If the engine says no, the monitor ends the delivery", (base_new,), monitor + "manager/PolicyMonitor.java", ["new TerminateTransferCommand("]),
 ("The functions for affiliated companies in regions say yes, for the permission and for the ban", (old, new), cx + "affiliates/AffiliatesRegionPermissionConstraintFunction.java", ["extends AffiliatesRegionBaseConstraintFunction<Permission, C>"]),
 ("The functions for affiliated companies in regions say yes, for the permission and for the ban", (old, new), cx + "affiliates/AffiliatesRegionProhibitionConstraintFunction.java", ["extends AffiliatesRegionBaseConstraintFunction<Prohibition, C>"]),
 ("The functions for affiliated companies in regions say yes, for the permission and for the ban", (old, new), cx + "affiliates/AffiliatesRegionBaseConstraintFunction.java", ["extends ValueValidatingConstraintFunction<T, C>"]),
 ("The functions for affiliated companies in regions say yes, for the permission and for the ban", (old, new), cx + "common/ValueValidatingConstraintFunction.java", ["extends BaseConstraintFunction<T, C>"]),
 ("In the older release, the function for the 30 days says yes without looking at the clock", (old,), cx + "datausage/DataUsageEndDurationDaysConstraintFunction.java", ["return true;"]),
 ("In the newer release, the function of the same name counts days", (new,), cx + "datausage/DataUsageEndDurationDaysConstraintFunction.java", ["extends AbstractDataEndDurationDaysConstraintFunction<Permission, C>"]),
 # added on 27 December 2026
 ("The preview reports two things separately: whether a step is filtered, and the name of its function", (base_old, base_new), step, ["return !filteringReasons.isEmpty();", "String functionName) implements ConstraintStep"]),
 ("All conditions of a permission have to hold; the engine stops at the first one that fails", (base_old, base_new), evaluator, ["andConstraint.getConstraints().stream().allMatch("]),
 ("A permission or a duty fails when a function says no", (base_old, base_new), evaluator, ["(!result && !(ruleContext instanceof Prohibition)"]),
 # added on 28 December 2026
 ("The preview is meant to outline the steps without running them, like EXPLAIN in SQL, and to say which functions will be invoked", (base_old, base_new), plan_record, ["without running the policy evaluation", "`EXPLAIN` equivalent of the SQL world", "Which policy functions will be invoked during the evaluation"]),
 ("Every function that is registered goes into one list; nothing looks for a second one", (base_old, base_new), engine + "PolicyEngineImpl.java", ["constraintFunctions.add(new ConstraintFunctionEntry(contextType, type, key, function))"]),
 ("If a clause has two functions, the preview names the first one", (base_old, base_new), engine + "plan/PolicyEvaluationPlanner.java", ["return constraintFunctions.getOrDefault(key, new ArrayList<>())", ".findFirst()"]),
 ("If a clause has two functions, the engine asks the last one: it replaces the one before", (base_old, base_new), evaluator, ["permissionFunctions.put(key, function);", "prohibitionFunctions.put(key, function);", "dutyFunctions.put(key, function);", "functions.get(leftRawValue)"]),
 ("In both releases, the functions for the framework agreement and the membership choose their clauses themselves", (old, new), cx + "CxPolicyExtension.java", ["Permission.class, new FrameworkAgreementConstraintFunction<>())", "Permission.class, new MembershipCredentialConstraintFunction<>())"]),
 ("The preview asks such a function only if none is registered under the name of the clause", (base_old, base_new), engine + "plan/PolicyEvaluationPlanner.java", [".or(() -> dynamicConstraintFunctions"]),
 ("The engine does the same", (base_old, base_new), evaluator, [".orElseGet(() -> getDynamicFunction(leftRawValue, dynamicFunctions))"]),
 ("The developers' tests: on the day of signing, a period of one day passes and a period of zero days fails", (new,), cx.replace("/main/", "/test/") + "common/AbstractDataEndDurationDaysConstraintFunctionTest.java", ["function.evaluate(Operator.EQ, 1, null, validContext)", "function.evaluate(Operator.EQ, 0, null, expiredContext)"]),
 ("The migration guide says that it is no complete list", (new,), "docs/migration/2026_06-Version_0.12.x_0.13.x.md", ["This document is not a comprehensive feature list."]),
 ("The general project adopts rules that are stored as expressions and change without a new deployment; not in the default bundles", (base_new,), stored_rules, ["without redeploying the EDC runtime", "in the default BOMs at first"]),
 ("One class answers for all such rules, and it has no name of its own for each of them", (base_new,), "core/common/cel-core/src/main/java/org/eclipse/edc/policy/cel/function/CelExpressionFunction.java", ["public record CelExpressionFunction<", "engine.canEvaluate(leftOperand.toString())"]),
 ("A function without a name of its own gets the name of its class", (base_old, base_new), "spi/common/policy-engine-spi/src/main/java/org/eclipse/edc/policy/engine/spi/DynamicAtomicConstraintRuleFunction.java", ["return getClass().getSimpleName();"]),
]
rows, bad = [], 0
for statement, sources, file, texts in wanted:
    for source in sources:
        lines = (root / source / file).read_text(encoding="utf-8").splitlines()
        for text in texts:
            hits = [i for i, l in enumerate(lines, 1) if text in l]; bad += not hits
            rows.append([statement, source, file.split("/")[-1] if source == "main-branch" else file, " ".join(map(str, hits)) or "NOT FOUND", text.strip()])
with (me / "places.csv").open("w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(["statement in the paper", "source", "file", "lines", "text found there"]); w.writerows(rows)
print(f"{len(rows)} texts looked up for {len(wanted)} statements, {bad} missing"); [print("NOT FOUND:", r) for r in rows if r[3] == "NOT FOUND"]; sys.exit(1 if bad else 0)
