# Graph Report - rescue-ois  (2026-11-06)

## Corpus Check
- 287 files · ~100,167 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 110 file(s) not represented in the graph (top: .tex 31, .jsonl 27, (none) 16)
- WARNING: 110 of 397 files seen (28%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 1958 nodes · 3699 edges · 195 communities (100 shown, 95 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 159 edges (avg confidence: 0.87)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- CRDT Baseline Eval
- Edge Audit Forwarder
- Raft Baseline (Go)
- Netem Propagation Eval
- LaTeX Table Generation
- Fleet Scaling Eval
- LWW Element Set CRDT
- Python Import Stubs
- Services and Baselines Docs
- Truth Oracle and Metrics
- Parameter Search Harness
- Tablet Tile Cache (Kotlin)
- Command Partition Eval
- Raft Authority Eval
- Netem Schedule Eval
- Release Workflow
- CRDT Compose Config
- Raft Compose Config
- CI Workflow
- Authority Simulation
- Core Event Acceptance
- Network Fault Model
- Signed Records and Devices
- Fenced Promotion Eval
- Experiment Specs
- Journal Handoff Checks
- Plot Generation
- Sync-API Bootstrap
- Data Anonymization
- Sync-API Auth
- Epoch Validation Tests
- Baseline Table Builder
- Sync-API Models
- Protocol Simulator Tests
- Protocol State Invariants
- TLA+ Verification
- Audit-API Service
- Promotion Authority ADRs
- Audit-API Models
- Outbox Push Flow
- Community 40
- Community 41
- Community 42
- Community 43
- Community 44
- Community 45
- Community 46
- Community 47
- Community 48
- Community 49
- Community 50
- Community 51
- Community 52
- Community 53
- Community 54
- Community 55
- Community 56
- Community 57
- Community 58
- Community 59
- Community 60
- Community 61
- Community 62
- Community 63
- Community 64
- Community 65
- Community 66
- Community 67
- Community 68
- Community 69
- Community 70
- Community 71
- Community 72
- Community 73
- Community 74
- Community 75
- Community 76
- Community 77
- Community 78
- Community 79
- Community 80
- Community 81
- Community 82
- Community 83
- Community 84
- Community 85
- Community 86
- Community 87
- Community 88
- Community 89
- Community 90
- Community 91
- Community 92
- Community 93
- Community 94
- Community 95
- Community 96
- Community 97
- Community 98
- Community 99
- Community 100
- Community 101
- Community 102
- Community 103
- Community 104
- Community 105
- Community 106
- Community 107
- Community 108
- Community 109
- Community 110
- Community 111
- Community 112
- Community 113
- Community 114
- Community 115
- Community 116
- Community 117
- Community 118
- Community 119
- Community 120
- Community 121
- Community 122
- Community 123
- Community 124
- Community 125
- Community 126
- Community 127
- Community 128
- Community 133
- Community 134
- Community 135
- Community 136
- Community 137
- Community 138
- Community 139
- Community 140
- Community 141
- Community 143
- Community 144
- Community 145
- Community 146
- Community 147
- Community 148
- Community 149
- Community 150
- Community 151
- Community 172
- Community 173
- Community 174
- Community 175
- Community 176
- Community 177
- Community 178
- Community 179
- Community 180
- Community 181
- Community 182
- Community 183
- Community 184
- Community 185
- Community 186
- Community 187
- Community 188
- Community 189
- Community 190

## God Nodes (most connected - your core abstractions)
1. `Sim` - 38 edges
2. `Device` - 24 edges
3. `run_experiment()` - 23 edges
4. `measure()` - 23 edges
5. `Record` - 22 edges
6. `timeline()` - 22 edges
7. `Docs Index` - 22 edges
8. `ProtocolState` - 21 edges
9. `Kind` - 21 edges
10. `Prototype Guide` - 19 edges

## Surprising Connections (you probably didn't know these)
- `L1: acknowledged timeout keeps one acceptor when T-T' > eps` --semantically_similar_to--> `F1: S4 fails on multi-hop relay; acknowledged T' fixes it`  [INFERRED] [semantically similar]
  paper/TCPS_PLAN.md → testbed/FINDINGS.md
- `L2: settlement never revokes a confirmed verdict` --semantically_similar_to--> `F2: settlement safe but not live; closing rule`  [INFERRED] [semantically similar]
  paper/TCPS_PLAN.md → testbed/FINDINGS.md
- `edge DB migrations (forward-only)` --semantically_similar_to--> `core DB migrations (forward-only)`  [INFERRED] [semantically similar]
  edge/db/migrations/README.md → core/db/migrations/README.md
- `Sync status bars preview` --semantically_similar_to--> `TopBar component (TopBar.jsx)`  [INFERRED] [semantically similar]
  preview/components_status.html → ui_kits/tablet/index.html
- `Fenced-promotion protocol cost (phases A/B/C medians)` --semantically_similar_to--> `Strict promotion (fence epoch, revoke authority)`  [INFERRED] [semantically similar]
  paper/TRACEABILITY.md → formal/tla/README.md

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Testbed, prototype and formal models as the repo's three bodies of evidence** — readme_testbed, readme_prototype, readme_formal_models [EXTRACTED 1.00]
- **Tiered Sync design preview pages** — preview_brand_overview, preview_colors_base, preview_colors_semantic, preview_components_badges, preview_components_buttons, preview_components_cards, preview_components_status, preview_type_paper, preview_type_tablet [EXTRACTED 1.00]
- **Core to edge baseline and audit sync flow** — core_publisher_readme, core_sync_api_readme, edge_syncd_readme, edge_package_cache_readme, edge_audit_forwarder_readme, core_audit_api_readme [INFERRED 0.85]
- **Command failover fencing mechanisms** — docs_runbooks_command_failover_lease_fencing, docs_runbooks_command_failover_self_demotion, docs_adr_0004_promotion_authority_model_command_epoch [INFERRED 0.85]
- **Six synchronization flows** — docs_architecture_sync_protocol_flow1_baseline, docs_architecture_sync_protocol_flow2_bootstrap, docs_architecture_sync_protocol_flow3_tablet, docs_architecture_sync_protocol_flow4_responder_to_command, docs_architecture_sync_protocol_flow5_command_to_core, docs_architecture_sync_protocol_flow6_failure_recovery [EXTRACTED 1.00]
- **Weak-promotion counterexample traces refuting three invariants** — formal_tla_weak_counterexample_single_authority_trace, formal_tla_weak_counterexample_epoch_trace, formal_tla_weak_counterexample_forked_journal_trace [EXTRACTED 1.00]
- **TCPS manuscript contributions and supporting results** — paper_tcps_plan_contribution_c1, paper_tcps_plan_contribution_c2, paper_tcps_plan_contribution_c3, paper_tcps_plan_result_l1, paper_tcps_plan_result_l2 [EXTRACTED 1.00]
- **Testbed proposed fixes (acked timeout, acceptance effect, closing settlement)** — testbed_findings_f1_acked_timeout, testbed_findings_f3_effect_on_acceptance, testbed_findings_f2_settlement [EXTRACTED 1.00]
- **Measured evaluation result figures** — paper_figures_fig_fleet_scaling, paper_figures_fig_netem_schedule, paper_figures_fig_promotion_cost, paper_figures_fig_recovery [INFERRED 0.85]

## Communities (195 total, 95 thin omitted)

### Community 0 - "CRDT Baseline Eval"
Cohesion: 0.08
Nodes (57): apply_netem(), collect_environment(), full_sync(), get_json(), http_json(), main(), now_iso(), parse_args() (+49 more)

### Community 1 - "Edge Audit Forwarder"
Cohesion: 0.08
Nodes (37): _forward_incident(), _forward_once(), _heartbeat(), incident_cursor_key(), lease_is_valid(), mark_demoted(), renew_lease(), run() (+29 more)

### Community 2 - "Raft Baseline (Go)"
Cohesion: 0.06
Nodes (18): defaultAdvertiseAddr(), envBool(), main(), splitPeers(), New(), splitPeer(), Event, JournalFSM (+10 more)

### Community 3 - "Netem Propagation Eval"
Cohesion: 0.08
Nodes (35): apply_netem(), collect_environment(), docker_exec(), http_post_json(), journal_count(), main(), measure_cell(), now_iso() (+27 more)

### Community 4 - "LaTeX Table Generation"
Cohesion: 0.11
Nodes (30): _cell(), _commit(), _faults(), _fmt(), Macro, _margin_thresholds(), _policy_costs(), _s4_flapping() (+22 more)

### Community 5 - "Fleet Scaling Eval"
Cohesion: 0.10
Nodes (28): collect_environment(), ensure_edge_schema(), ensure_fleet(), git_tree_state(), guard_memory(), host_memory_state(), http_get_ok(), journal_count() (+20 more)

### Community 6 - "LWW Element Set CRDT"
Cohesion: 0.11
Nodes (15): ElementState, FieldValue, LWWElementSet, Operation, Version, delete(), DeleteRequest, edit() (+7 more)

### Community 7 - "Python Import Stubs"
Cohesion: 0.06
Nodes (7): _require_integration(), test_journal_batch_accepts_optional_command_epoch(), test_journal_events_pages_in_sequence_order(), test_journal_events_rejects_oversized_limit(), test_promote_is_monotonic_and_serialized(), test_promote_unknown_incident_is_404(), test_stale_epoch_batch_is_rejected_before_any_write()

### Community 8 - "Services and Baselines Docs"
Cohesion: 0.06
Nodes (41): CRDT-LWW baseline (LWW Element Set), Raft baseline (3-voter hashicorp/raft), core DB migrations (forward-only), feed-importer service, publisher service, sync-api service, edge DB migrations (forward-only), ops-api service (+33 more)

### Community 9 - "Truth Oracle and Metrics"
Cohesion: 0.13
Nodes (24): acts_table(), _first(), _round(), act_at(), _apply(), classify(), holder_at(), _key() (+16 more)

### Community 10 - "Parameter Search Harness"
Cohesion: 0.14
Nodes (22): search_config(), main(), _run_one(), decision_table(), measure(), make_policy(), Policy, with_params() (+14 more)

### Community 11 - "Tablet Tile Cache (Kotlin)"
Cohesion: 0.07
Nodes (6): TileCache, EdgeApiClient, SyncManager, OfflineTileProvider, SyncManagerTest, TileCacheTest

### Community 12 - "Command Partition Eval"
Cohesion: 0.15
Nodes (27): apply_migrations_if_needed(), collect_environment(), compose_projects(), container_connected(), core_count(), current_command_epoch(), docker_container_names(), docker_exec() (+19 more)

### Community 13 - "Raft Authority Eval"
Cohesion: 0.13
Nodes (20): classify_isolated_write(), cluster_roles(), _collect(), collect_environment(), connect(), disconnect(), event(), git_tree_state() (+12 more)

### Community 14 - "Netem Schedule Eval"
Cohesion: 0.14
Nodes (19): apply_regime(), BacklogSampler, collect_environment(), container_ip(), docker_exec(), git_tree_state(), journal_seqs(), main() (+11 more)

### Community 15 - "Release Workflow"
Cohesion: 0.07
Nodes (29): name, permissions, runs-on, steps, strategy, env, IMAGE_NAMESPACE, REGISTRY (+21 more)

### Community 16 - "CRDT Compose Config"
Cohesion: 0.08
Nodes (27): build, cap_add, container_name, environment, ports, build, cap_add, container_name (+19 more)

### Community 17 - "Raft Compose Config"
Cohesion: 0.11
Nodes (27): aliases, external, name, HTTP_ADDR, NODE_ID, RAFT_ADVERTISE, RAFT_BIND, RAFT_BOOTSTRAP (+19 more)

### Community 18 - "CI Workflow"
Cohesion: 0.08
Nodes (27): jobs, kotlin, python, name, runs-on, steps, service, name (+19 more)

### Community 20 - "Core Event Acceptance"
Cohesion: 0.14
Nodes (11): accept_event_batch(), AcceptAck, AcceptBatch, fetch_core_epoch(), get_current_epoch(), get_epoch_for_incident(), IncomingEvent, init_epoch_cache() (+3 more)

### Community 21 - "Network Fault Model"
Cohesion: 0.15
Nodes (6): apply_case(), forest_fire_links(), Interval, Link, random_flaps(), Attempt

### Community 22 - "Signed Records and Devices"
Cohesion: 0.16
Nodes (4): Record, Verdict, Device, Heartbeat

### Community 23 - "Fenced Promotion Eval"
Cohesion: 0.23
Nodes (16): collect_environment(), docker_exec(), fetch_journal(), get_git_commit(), http_post_event(), install_new_epoch(), main(), now_iso() (+8 more)

### Community 24 - "Experiment Specs"
Cohesion: 0.20
Nodes (15): _cfg(), clock(), detect(), faults(), lease(), margin(), matrix(), _run() (+7 more)

### Community 25 - "Journal Handoff Checks"
Cohesion: 0.12
Nodes (3): JournalHandoffState, test_handoff_rejects_stale_epoch_and_extends_prefix(), test_weak_promotion_without_handoff_forks_journal()

### Community 26 - "Plot Generation"
Cohesion: 0.16
Nodes (9): fig_recovery(), load_records(), main(), load_sizes(), main(), load_jsonl(), main(), step_resample() (+1 more)

### Community 27 - "Sync-API Bootstrap"
Cohesion: 0.18
Nodes (5): get_bootstrap(), get_command_epoch(), get_events(), get_journal_events(), get_last_acked_seq()

### Community 28 - "Data Anonymization"
Cohesion: 0.19
Nodes (12): anonymize_file(), main(), scrub_environment(), scrub_path_string(), walk(), format_seconds(), format_states(), main() (+4 more)

### Community 29 - "Sync-API Auth"
Cohesion: 0.12
Nodes (3): require_edge_identity(), get_package(), get_tile()

### Community 30 - "Epoch Validation Tests"
Cohesion: 0.24
Nodes (9): test_append_event_not_implemented(), test_current_state_not_implemented(), validate_request_epoch(), test_503_when_command_cache_not_initialised(), test_accept_when_request_epoch_matches_current(), test_reject_future_epoch_with_409(), test_reject_missing_header_with_409(), test_reject_stale_epoch_with_409() (+1 more)

### Community 31 - "Baseline Table Builder"
Cohesion: 0.24
Nodes (8): command_partition_summary(), load(), main(), fmt_ms(), load_jsonl(), main(), write_fleet_table(), write_schedule_table()

### Community 32 - "Sync-API Models"
Cohesion: 0.20
Nodes (9): BootstrapResponse, EpochPromoteRequest, EpochPromoteResponse, IncidentEvent, JournalBatch, JournalBatchAck, JournalEventsResponse, post_journal_batch() (+1 more)

### Community 35 - "TLA+ Verification"
Cohesion: 0.15
Nodes (14): TLA+ safety verification README, RescueOIS.tla specification, Strict promotion (fence epoch, revoke authority), TLC configs (small/medium/large/weak variants), TLC runs record (RUNS.md), Strict large config: 38.56M distinct states, 781 s, pass, Strict medium config: 681,092 distinct states, pass, Evidence plan (sign-off, interviews, TLA+, prototype, walkthrough, write) (+6 more)

### Community 36 - "Audit-API Service"
Cohesion: 0.14
Nodes (6): health(), Settings, Config, health(), Settings, Config

### Community 37 - "Promotion Authority ADRs"
Cohesion: 0.22
Nodes (13): ADR-0001 Single Incident Writer, ADR-0004 Promotion Authority Model, Durable command_epoch (implemented), Core-signed promotion token (unimplemented), Flow 6 Failure / Recovery (manual fenced promotion), Command lease (90 s), Succession policy S1 (promotion via core with lease), Command Failover Runbook (+5 more)

### Community 38 - "Audit-API Models"
Cohesion: 0.15
Nodes (3): AuditEvent, get_events(), post_events()

### Community 39 - "Outbox Push Flow"
Cohesion: 0.24
Nodes (5): fetch_unforwarded(), mark_forwarded(), _push_once(), run(), _set_known_epoch()

### Community 40 - "Community 40"
Cohesion: 0.19
Nodes (13): event_seq monotonic sequence, Responder durable outbox (outbox.device_outbox), Single writer per incident (command vehicle), UNIQUE(incident_id,event_seq) DB constraint, Single design rule (core master data, command live state), Captured or buggy command edge risk (no Byzantine tolerance), Threat model and residual risks, Prototype rule (core master data, command journal, responder outbox) (+5 more)

### Community 41 - "Community 41"
Cohesion: 0.17
Nodes (13): ADR-0003 PMTiles over MBTiles, MBTiles (rejected alternative), PMTiles offline package format, ADR-0006 Evaluation Data Source, Measured JSONL as single source of truth, ADR Template, Rajant Mesh Commissioning, BC|Commander mesh profile (+5 more)

### Community 43 - "Community 43"
Cohesion: 0.32
Nodes (10): first_summary(), fmt_ms(), load_command_partition_summary(), load_jsonl(), load_records(), main(), percentile(), write_crdt_table() (+2 more)

### Community 44 - "Community 44"
Cohesion: 0.26
Nodes (7): load(), main(), load_cached(), _median(), provenance(), spot_checks(), median()

### Community 45 - "Community 45"
Cohesion: 0.21
Nodes (12): What the testbed says about the paper (FINDINGS), F10: choosing T depends on real outage-length distribution, F4: core-renewed lease costs most in P-B, F5: S1 and S2 same unless operator faster than L, F8: document failure cases partly wrong (one-way links, handover in P-C), Finality and device-local enforcement as the non-trivial results, Limits of testbed results (parameters, oracle, in-order gossip), Questions for the rescue service (+4 more)

### Community 46 - "Community 46"
Cohesion: 0.26
Nodes (3): bootstrap_journal_prefix(), _insert_page(), _parse_ts()

### Community 47 - "Community 47"
Cohesion: 0.23
Nodes (3): AppDatabase, IncidentDao, SiteDao

### Community 48 - "Community 48"
Cohesion: 0.18
Nodes (12): build, depends_on, environment, CORE_AUDIT_URL, DATABASE_URL, depends_on, environment, image (+4 more)

### Community 50 - "Community 50"
Cohesion: 0.20
Nodes (4): health(), lifespan(), Settings, Config

### Community 52 - "Community 52"
Cohesion: 0.22
Nodes (11): ADR-0005 Revocation Under Partition, CRL_STALE audit warning, Fail-safe-after-grace CRL model, Field Tablet tier, Security Model, Audit trail, Mutual authentication (mTLS, WireGuard), Flow 1 Core to Vehicle Baseline (not implemented) (+3 more)

### Community 53 - "Community 53"
Cohesion: 0.27
Nodes (11): Architecture Overview, Evidence boundary (Docker emulation only), Prototype Guide, CRDT-LWW baseline, Single-host Docker Compose emulation, Hypothesis Python mirror, What the prototype does not do, Raft leader-isolation baseline (+3 more)

### Community 54 - "Community 54"
Cohesion: 0.31
Nodes (8): verify_contiguous_prefix(), test_empty_journal_is_a_valid_empty_prefix(), test_full_contiguous_prefix_accepted(), test_gap_in_sequence_rejected(), test_prefix_not_starting_at_one_rejected(), test_row_count_without_bounds_rejected(), test_single_event_prefix_accepted(), test_zero_count_with_bounds_rejected()

### Community 55 - "Community 55"
Cohesion: 0.22
Nodes (4): health(), lifespan(), Settings, Config

### Community 56 - "Community 56"
Cohesion: 0.20
Nodes (10): aliases, external, name, default, sync-api, build, depends_on, networks (+2 more)

### Community 58 - "Community 58"
Cohesion: 0.20
Nodes (10): COMMAND_PEER_URL, CORE_BASE_URL, LEASE_WINDOW_S, NODE_ID, syncd, build, cap_add, depends_on (+2 more)

### Community 59 - "Community 59"
Cohesion: 0.22
Nodes (10): EpochAuthorityCoupling invariant, NoForkedJournal invariant, SingleAuthority invariant, Weak promotion (no fence epoch, no revocation), Weak configs violate invariants in 3 to 5 state traces, Weak-promotion counterexamples, EpochAuthorityCoupling counterexample trace (3 states), NoForkedJournal counterexample trace (5 states, two commits at seq 1) (+2 more)

### Community 60 - "Community 60"
Cohesion: 0.27
Nodes (10): Anchor policy proposal: S3 with acceptance, S4 acked with ratification, L2: settlement never revokes a confirmed verdict, Supervisor decisions 1-6 (anchor policy, presence, effect, settlement, precedence, WONS relation), F2: settlement safe but not live; closing rule, F3: takeover takes effect on acceptance, F7: whose silence; connected but unfit commander defeats S4, effect=acceptance option: appointments take effect on acceptance, MODEL CHOICEs left open by the model document (+2 more)

### Community 63 - "Community 63"
Cohesion: 0.22
Nodes (9): environment, DATABASE_URL, PACKAGES_DIR, depends_on, environment, image, ports, martin (+1 more)

### Community 64 - "Community 64"
Cohesion: 0.22
Nodes (9): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, environment, image, networks, ports, volumes (+1 more)

### Community 69 - "Community 69"
Cohesion: 0.22
Nodes (9): EDGE_ROLE, FILES_DIR, build, depends_on, environment, networks, ports, volumes (+1 more)

### Community 70 - "Community 70"
Cohesion: 0.25
Nodes (3): BootstrapResponse, FieldEdit, post_event()

### Community 71 - "Community 71"
Cohesion: 0.22
Nodes (8): become, msg, hosts, name, roles, tasks, debug, name

### Community 72 - "Community 72"
Cohesion: 0.22
Nodes (8): become, msg, hosts, name, roles, tasks, debug, name

### Community 73 - "Community 73"
Cohesion: 0.47
Nodes (8): container_ip(), emit(), run_cmd(), run_mesh(), run_wan(), inject-partition.sh script, wan_apply(), wan_clear()

### Community 76 - "Community 76"
Cohesion: 0.25
Nodes (8): POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER, environment, image, networks, volumes, postgres

### Community 79 - "Community 79"
Cohesion: 0.29
Nodes (3): get_kv(), get_pool(), set_kv()

### Community 81 - "Community 81"
Cohesion: 0.36
Nodes (4): fmt_ms(), load_jsonl(), main(), percentile()

### Community 82 - "Community 82"
Cohesion: 0.29
Nodes (8): C2: succession policies S0-S5 with measured costs, aas_testbed discrete-event simulator, Decision statuses: authoritative, provisional, residual, in doubt, Partition cases none, P-A, P-B, P-C, Succession policies S0, S1, S2, S3, S3L, S4, S5, Truth oracle and misclassified verdicts, Clock error and in-doubt status experiment, Cost map: policy by partition case

### Community 83 - "Community 83"
Cohesion: 0.29
Nodes (7): LM_API_KEY, SMHI_API_KEY, TRV_API_KEY, build, depends_on, environment, feed-importer

### Community 84 - "Community 84"
Cohesion: 0.38
Nodes (7): ADR-0002 No VLANs Across Mesh, Rajant mesh is transit-only (L3, no stretched VLANs), Network Topology, IP address plan (core, WireGuard 10.252, mesh 10.253), RUTX50 firewall matrix, Per-vehicle five-VLAN template, WireGuard encrypted overlay

### Community 85 - "Community 85"
Cohesion: 0.29
Nodes (6): networks, version, volumes, edge-cache-data, edge-files-data, edge-postgres-data

### Community 86 - "Community 86"
Cohesion: 0.43
Nodes (7): Figures README, AAS paper TCPS manuscript README, WONS conference draft (commit d1b1eca), Steering the paper toward ACM TCPS, C1: separate person's authority from device enforcement, C3: reconnection semantics and settlement, TCPS manuscript: Command Succession under Intermittent Connectivity

### Community 87 - "Community 87"
Cohesion: 0.29
Nodes (6): args, id, repos, hooks, repo, rev

### Community 88 - "Community 88"
Cohesion: 0.33
Nodes (5): networks, version, volumes, packages-data, postgres-data

### Community 89 - "Community 89"
Cohesion: 0.33
Nodes (6): GEOSERVER_ADMIN_PASSWORD, GEOSERVER_ADMIN_USER, environment, image, ports, geoserver

### Community 90 - "Community 90"
Cohesion: 0.33
Nodes (6): PUBLISH_DIR, build, depends_on, environment, volumes, publisher

### Community 91 - "Community 91"
Cohesion: 0.33
Nodes (3): health(), Settings, Config

### Community 92 - "Community 92"
Cohesion: 0.40
Nodes (6): Sync Protocol, Flow 2 Dispatch / Incident Bootstrap, Flow 3 Tablet to Nearest Vehicle, Flow 4 Responder to Command, Flow 5 Command to Core, Incident Bootstrap Runbook

### Community 93 - "Community 93"
Cohesion: 0.33
Nodes (3): health(), Settings, Config

### Community 95 - "Community 95"
Cohesion: 0.33
Nodes (3): health(), Settings, Config

### Community 97 - "Community 97"
Cohesion: 0.33
Nodes (5): Hypothesis property tests README, Hypothesis property tests mirroring TLA+ spec, protocol_simulator.py in-process layer, Real Docker-stack tests (opt-in), AAS succession testbed README

### Community 98 - "Community 98"
Cohesion: 0.33
Nodes (6): Building the manuscript, Testbed macro and table generation via aas_testbed latex, Testbed numbers in the paper (TESTBED_TRACE), LaTeX macros tb* mapped to CSV, filter, statistic, Search result: 0 revoked verdicts over 2,200 incidents, Randomized search over 2,200 incidents: invariants hold

### Community 99 - "Community 99"
Cohesion: 0.53
Nodes (4): cdf_pairs(), load_attempts(), main(), percentile()

### Community 100 - "Community 100"
Cohesion: 0.33
Nodes (4): fleetStyles, SYNC_BADGE, TABLETS, VEHICLES

### Community 101 - "Community 101"
Cohesion: 0.40
Nodes (5): depends_on, image, ports, volumes, nginx

### Community 105 - "Community 105"
Cohesion: 0.50
Nodes (5): Regional Core tier, Three tiers: Core, Vehicle Edge, Field Tablet, Vehicle Edge tier, Core Setup Runbook, cop-core-a / cop-core-b HA pair

### Community 107 - "Community 107"
Cohesion: 0.40
Nodes (5): aliases, external, name, default, networks

### Community 108 - "Community 108"
Cohesion: 0.40
Nodes (5): CACHE_DIR, build, environment, volumes, package-cache

### Community 109 - "Community 109"
Cohesion: 0.40
Nodes (5): depends_on, image, ports, volumes, nginx

### Community 113 - "Community 113"
Cohesion: 0.40
Nodes (4): become, hosts, name, roles

### Community 114 - "Community 114"
Cohesion: 0.40
Nodes (3): EDITS, outboxStyles, OutboxView()

### Community 115 - "Community 115"
Cohesion: 0.40
Nodes (3): ATTACHMENTS, HAZARDS, sitePlanStyles

### Community 116 - "Community 116"
Cohesion: 0.40
Nodes (3): ROLE_STYLES, SYNC_STYLES, topBarStyles

### Community 118 - "Community 118"
Cohesion: 0.50
Nodes (4): build, depends_on, services, audit-api

### Community 120 - "Community 120"
Cohesion: 0.50
Nodes (4): core WireGuard overlay templates, edge nftables firewall, edge WireGuard client templates, RUTX50 router templates

### Community 121 - "Community 121"
Cohesion: 0.50
Nodes (3): ansible_python_interpreter, ntp_servers, timezone

### Community 122 - "Community 122"
Cohesion: 0.50
Nodes (4): Netem schedule figure: unforwarded outbox events across Clear/Stressed/Degraded/Isolated phases, Outbox backlog grows to peak 13 during isolation then drains when link restored, Outbox sequence diagram: tablet POST, device outbox, syncd.push, command accept, incident journal, Local ACK is not command ACK; failure before command ACK leaves outbox row retryable

### Community 123 - "Community 123"
Cohesion: 0.50
Nodes (4): Promotion cost figure: CDF of per-attempt protocol latency across promotion phases, Stale-epoch rejections are fastest (cheap); pre/post-transition commits median 5.0 ms, p95 10.8 ms, Promotion fencing flowchart: strict (fenced, epoch e+1) vs weak promotion (forked journal), Strict promotion preserves SingleAuthority and NoForkedJournal; weak promotion is unsafe

### Community 124 - "Community 124"
Cohesion: 0.50
Nodes (4): Journal sequencing diagram: command edge accepts once and assigns event_seq; duplicates map to existing entry, Idempotent accept via client_event_id; consumers replay in event_seq order, state rebuildable, Sequencing boundary diagram: state classes through M1 gate to contract/consequence, M2-M4 mechanisms, Linearization boundary: only command decisions are serialized into single journal; views and field reports cannot fork authority

### Community 125 - "Community 125"
Cohesion: 0.67
Nodes (4): L1: acknowledged timeout keeps one acceptor when T-T' > eps, F1: S4 fails on multi-hop relay; acknowledged T' fixes it, acked option: lease/T' from last acknowledged heartbeat, S4 margin T-T' sweep

### Community 126 - "Community 126"
Cohesion: 0.83
Nodes (3): apply_in_container(), apply_via_url(), run-migrations.sh script

### Community 133 - "Community 133"
Cohesion: 0.67
Nodes (3): Recovery figure: recovery time after WAN partition of 1 s, 10 s, 60 s, Recovery time stays around or under ~1 s regardless of partition duration, Partition timeline diagram: command-core WAN partition; journal stays local, forwarding resumes after core ACK

### Community 134 - "Community 134"
Cohesion: 0.67
Nodes (3): Operational setting illustration: command, regional core over WAN, responders, isolated leaf, degraded mesh in wildfire, Tiered topology diagram: regional core, command edge, responder edge, tablet leaves, mesh transit, Topology scope diagram: target deployment tiers mapped to emulation services (stub, ops-api, accept, journal, sync-api)

## Knowledge Gaps
- **85 isolated node(s):** `github.com/adityasissodiya/rescue-ois/baseline-raft`, `crdt-lww-baseline`, `audit-api`, `feed-importer`, `publisher` (+80 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 721 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **95 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Prototype Guide` connect `Community 53` to `Edge Audit Forwarder`, `Promotion Authority ADRs`, `Fleet Scaling Eval`, `Community 40`, `Community 41`, `Netem Schedule Eval`, `Fenced Promotion Eval`?**
  _High betweenness centrality (0.042) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `Sim` (e.g. with `acts_table()` and `decision_table()`) actually correct?**
  _`Sim` has 8 INFERRED edges - model-reasoned connections that need verification._
- **What connects `github.com/adityasissodiya/rescue-ois/baseline-raft`, `crdt-lww-baseline`, `audit-api` to the rest of the system?**
  _85 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `CRDT Baseline Eval` be split into smaller, more focused modules?**
  _Cohesion score 0.07625707625707626 - nodes in this community are weakly interconnected._
- **Why does `Docs Index` connect `Community 41` to `Promotion Authority ADRs`, `Community 40`, `Community 105`, `Community 84`, `Community 53`, `Community 52`, `Community 92`?**
  _High betweenness centrality (0.025) - this node is a cross-community bridge._
- **Should `Edge Audit Forwarder` be split into smaller, more focused modules?**
  _Cohesion score 0.07539682539682539 - nodes in this community are weakly interconnected._
- **Why does `JournalHandoffState` connect `Journal Handoff Checks` to `Protocol Simulator Tests`, `Community 42`?**
  _High betweenness centrality (0.016) - this node is a cross-community bridge._