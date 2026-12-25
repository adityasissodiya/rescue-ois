import org.eclipse.edc.connector.controlplane.catalog.spi.policy.CatalogPolicyContext;
import org.eclipse.edc.connector.controlplane.contract.spi.policy.ContractNegotiationPolicyContext;
import org.eclipse.edc.connector.controlplane.contract.spi.policy.TransferProcessPolicyContext;
import org.eclipse.edc.connector.controlplane.contract.spi.types.agreement.ContractAgreement;
import org.eclipse.edc.connector.policy.monitor.spi.PolicyMonitorContext;
import org.eclipse.edc.iam.verifiablecredentials.spi.model.CredentialSubject;
import org.eclipse.edc.iam.verifiablecredentials.spi.model.Issuer;
import org.eclipse.edc.iam.verifiablecredentials.spi.model.VerifiableCredential;
import org.eclipse.edc.participant.spi.ParticipantAgent;
import org.eclipse.edc.policy.engine.PolicyEngineImpl;
import org.eclipse.edc.policy.engine.RuleBindingRegistryImpl;
import org.eclipse.edc.policy.engine.ScopeFilter;
import org.eclipse.edc.policy.engine.spi.PolicyContext;
import org.eclipse.edc.policy.engine.validation.RuleValidator;
import org.eclipse.edc.policy.model.*;
import org.eclipse.edc.spi.result.StoreResult;
import org.eclipse.tractusx.edc.policy.cx.CxPolicyExtension;
import org.eclipse.tractusx.edc.spi.identity.mapper.BdrsClient;
import org.eclipse.tractusx.edc.validation.businesspartner.spi.store.BusinessPartnerStore;
import java.nio.file.*;
import java.time.Instant;
import java.util.*;

/**
 * Asks the policy engine (Eclipse Dataspace Components) together with the clause checks of the Catena-X reference connector
 * (Tractus-X EDC). Both are the released sources, unchanged. The connector registers its checks itself.
 * Not covered: the web interface and the messages between two connectors.
 */
public class ReleaseCheck {
    static final String NS = "https://w3id.org/catenax/2025/9/policy/", CRED = "https://w3id.org/catenax/credentials/", ODRL = "http://www.w3.org/ns/odrl/2/";
    static final Instant SIGNED = Instant.parse("2026-01-01T00:00:00Z"), EARLY = Instant.parse("2026-01-02T00:00:00Z"), LATE = Instant.parse("2040-01-01T00:00:00Z");
    static PolicyEngineImpl engine;

    static void start() throws Exception {
        var bindings = new RuleBindingRegistryImpl();
        engine = new PolicyEngineImpl(new ScopeFilter(bindings), new RuleValidator(bindings));
        engine.registerScope("catalog", CatalogPolicyContext.class);                       // the core registers these four phases
        engine.registerScope("contract.negotiation", ContractNegotiationPolicyContext.class);
        engine.registerScope("transfer.process", TransferProcessPolicyContext.class);
        engine.registerScope("policy.monitor", PolicyMonitorContext.class);
        bindings.bind(ODRL + "use", "policy.monitor");                                     // as in the core's PolicyMonitorExtension
        var connector = new CxPolicyExtension();
        set(connector, "bdrsClient", new BdrsClient() {
            public String resolveDid(String bpn) { return bpn.equals("BPNL012345678910") ? "did:web:member" : "did:web:unknown"; }
            public String resolveBpn(String did) { return did.equals("did:web:member") ? "BPNL012345678910" : "BPNL000000000009"; }
        });
        set(connector, "store", new BusinessPartnerStore() {
            public StoreResult<List<String>> resolveForBpn(String bpn) { return bpn.equals("BPNL012345678910") ? StoreResult.success(List.of("ecu-suppliers")) : StoreResult.notFound(bpn); }
            public StoreResult<List<String>> resolveForBpnGroup(String g) { return StoreResult.success(List.of()); }
            public StoreResult<List<String>> resolveForBpnGroups() { return StoreResult.success(List.of()); }
            public StoreResult<Void> save(String b, List<String> g) { return StoreResult.success(); }
            public StoreResult<Void> delete(String b) { return StoreResult.success(); }
            public StoreResult<Void> update(String b, List<String> g) { return StoreResult.success(); }
        });
        connector.registerFunctions(engine);                                               // the released connector's own registration
        CxPolicyExtension.registerBindings(bindings);
    }
    static void set(Object o, String field, Object value) throws Exception { var f = o.getClass().getDeclaredField(field); f.setAccessible(true); f.set(o, value); }

    static VerifiableCredential certificate(String type, String... claim) {
        var s = CredentialSubject.Builder.newInstance().id("subject");
        s.claim(CRED + "holderIdentifier", "did:web:member");
        for (int i = 0; i < claim.length; i += 2) s.claim(CRED + claim[i], claim[i + 1]);
        return VerifiableCredential.Builder.newInstance().id(type).types(List.of("VerifiableCredential", CRED + type)).issuer(new Issuer("did:web:issuer", Map.of()))
                .issuanceDate(SIGNED).expirationDate(LATE).credentialSubject(s.build()).build();
    }
    static final ParticipantAgent MEMBER = new ParticipantAgent("did:web:member", Map.of("vc", List.of(certificate("MembershipCredential"),
            certificate("DataExchangeGovernanceCredential", "contractVersion", "1.0"), certificate("BpnCredential", "bpn", "BPNL012345678910"))), Map.of());
    static final ParticipantAgent UNKNOWN = new ParticipantAgent("did:web:unknown", Map.of(), Map.of());

    static AtomicConstraint clause(String name, String op, String value) {
        Object right = op.startsWith("is") && !name.startsWith("BusinessPartner") ? new ArrayList<>(List.of(value.split("\\|"))) : value;
        var o = switch (op) { case "eq" -> Operator.EQ; case "isAnyOf" -> Operator.IS_ANY_OF; case "isAllOf" -> Operator.IS_ALL_OF; case "isNoneOf" -> Operator.IS_NONE_OF; default -> throw new IllegalArgumentException(op); };
        return AtomicConstraint.Builder.newInstance().leftExpression(new LiteralExpression(NS + name)).operator(o).rightExpression(new LiteralExpression(right)).build();
    }
    static Policy policy(String action, List<Constraint> permission, List<Constraint> prohibition, List<Constraint> obligation) {
        var use = Action.Builder.newInstance().type(action).build();
        var p = Policy.Builder.newInstance().type(PolicyType.SET);
        var permit = Permission.Builder.newInstance().action(use); permission.forEach(permit::constraint); p.permission(permit.build());
        if (!prohibition.isEmpty()) { var r = Prohibition.Builder.newInstance().action(use); prohibition.forEach(r::constraint); p.prohibition(r.build()); }
        if (!obligation.isEmpty()) { var r = Duty.Builder.newInstance().action(use); obligation.forEach(r::constraint); p.duty(r.build()); }
        return p.build();
    }
    static PolicyContext context(String phase, ParticipantAgent partner, Instant now, Policy policy) {
        var agreement = ContractAgreement.Builder.newInstance().id("a").agreementId("a").providerId("p").consumerId("c").assetId("x").policy(policy).contractSigningDate(SIGNED.getEpochSecond()).participantContextId("p").build();
        return switch (phase) {
            case "catalog" -> new CatalogPolicyContext(partner);
            case "contract.negotiation" -> new ContractNegotiationPolicyContext(partner);
            case "transfer.process" -> new TransferProcessPolicyContext(partner, agreement, now);
            default -> new PolicyMonitorContext(now, agreement);
        };
    }
    static String text(org.eclipse.edc.spi.result.Result<Void> r) { return r.succeeded() ? "" : r.getFailureDetail().replaceAll("\\s+", " ").replace(NS, "").replace(ODRL, ""); }

    /** One contract per clause, in every phase, for two partners, two dates and two values: 8 situations. */
    static void clauses(Path file) throws Exception {
        System.out.println("rule\tclause\tphase\tpartner\tdate\tvalue\tanswer\treason");
        for (var line : Files.readAllLines(file)) {
            var c = line.split("\t");                                                     // rule, clause, operator, value from the standard, other value
            for (var phase : List.of("catalog", "contract.negotiation", "transfer.process", "policy.monitor"))
                for (var partner : List.of(MEMBER, UNKNOWN)) for (var now : List.of(EARLY, LATE)) for (var value : List.of(c[3], c[4])) {
                    var one = List.<Constraint>of(clause(c[1], c[2], value)); var none = List.<Constraint>of();
                    var p = policy(phase.equals("catalog") ? NS + "access" : ODRL + "use", c[0].equals("permission") ? one : none, c[0].equals("prohibition") ? one : none, c[0].equals("obligation") ? one : none);
                    String answer, reason;
                    try { var r = engine.evaluate(p, context(phase, partner, now, p)); answer = r.succeeded() ? "ACCEPTED" : "REFUSED"; reason = text(r); }
                    catch (NullPointerException e) { answer = "CRASHED"; reason = "NullPointerException in the engine"; }          // engines before January 2026
                    System.out.println(String.join("\t", c[0], c[1], phase, partner == MEMBER ? "member" : "unknown", now == EARLY ? "early" : "late", value.equals(c[3]) ? "standard" : "other", answer, reason));
                }
        }
    }
    static List<Constraint> and(List<Constraint> l) { return l == null ? List.of() : List.of(AndConstraint.Builder.newInstance().constraints(l).build()); }

    public static void main(String[] a) throws Exception { start(); clauses(Path.of(a[1])); }
}
