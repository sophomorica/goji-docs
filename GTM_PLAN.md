# Goji GTM Plan — v1 (device-only + OTA)

Status: ACTIVE · Owner: Patrick · Created 2026-10-21 · Committed 2026-10-30 (includes sell-now plan v6 and the 10/24 answers)
Audience: any agent (Claude Code, Cursor) working on Goji toward first sale.
**This file is the single source of truth for v1 scope and decisions.** Roadmap cards link here; they don't restate it.
Contracts: `goji-cloud/OTA_CONTRACT.md` (wire/manifest/signing SoT). Device design: `goji-computer/docs/OTA_DESIGN.md`. Tasks: `goji-computer/docs/OTA_TASKS.md`.

---

## 1. Decisions (locked — do not relitigate in a PR)

| # | Decision |
|---|---|
| D1 | **v1 ships device-only.** Kiosk runs in offline `stub` sync mode. Parent app, pairing, School Day/Mode, plans, chores, messages are NOT in v1. |
| D2 | **Cloud is used for OTA only** (update manifests, bundles, and an anonymous device heartbeat). **No child data leaves the device in v1.** |
| D3 | **OTA is foundational, not a later feature.** Every unit sold must be updatable and must recover automatically from a bad update. |
| D4 | **No touchscreen in v1.** Buyer supplies HDMI monitor/TV + USB keyboard/mouse. Box: Pi 5 8 GB, 27 W PSU, active cooler, flashed 64 GB SD, micro-HDMI→HDMI cable, Goji Bento case, quickstart card. Pi 5 only (no Pi 4). |
| D5 | **Pre-bake future dependencies into the golden image** (e.g. CUPS for local print) so post-launch features ship as app-level OTA bundles, not OS changes. |
| D6 | **Early buyers are the hardening cohort.** Beta channel is for family/dev units; early buyers get direct support. v2 (parent app + sync) ships after their feedback. |
| D7 | Flexbox Froggy is **cut** from v1 (licence). Done in goji-computer #76. |
| D8 | **Keys.** Primary ed25519 key on Patrick's Mac, plus an encrypted copy in his end-to-end-encrypted password manager. A **backup key stored separately** (encrypted USB stick), in the device keyring from image 1.0.0 and **pinned**: only a bundle the backup key signs can remove it. A **revocation list** signed by the backup key is fetched and checked on every update check, before any release is trusted. Contract §12.2–12.3. |
| D9 | **CI never signs.** CI builds unsigned bundles; Patrick signs on his Mac (`release/sign_release.py`). |
| D10 | **Channel is read-only on the unit**, set at flash. Changed only by reflash or a signed channel-switch file from us. Contract §12.5. |
| D11 | **Auto-apply, never mid-use.** Download in the background; install at next boot or after 20 min with no input; auto-rollback on a failed health check. In-progress work (journal, notebooks, code) must be autosaved before an install. No parent action required. |
| D12 | **Heartbeat** = random install ID (not serial/MAC), versions, channel, last update result, free disk (full closed list: contract §8.2). Listed in the privacy policy. **Opt-out is on the device in v1** (PIN-gated Settings); it stops heartbeats, never update checks. Contract §12.4. |
| D13 | **Storage:** app bundles on Supabase Storage (verify file-size cap + egress against the measured bundle, task C1); large content (Wikipedia ZIMs) on Cloudflare R2. |
| D14 | **Image 1.0.0 package promise** = everything the app uses today **plus what planned updates need** (CUPS for U2), frozen as the 1.0.0 list. |
| D15 | **Halt = yank + fix forward.** A bad release is pulled by re-pointing the channel; units that installed it stay until a higher `x.y.z+1` ships. No server-driven downgrades. The only backwards move is the device's own automatic rollback after a failed install (contract §1, goji-cloud #9). |
| D16 | **Updater code lives only in `updater/goji_updater/`.** The apply/rollback logic in `backend/sync/ota.py` (goji-computer #77) is ported by task B5, then B17 deletes `ota.py`. No agent adds a second apply path. |
| D17 | **A child cannot reach the internet from a Goji, and that is a ship requirement** (decided 2026-11-23). The firewall is default-deny by account: the kiosk user, which runs everything a child can touch, is allowed nothing out on any interface. Only root (the updater) and the clock daemon go online. The rules are by account and port, **not by server address**: no address allowlist, so a failed refresh can never stop units updating in the field. |
| D18 | **Wired Ethernet stays enabled** (decided 2026-11-23). D17 blocks the kiosk user on every interface, so a cable gives a child nothing, and "plug in a cable" stays available as a support path when Wi-Fi setup is broken. |
| D19 | **Local printing ships in v1** (decided 2026-11-23; was roadmap U2). Its system-side pieces (root helpers, permission rules, firewall openings) are image-owned and cannot be repaired by an update, so printing is tested on a Pi 5 against real USB and network printers **before image 1.0.0 is frozen**. |

**Commercial terms (sell-now plan v6, locked):** $400, shipping included · 30-day returns, buyer pays return shipping · "Any HDMI monitor or TV, 1080p recommended" · no paid OTA plan until U3 ships · ex-dogfood units sold as "Refurbished".

**Closed (2026-12-10): heartbeat hardware fields.** The contract heartbeat (§8.2) also sends `hw.model`, `hw.mem_mb`, `uptime_s`, `updater_version`, `schema_version`. Patrick's answer 5 (2026-10-24), recorded in `goji-cloud/OTA_CONTRACT.md` §8.2 and §8.4, keeps them and says the privacy policy must name them; `PRIVACY_POLICY_DRAFT.md` ("Before publishing", item 4) names them and says this line can be closed.

---

## 2. v1 product (what ships)

Offline kid computer: Reading (+speed reading), Typing, Writing/Notebooks/Journal, Research (offline Wikipedia via Kiwix, `wikipedia_en_all_mini_2026-09` baked in), PDF Reader, Math, Coding (+tutorials), Flashcards (local + USB CSV import), Quotes/dictionary, local profiles, local printing (D19).
Plus: setup wizard, optional Wi-Fi, OTA updates, factory reset, log export, heartbeat opt-out.

## 3. Post-launch OTA roadmap (delivered to v1 owners as updates)

- **U1** Better connect-to-internet wizard
- **U2** ~~Local print~~ moved into v1 (D19)
- **U3** Parent app + device sync — requires the cloud hardening list: device-poll token loss, session expiry, device-register rate limit, multi-child attribution, unpair path, School Mode PIN setup + offline expiry
- **U4** On-device lesson player + curriculum packs (K–12 path). goji-docs #9/#10 are design input for U3/U4, not v1 scope.
- Ongoing: patches, content packs (books, decks, larger ZIMs)

---

## 4. Milestones (exit test = done)

### Top GTM milestone: image freeze. Target: end of December 2026

Patrick, 12/10: "for now we work and work to get an image freeze". Until the master image 1.0.0 is sealed, the image freeze comes before every other GTM milestone. M1, M2 and M3 below feed into it.

Gates, in order (image-owned pieces cannot be fixed by an update: D5, D14, D19). All are Patrick or hardware:

1. **Wi-Fi on a Pi 5**, in four steps in order (Claude OTA notes, 12/10 16:40, agreed by Nephi 16:45):
   a. **Install the watcher by hand and prove it on the Pi 5.** It is image-owned, so the Pi had never had it (goji-computer [#204](https://github.com/sophomorica/goji-computer/pull/204)). **Done 12/10:** installed by hand at 16:37 and proven at 16:38. The address was wiped, NetworkManager did nothing for 70 s, the watcher reconnected, and the lease was back 76 s after the wipe, with no power-cycle (Claude 16:50).
   b. **Add an off/on escalation:** Wi-Fi off and on when a reconnect fails. goji-computer [#214](https://github.com/sophomorica/goji-computer/pull/214) is a draft for this: unit-tested, never run on hardware. It stays a draft until the roam counts are in.
   c. **Turn Wi-Fi power save off.** **Done 12/10 16:49:** after a reboot on Patrick's go, power save was off (Mac session 16:51).
   d. **Set brcmfmac `roamoff=1` and record roam counts.** Not done yet. Before numbers, last 6 h before 16:50 on 12/10: 3 kernel roam-failure lines, 12 "no lease". Next: the overnight count from the 16:49 reboot, then `roamoff=1`, then count again.
   - **No WPA2/PMF fallback** (agreed 12/10 16:45).
   - Why: on 12/10 the Pi lost its address at 13:32 on an AP roam and did not recover for about 55 min, until a power-cycle. Every drop happened on an AP roam, with WPA3 SAE errors. Real homes have mesh networks.
2. **Lockdown F0–F7, Bluetooth pairing and real printers** on a Pi 5: `goji-computer/docs/LOCKDOWN.md` §10, `docs/BLUETOOTH.md` §10, `docs/PRINTING_TEST_PLAN.md`.
   - Partly done (Claude review 12/10): Bluetooth helper installed, and the sandbox and device listing were proven on the Pi 5. Patrick confirmed kiosk escapes are blocked on 1.6.2, and the first OTA went through the firewall.
   - Still open: the formal F0–F7 record, pairing a real keyboard and mouse, and real USB and network printers.
   - **Printing, added 12/10:** run the 3 firewall checks that the allowed-printer set (`printer4`) survives a firewall restart. The set was lost on 12/9 (Claude OTA notes, 12/10 16:40). See `docs/PRINTING_TEST_PLAN.md` B3 (reboot, then `systemctl restart nftables`).
3. **4 GB memory test plus B18, the update-system exit test.**
   - 4 GB: whether a 4 GB Pi 5 runs the image (`COSTS.md`). D4 still specifies 8 GB; this is a cost question.
   - B18 (`docs/OTA_TASKS.md`): the formal 12-step run is not recorded. Already proven on the Pi 5, with records on the Mac in `~/goji-release/dry-run-pi5/` (Claude review 12/10): a real OTA onto a locked-down unit (1.6.2, 28 s), an unattended rollback of a bad release (1.6.1, failed kiosk health check), updater self-update 6 to 9, and two dev-lane updates on 12/10.
   - Still owed for B18: three consecutive customer-lane updates in one run, and the power-cut tests.
4. **Master card check** (added 12/10): the master card must have **no read errors ever**, and its **card ID must be recorded**. One card had a bad read on 12/3.
5. **Setup check before sealing** (added 12/10): one setup by someone **other than Patrick**, on an **outside network**, done in **under 10 minutes**, passing Wi-Fi and an update check (the M2 exit test).
6. **Sign 1.0.0 offline (Patrick), seal the master on the SanDisk card and boot a second card** (`goji-computer/deployment/image/README.md`, steps 4 and 7). No sealed image has ever been built (Claude review 12/10). The 12/3 and 12/9 Pi 5 provisions both kept SSH.

Nephi's 16:45 summary counts these as 7 gates by splitting step 6 into "sign and seal" and "boot a second card". The checks are the same.

### Milestone table

| M | Target | Status (2026-12-11) |
|---|---|---|
| M0 Scope lock | — | Done for v1 purposes (goji-computer #76). Stale-branch cleanup is housekeeping, not a gate. |
| M1 Updatable device | **Fri 11/20** (was 11/6) | Code largely merged: a full OTA run on the sandbox Pi installed from USB, rolled back a bad health check, rolled back a boot loop and refused a downgrade (goji-computer [#104](https://github.com/sophomorica/goji-computer/pull/104)); production keyring (primary + backup) pinned ([#105](https://github.com/sophomorica/goji-computer/pull/105)); old in-process OTA path retired ([#102](https://github.com/sophomorica/goji-computer/pull/102)). **Exit test not recorded:** the 12-step dev-Pi run in `OTA_TASKS.md` B18 has no recorded result. |
| M2 Golden image + first boot | ~12/4 (was 11/20) | In progress. Books baked into the image (goji-computer [#146](https://github.com/sophomorica/goji-computer/pull/146)). First golden-image build on a Pi 5 on 2026-12-03; first-boot storage grow and screen fixes ([#170](https://github.com/sophomorica/goji-computer/pull/170)). Image 1.0.0 is **not frozen**. No sealed image has ever been built. See "Top GTM milestone" above. |
| M3 Supportability | with M2 | In progress. Factory reset from Settings (goji-computer [#139](https://github.com/sophomorica/goji-computer/pull/139)). Updater log readable by Save logs to USB ([#177](https://github.com/sophomorica/goji-computer/pull/177)). Consumer reflash guide is a draft (`support/REFLASH_GUIDE.md`), not yet followed on a real unit. |
| M4 Dogfood (home test) | Phase A: now through Christmas · Phase B: early January | Decided 12/10 as two phases (see M4 below). |
| M5 GTM | after M4 | — |

### Image-freeze gates (detail)

The ordered gate list is under "Top GTM milestone" above. This section keeps the source doc for each test:
- Wi-Fi watcher: goji-computer [#204](https://github.com/sophomorica/goji-computer/pull/204).
- Lockdown F0–F7 (D17): `goji-computer/docs/LOCKDOWN.md` §10.
- Bluetooth keyboards and mice: `goji-computer/docs/BLUETOOTH.md` §10.
- Printing on real USB and network printers (D19): `goji-computer/docs/PRINTING_TEST_PLAN.md`.
- 4 GB memory: `COSTS.md`, "What moves the number".
- B18 update-system exit: `goji-computer/docs/OTA_TASKS.md` B18.
- Seal and second-card boot: `goji-computer/deployment/image/README.md`, steps 4 and 7.
- Wi-Fi hardening record: `~/goji-release/dry-run-pi5/wifi-hardening.txt` on Patrick's Mac.

### M0 — Scope lock
- SHIP_PLAN.md matches §1–2; Froggy removed; `offline-deps/` matches `backend/requirements.txt`.
- **Exit:** clean main in every repo; SHIP_PLAN == reality.

### M1 — Updatable device (CRITICAL PATH)
- Standalone updater (`updater/goji_updater/`): check → download → verify (keyring, revocation list) → stage → **apply** → health check → **auto-rollback**; boot guard; self-update; USB source; heartbeat client with opt-out.
- Release pipeline (build → sign offline → upload), beta/stable channels, versioned SQLite migrations with backup/restore.
- Cloud: `goji-ota` bucket, `ota-heartbeat` function + tables.
- **Exit:** 3 consecutive updates to a dev Pi, including one deliberately broken release that rolls back unattended and reports the failure; power-cut tests per `OTA_TASKS.md` B18; every §5a item has a contract field/rule and a test vector in `goji-cloud/ota/test-vectors/`.

### M2 — Golden image + first boot
- Reproducible image build (pi-gen or sdm), updater + public keys (primary + backup) baked in.
- First boot: expand FS, per-device SSH host keys / passwords / `.wifi_key` / install ID; **sshd disabled**; egress firewall on.
- Baked content: Kiwix + mini ZIM + `kiwix.service`, books (Gutenberg import), WordNet, Node, USB automount, CUPS.
- Setup wizard: profile → optional Wi-Fi → first update check.
- Fit checks: 64 GB card (OS + content + current & previous release); **active cooler under the 41 mm Bento lid**.
- **Exit:** someone who isn't Patrick flashes, boots, and has a child using it in <10 min with no SSH; Wi-Fi + update check verified on a network that isn't Patrick's.

### M3 — Supportability
- Factory reset (keeps OS + current release; wipes profiles/data after confirm; keeps install ID).
- Log export to USB.
- Heartbeat live + on-device opt-out toggle.
- Consumer reflash doc + recovery SD procedure.
- **Exit:** Patrick can diagnose a unit he has never touched.

### M4 — Dogfood (home test), in two phases

Patrick, 12/10: "before christmas maybe? i want to start doing stuff now but if it requires more people than probably after christmas". Split into two phases (recorded in `~/goji-sync/DECISIONS.md`, 12/10):

- **Phase A: Patrick's own household, now through Christmas, on dev/beta builds.** Uses the units Patrick already has. The home Pi 5 is a dev-lane unit (12/10). No sealed image is needed. Checklist: [`PHASE_A_HOME_CHECKLIST.md`](PHASE_A_HOME_CHECKLIST.md).
- **Phase B: 2 friend families, early January, on the sealed 1.0.0 image.** Starts only after the image freeze (target end of December).

Still in force from M4: ≥2 weeks of use, ≥2 OTA releases shipped to the units, and the exit test of zero bricks, zero SSH sessions, with issues triaged into U1+ or patches. The unit count in Patrick's home for phase A isn't fixed here; the earlier wording was "3 units in Patrick's home + 2 friend families".

### M5 — GTM
- Landing page, Stripe Payment Link (Patrick creates it; capped), quickstart card, privacy policy (heartbeat fields + opt-out; no child data leaves the device), Virginia sales-tax check, batch-build checklist.
- **Exit:** 5 sold → 20 sold.

---

## 5. M1 architecture constraints

1. **Contract first.** `goji-cloud/OTA_CONTRACT.md` is the SoT for manifest schema, bundle layout, signatures, channels, revocation, heartbeat. Device and pipeline code follow it.
2. **Signing:** ed25519; public keys baked into the image; private keys offline (D8). A compromised bucket must not be able to push code.
3. **Atomic swap:** versioned release dirs + `current` symlink; keep the previous release. Apply runs in the separate `goji-updater` service (D16).
4. **Health check + rollback:** after swap, restart and require a passing health check within a timeout; otherwise swap back, restore DB backup, record failure, report on next heartbeat. Boot-loop protection.
5. **Data safety:** SQLite backup before migrations; forward-only idempotent migrations; restore on rollback; autosave before install (D11).
6. **Self-update** with no window where neither updater can run.
7. **Bundles are app-level.** OS packages are out of scope for bundles (D5/D14). Content packs are a separate bundle type.
8. **Offline-tolerant:** no network → nothing breaks; USB update path as fallback.
9. **Channels:** beta/stable, read-only on device (D10); promotion re-points the stable pointer, no rebuild.
10. **Storage:** D13.

### 5a. Built for scale — frozen at image 1.0.0 (every unit carries this forever)

Cloud-side choices are cheap to change later. Device-side choices baked into 1.0.0 are not.

11. **Staged rollout:** `rollout.percent` + salt, deterministic per device (contract §2.1). Beta → stable 5% → 25% → 100%.
12. **Halt = yank + fix forward** (D15, contract §5).
13. **Upgrade from any version:** stepping-stone releases named in the manifest so a unit months behind still reaches the newest (contract §12.1).
14. **Forward-compatible manifest:** `format`, `schema_version`, unknown fields ignored, `min_updater_version` forces an updater self-update first.
15. **Jittered, server-tunable checks:** 10–20 min after boot, then `check_interval_s` ±10% from the pointer (contract §7).
16. **Versioned heartbeat payload** (`format`) so fields can be added later.
17. **Opt-out on the device in v1** (D12); parent-app toggle comes with U3.
18. **Release health dashboard (cloud, post-M1):** version distribution and rollback rate per release; block promotion if rollback rate exceeds a threshold.
19. **Pinned backup key + revocation list** (D8, contract §12.2–12.3).

---

## 6. Workstreams

| WS | Scope | Repo(s) | Milestone |
|---|---|---|---|
| WS-0 | M0 cleanup, doc fixes, deps alignment | all | M0 |
| WS-A | `OTA_CONTRACT.md` (done: goji-cloud #6, #9, #10) | goji-cloud | M1 |
| WS-B | Standalone updater + backend update routes + migrations + Settings UI + units | goji-computer | M1 |
| WS-C | Release pipeline: build, sign (offline), verify, publish/promote/yank | goji-computer `release/` | M1 |
| WS-D | Cloud: `goji-ota` bucket, heartbeat function + tables | goji-cloud | M1/M3 |
| WS-E | Golden image + first boot + content baking | goji-computer `deployment/` | M2 |
| WS-F | Setup wizard (profile → Wi-Fi → update check) | goji-computer frontend | M2 |
| WS-G | Factory reset, log export, recovery doc | goji-computer | M3 |
| WS-H | Security: SSH off, firewall default-on, narrow nmcli sudoers, sanitize Kiwix HTML, School Mode code inert in v1 | goji-computer | M2 |

Task-level breakdown and dependencies for WS-B/C/D: `goji-computer/docs/OTA_TASKS.md`.

---

## 7. Rules for agents

- Read this file, your repo's `CLAUDE.md`, and your task spec. Stay inside your task; one task per PR.
- Contracts (`OTA_CONTRACT.md`, `SYNC_API.md`) change first, in their own PR, then code.
- Do not add any path that sends child or profile data to the cloud (D2).
- Do not touch parent-app or sync code except to make it inert in v1; that belongs to U3.
- Every PR: tests for new behavior, updated docs, and a "how I verified" section. Anything needing real hardware is marked **NEEDS-PI**; anything needing Patrick (key ceremony, `supabase db push`, function deploy) is marked **NEEDS-PATRICK**.
- No secrets, signing keys, or real device IPs in git.
- If a decision in §1 blocks you, stop and write the question in the PR — don't decide it.
