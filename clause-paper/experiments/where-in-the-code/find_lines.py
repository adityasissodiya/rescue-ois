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
