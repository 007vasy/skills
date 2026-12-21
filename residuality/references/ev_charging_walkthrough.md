# EV charging — full worked walkthrough

This is the canonical worked example. It mirrors the EV charging case study from Barry O'Reilly's GOTO Copenhagen 2025 talk (the EV section starts ~29:06 and contagion ~38:39). Use this file as:

1. A learning artefact when first onboarding to the skill.
2. A **gold reference**: when the deterministic scripts run against `tests/fixtures/ev_charging.json`, the residues, uncovered stressors, hotspots, and diagnostics below must match.

## Project context

A pan-European EV charging network operator. Owns physical charge points at supermarkets, petrol stations, motorway service areas. Drivers approach a charger, identify themselves, unlock the cable, charge, get billed, leave.

## Naive architecture

**Summary.** The driver opens our app, scans the QR sticker on the charger, the app authenticates with our cloud, the cloud confirms identity to the charger, the charger unlocks, the cable is plugged in, billing meters per-kWh, charging stops on user request or cable unplug, payment posts to the user's saved card.

**Components**
| id | name | kind | tech assumption (only if confirmed) |
|---|---|---|---|
| C01 | Driver | human | — |
| C02 | EV vehicle | device | — |
| C03 | Mobile app (iOS/Android) | client | — |
| C04 | QR sticker on charger | edge | physical, weather-exposed |
| C05 | Charger device | device | firmware over cellular |
| C06 | Charger Service (cloud) | service | — |
| C07 | Identity Service (cloud) | service | — |
| C08 | Billing Service (cloud) | service | per-kWh metering |
| C09 | Sessions DB | datastore | Postgres |
| C10 | Payment Processor | external | third-party |
| C11 | Cellular network at site | external | — |

**Edges**
- C01 →(human)→ C03 (uses app)
- C03 →(sync)→ C07 (authenticate)
- C03 →(sync)→ C06 (request unlock with QR-derived charger id)
- C06 →(sync via C11)→ C05 (unlock command)
- C05 →(device)→ C02 (cable engages)
- C05 →(async via C11)→ C06 (charging telemetry, kWh ticks)
- C06 →(data)→ C09 (session writes)
- C08 →(sync)→ C10 (charge card)

**Business context.** Win the moment the driver pulls in. Time-to-unlock is the metric drivers care about. Drivers will defect to a competitor 200m away if our charger doesn't unlock within ~2 minutes.

**Assumptions (the naive arch quietly relies on these)**
- Driver has a smartphone with our app installed.
- Cellular coverage at every site, both for app and for charger telemetry.
- The QR sticker is intact and scannable.
- The payment processor is up.
- No regulator changes the billing dimension.
- Our cloud is reachable from the charger.
- The cable physically engages and disengages on command.

## `user_stack_facts[]`

```
- Postgres 14
- Kotlin services on JVM, Spring Boot
- AWS eu-west-1, eu-central-1
- Stripe for card processing
- MQTT over TLS for charger telemetry
- iOS + Android clients in Kotlin/Swift native
- We do NOT have a message broker today
- We do NOT have multi-region active-active
```

## Stressors (32, all 9 categories met)

(IDs assigned in generation order; categories shown.)

| id | category | name (short) | novelty | one-liner |
|---|---|---|---:|---|
| S01 | tech | Cloud region outage during commuter peak | 2 | Region we run in goes down at 18:00; chargers can't get unlock commands; queues form; drivers leave |
| S02 | environmental | QR sticker peels off after 9 months in rain | 4 | Driver can't initiate session; abandons; loss of revenue + reputation |
| S03 | environmental | Vandalism — meat shoved into charge port | 5 | Charger thinks cable is engaged, won't release, blocked from service for hours |
| S04 | regulatory | Regulator mandates per-minute billing as anti-loitering measure | 4 | Our entire billing stack is per-kWh; switch must happen in 90 days |
| S05 | adversarial | Driver tampers with cellular antenna to get free charge | 5 | Charger loses telemetry mid-session; we can't bill; loss + investigation |
| S06 | supply-chain | Stripe outage 90 minutes during Friday evening peak | 3 | We can't authorise cards; drivers stranded |
| S07 | tech | Cellular outage at a single site | 2 | Charger isolated; can't unlock new sessions; in-progress sessions lose telemetry |
| S08 | human | Driver has a feature phone (no app) | 3 | Cannot authenticate; can't charge; loss + reputation in older demographic |
| S09 | tech | Charger firmware bricks after a bad OTA update | 4 | Single charger out of service; rollout halted; investigation overhead |
| S10 | human | New regulator-mandated tariff requires support team to handle disputes | 3 | Support volume 5×; chargebacks |
| S11 | adversarial | Credential stuffing campaign matches 0.3% of accounts | 3 | Free charges via compromised accounts; reputational damage |
| S12 | scale | Holiday weekend, 4× normal session count | 2 | Queues form; some chargers throttle; long-tail latency on unlock |
| S13 | adversarial | Coordinated booking-bot attack reserves chargers without using them | 4 | Real drivers can't use chargers; revenue collapse on key sites |
| S14 | regulatory | GDPR data-subject deletion request mid-charging-session | 4 | Data we need to bill is being legally erased; how do we close out the session? |
| S15 | environmental | Lightning strike on cellular tower at remote site | 3 | All chargers at site offline; isolated for hours |
| S16 | environmental | -30°C in Norway: lithium battery refuses charge | 4 | Charger reports session failed though OK; driver charged for nothing |
| S17 | tech | Database deadlock under burst write from telemetry | 3 | Sessions can't close; bills can't post; user surface stale |
| S18 | scale | One large fleet customer = 60% of all sessions, asks for SLA | 3 | One tenant noisy; risk to all others |
| S19 | adversarial | ICE driver parks in EV charging bay | 4 | Charger physically blocked; we have no signal of this; revenue loss |
| S20 | market | Competitor drops to half price overnight at our top sites | 3 | Sessions migrate; we need a response |
| S21 | supply-chain | Charger hardware vendor goes bankrupt | 4 | No more spare parts; firmware support frozen |
| S22 | time | DST transition produces ambiguous session timestamps | 4 | Two sessions appear to overlap; billing dispute |
| S23 | tech | Stripe webhook retries flood our endpoint after a brief outage | 3 | Duplicate charge posts; we double-charge users |
| S24 | scale | Long-tail driver: charges once a year, payment method expired | 2 | Session starts then fails to bill; no reconciliation |
| S25 | human | On-call engineer accidentally deploys staging certs to prod | 3 | Charger TLS handshake fails fleetwide |
| S26 | regulatory | New national requirement to publish real-time charger availability via standard API | 3 | We don't have an availability API; mandate comes with deadline |
| S27 | adversarial | Driver disputes charge claiming "wasn't me, app was hacked" | 3 | We can't prove session attribution; refund forced; no investigation trail |
| S28 | scale | Search for available chargers on the app blows DB query budget at scale | 3 | App degrades; users can't find chargers nearby |
| S29 | time | Card auto-renewal across millions of users hits same Tuesday morning | 3 | Stripe API rate-limits; sessions can't authorise |
| S30 | supply-chain | Mobile OS update breaks our QR scanner library overnight | 3 | App can't scan; users can't initiate sessions |
| S31 | environmental | Snow covers the screen and QR | 4 | Driver can't see anything; can't initiate; abandons |
| S32 | human | Driver is visually impaired; QR-scan UX impossible | 4 | Cannot use product; ADA / accessibility risk |

Diversity diagnostics: regulatory 3, market 1, tech 5, human 4, adversarial 5, environmental 5, supply-chain 3, scale 4, time 2. **All category floors met.** Novelty-5 labels: S03, S05. Average self-assigned novelty ≈ 3.3. The checker reports the novelty-5 count as a descriptive note, not a pass/fail certificate.

## Train / hold-out split

Hold-out stressors (withheld from residue derivation; scored after the stack is frozen):

`S10, S16, S17, S20, S21, S24, S28`

Train stressors: every other id in the fixture. The gold fixture records this split in `stressor_split`.

## Per-stressor attractors and residues (representative subset)

(Showing representative train-set pairs. Hold-out stressors are not given residues in this gold fixture.)

| stressor | attractor (1 line) | residue (id, name) | source pattern |
|---|---|---|---|
| S01 cloud outage | drivers stranded; defection to competitor | R01 Local autonomy: charger holds last-known auth + per-charger budget for N hours | `local_autonomy` |
| S02 QR peeled | driver can't initiate; abandons | R02 Camera + ALPR fallback identity: secondary identity channel | (EV-specific) |
| S03 meat in port | port locked indefinitely | R03 Unlock redundancy: secondary release path with attendant override + audit | (EV-specific) |
| S04 per-minute billing mandated | full re-architecture pressure | R04 Dual-dimension session log + parameterised billing | (EV-specific) |
| S05 cellular tampering | mid-session telemetry lost; can't bill | R05 Session observability with periodic signed receipts; flag gaps | (EV-specific) |
| S06 Stripe down | cannot authorise; drivers stranded | R06 Outbox + async reconciliation: charge intent stored, settled when Stripe returns | `outbox_with_async_reconciliation` |
| S07 cell outage at site | charger isolated | (covered by R01) | `local_autonomy` |
| S09 firmware brick | single charger dead | R07 Progressive rollout: deploy firmware to 1% → 10% → 100% with auto-abort | `progressive_rollout` |
| S11 credential stuffing | free charges; reputation hit | R08 Per-tenant quota + adversarial signal feed; throttle on anomalies | `per_tenant_quota` |
| S12 holiday peak | unlock queue grows; tail latency blows SLO | R09 Backpressure on unlock requests; surface "wait 30s" UX | `backpressure` |
| S13 booking bots | real drivers locked out | R10 Idempotent reservations with abuse signals; cancel after no-show | `idempotent_replay` (with signal layer) |
| S14 GDPR mid-session | data being erased while we still need it | R11 Session events sealed at start; deletion deferred to post-settlement window | `event_sourcing_audit_trail` |
| S19 ICE blocking | bay unavailable; we don't know | R12 Camera-based occupancy sensing → expose via availability API | (EV-specific) |
| S22 DST | ambiguous timestamps | (covered by R05) | — |
| S23 webhook flood | duplicate charges | R14 Idempotent Stripe receipt processing keyed on event id | `idempotent_replay` |
| S26 availability API mandate | regulatory deadline | R15 Public read-API derived from internal session/availability state | (novel — no library pattern) |
| S27 dispute | no proof | (covered by R05 + R11 + R13) | — |
| S29 card-renewal Tuesday | rate-limited; sessions fail | (covered by R06 + R09) | — |

## Residue stack (after dedupe)

The train stressors collapse to 14 deduped residues:

1. R01 — Local autonomy (covers S01, S07, S15)
2. R02 — Camera/ALPR fallback identity (covers S02, S08, S30, S31, S32)
3. R03 — Unlock redundancy (covers S03)
4. R04 — Per-minute billing path (covers S04)
5. R05 — Charge-session observability (covers S05, S22, S27)
6. R06 — Outbox + async reconciliation (covers S06, S23, S29)
7. R07 — Progressive rollout (covers S09, S25)
8. R08 — Per-tenant quota + adversarial signals (covers S11, S13, S18)
9. R09 — Backpressure (covers S12, S29)
10. R10 — Reservation abuse handling (covers S13)
11. R11 — Audit-log immutability + event sourcing (covers S14, S27)
12. R12 — Camera occupancy sensing (covers S19)
13. R14 — Idempotent webhook processing (covers S23)
14. R15 — Public availability API (covers S26)

Residue load (from the fixture, after dedupe):
- R02 ALPR fallback: 5 stressors
- R01, R05, R06, R08: 3 stressors each

Uncovered stressors (coverage 0): S10, S16, S17, S20, S21, S24, S28. These are also the hold-out set. The frozen stack covers 0/7 hold-out stressors.

## Contagion (script output on the gold fixture)

The fixture ships with empty `couplings[]`, so coupling comes from the shared-stressor heuristic only.

**Narrative:**
- **Most-loaded residue:** R02 (ALPR fallback) addresses 5 stressors.
- **Most brittle coupling:** R06 (outbox) → R09 (backpressure); both touch S29.
- **Uncovered stressors:** 7 (S10, S16, S17, S20, S21, S24, S28).

**Hotspots** (top quartile by each residue's own load × brittleness): R06, R05, R08.

**Brittleness rank (top 5):**
1. R06 (load=3, top coupling → R09)
2. R05 (load=3, top coupling → R11)
3. R08 (load=3, top coupling → R10)
4. R09 (load=2, top coupling → R06)
5. R11 (load=2, top coupling → R05)

S29 is covered by 2 residues (R06 and R09). Other covered stressors are covered by 1. Coverage is an unclamped residue count.

## Graph and coverage diagnostics

- **N** = 11 components
- **K** = 1.455 (average undirected degree of the 8 naive edges)
- Uncovered count = 7
- Hold-out coverage = 0/7
- Max residue load = 5
- No regime label

These numbers describe the snapshot. They are not a certificate.

## What this gold reference is for

`tests/test_ev_charging_e2e.py` runs dedupe → contagion → diagnostics → render on `tests/fixtures/ev_charging.json` and expects:

- All 9 stressor categories met.
- ALPR fallback, per-minute billing, local autonomy, charge-session observability, unlock redundancy, async-reconciliation outbox **all** appear in the residue stack.
- Uncovered / hold-out stressors: S10, S16, S17, S20, S21, S24, S28.
- Hotspots: R06, R05, R08.
- N=11, K=1.455.
- The report lists uncovered stressors and does not emit a regime verdict.

If a script run misses any of these, investigate before declaring success.
