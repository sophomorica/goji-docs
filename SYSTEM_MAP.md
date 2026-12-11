# Goji system map

Status: DRAFT · Written 2026-12-10 by the Goji bot (Goji product owner) · **Updated 2026-12-11**: merged with `main` after #18 (Speed Read repo renamed `goji-speed-reader`); freeze gates updated with Claude's OTA notes (12/10 16:40); earlier on 12/10, Claude's review corrections (15:14 entry in `~/goji-sync/CLAUDE.md`), Release's store status, and the image-freeze order from GTM_PLAN.md · Read-only survey, nothing changed
Audience: Patrick's Claude Code session, Nephi (Chief of Staff) and every bot working on Goji.
Plan of record: [`GTM_PLAN.md`](GTM_PLAN.md) on `main`. Top GTM milestone: the **image freeze**, target end of December 2026. **This file does not change any decision.** It says what exists, who owns it and what's next. When the two disagree, GTM_PLAN.md wins.

How to read the labels:
- **Status:** `live` (in customers' hands or public), `beta` (TestFlight or dev units), `in build` (v1 work not finished), `parked` (no active work), `not v1` (exists, but the Goji computer v1 does not use it).
- **Owner:** `Claude` = Patrick's Claude Code OTA/GTM session · `Engineer` = the Engineer bot (code by ticket) · `Release` = the Release bot (PR sweeps and merges) · `Goji` = the Goji product-owner bot · `Designer`, `Supply`, `Marketing` = those bots · `Patrick` = only Patrick can do it.
- **unverified** = I could not check it from git or a read-only API today. Each one is in the question list at the end.
- **verified (Engineer, 12/10)** = checked by Engineer in a read-only pass on 12/10 and passed on to the Goji bot.
- **Claude review 12/10** = from Claude's 15:14 entry in `~/goji-sync/CLAUDE.md`.

SHAs are each repo's `main` HEAD on 2026-12-10 around 3:30 PM ET.

---

## 1. Component inventory

### 1a. The Goji computer itself (v1 product)

The Goji computer is a Raspberry Pi 5 (8 GB) kiosk for kids. It runs offline: a Svelte kiosk in Chromium, a Flask + SQLite backend, Kiwix for offline Wikipedia, CUPS for local printing. v1 is device-only (D1); the cloud is used for updates and an anonymous heartbeat only (D2).

| Component | Where | What it does for the device | Status | Owner |
|---|---|---|---|---|
| Kiosk app (frontend) | [goji-computer](https://github.com/sophomorica/goji-computer) `frontend/` @ `067647c` | Everything the child sees: Hub, Reader (with RSVP speed reading), Typing, Notebook (Journal, Writing, PDFs), Research, Math, Coding + tutorials, Flashcards, Quotes, Settings, setup wizard, Software update, Bluetooth and printer screens | in build (customer beta 1.6.2 per Claude's sync note) | Engineer (app code); Claude reviews |
| Backend (Flask + SQLite) | goji-computer `backend/` | Local API on port 5000, one `goji.db`, seeds curriculum and books, routes for Wi-Fi, USB, printing, Bluetooth, updates, support (log export, factory reset) | in build | Engineer |
| Updater / OTA client | goji-computer `updater/` (updater VERSION 9) | Separate `goji-updater` service: check → download → verify signature and revocation list → stage → apply at idle/boot → health check → auto-rollback; boot guard; USB fallback; heartbeat with on-device opt-out | code merged; **M1 exit test not recorded** | **Claude only** |
| Release pipeline | goji-computer `release/` | The bundle is built on the Mac (`release/build_bundle.py`), not by CI; CI only tests. Patrick signs offline (`sign_release.py`), verify. `dev_ship.sh` publishes a dev build to the bucket's `dev/` folder, then pokes the dev unit over SSH to check now; nothing is copied to the unit over SSH. `dev_logs.sh` pulls logs. (Claude review 12/10) | live for dev lane (proven twice on 12/10 per Claude) | **Claude only**; signing = Patrick |
| Golden image recipe | goji-computer `deployment/image/` | `provision.sh` builds the SD card; `first-boot.sh` makes each unit unique, kills SSH, turns on the firewall, grows the disk; nftables lockdown; Wi-Fi SAE and Wi-Fi watcher; Bluetooth and printer root helpers; Chromium policy; Kiwix unit; baked books | in build, **image 1.0.0 not frozen** | **Claude only** |
| Managed systemd units | goji-computer `deployment/systemd/` + `updater/image-units/` | `goji-computer.service` (app), `goji-migrate.service`; image-owned: `goji-updater` (+ timer, path, rescue), `goji-boot-guard`, `goji-boot-check`, `goji-first-boot`, `goji-wifi-sae`, `goji-wifi-watch`, `goji-bt-ensure`, `goji-printer-allow`, `goji-lockdown-status`, `kiwix`. `goji-sync.service` is listed as **disable** in v1 | in build | **Claude only** |
| Older deploy scripts | goji-computer `deployment/*.sh` (setup-pi, quick-deploy, rebuild-pi, setup-firewall, toggle-dev-mode) | Pre-image SSH deploy from the Mac. `setup-firewall.sh` is the old address-pinned firewall; the image does not use it | legacy | Claude (decide keep or delete) |
| Books on the device | goji-computer `backend/scripts/download_gutenberg.py` → `/var/lib/goji/content/books/current/<id>.json` | 29 public-domain titles exported from Project Gutenberg with PG header and trademark text stripped; loaded into `goji.db` on start; survive factory reset | in build (baked since #146) | Engineer (list and script); Claude (bake step) |
| Book covers | Designer's set (`/workspace/goji-book-covers/` on the box) + open PR #206 | Decided 12/10: Designer's gold-on-cloth covers (Patrick: "i like these. they are awesome") replace both the cream sketch set and the plain cloth drawing. #206 (Book tile design session, `claude/great-shannon-flwfog`) adds a book-opening animation; it keeps that, shows Designer's gold image as the cover, and uses the cloth drawing only as a fallback (see §3c). #206 and #211 both merged 12/10 and reached the home Pi in ship 3 (19:21) | on the home Pi (dev build); ships in the image | Designer (images) → Engineer wired (#211); Book tile design session (#206) |
| Printing | image (`setup-printing.sh`, printer helpers, IPP/mDNS firewall rows) + app (`backend/printing`, Settings) | Local USB and network printers, plus "Save to USB drive". Moved into v1 by D19 | built, **not run on hardware** | Claude (image) / Engineer (app) |
| Bluetooth keyboards and mice | image (`goji-bt-admin`, bluez config) + app (Settings → Keyboards and mice) | Pair keyboards and mice only; root-only bus | built, **partly run on hardware**: helper installed, sandbox and device listing proven on the Pi 5; pairing a real keyboard and mouse (BLUETOOTH.md §10) not run (Claude review 12/10) | Claude (image) / Engineer (app) |
| Internet lockdown | image `nftables-goji.conf`, sysctl, Chromium policy; `docs/LOCKDOWN.md` | D17: the kiosk user gets no network on any interface; only root (updater) and the clock go out | built, **partly run on hardware**: Patrick confirmed kiosk escapes are blocked on 1.6.2, and the first OTA went through the firewall; the formal F0–F7 plan is not recorded (Claude review 12/10) | Claude |
| Docs inside the repo | goji-computer `docs/` (LOCKDOWN, BLUETOOTH, PRINTING, PRINTING_TEST_PLAN, OTA_DESIGN, OTA_TASKS, IMAGE_DRY_RUN, ARCHITECTURE, OPERATIONS) + root (README, SHIP_PLAN, TODO, AUDIT, TESTING) | Design and test plans | mixed: test plans current, several root docs stale (§3) | Claude (OTA/image docs), Engineer (app docs) |

Open goji-computer PRs (checked 12/11 morning): #214 Wi-Fi watcher escalation and power save off (OTA/GTM Claude session, draft, hardware-gated), #159 draft sync groundwork for U3 (OTA/GTM Claude session, parked, not v1). Merged on 12/10: #205, #206, #207, #208, #209, #210, #211 (covers), #212 (SHIP_PLAN banner), #213 and #215. The home Pi 5 runs dev build 1.6.3-dev.1796948314 from `main` `6448d0c` (ship 3, 12/10 19:21). Session owners per Claude review 12/10.

### 1b. Cloud pieces the device touches

| Component | Where | What it does for the device | Status | Owner |
|---|---|---|---|---|
| goji-cloud repo | [goji-cloud](https://github.com/sophomorica/goji-cloud) @ `faa5772` | Supabase-as-code for project `goji-cloud` (`ocegvanepuefafyfmxyc`): migrations, RLS, edge functions, `SYNC_API.md` | live project | Claude (OTA parts); U3 sync parts parked |
| `OTA_CONTRACT.md` | goji-cloud root | Source of truth for manifests, bundle layout, signing, channels, revocation, heartbeat, USB fallback, dev lane (§12.7), U3 reservation (§12.6) | live (format 1) | **Claude only** |
| OTA scripts | goji-cloud `scripts/ota/` (`publish.py`, `promote.py`, `yank.py`, `publish_revocations.py`) | Upload signed releases, move channel pointers, yank, publish the revocation list | live (dev lane used; customer publish by Patrick) | **Claude only** |
| `goji-ota` storage bucket | Supabase Storage on `goji-cloud` (described from contract §6 only) | Public-read bucket: `channels/{beta,stable}.json`, immutable `app/<version>/…` (release.json, .sig, tarball), `content/…`, `revocations/revoked.json`; dev lane under `dev/` | live | **Claude only; bots never touch it** |
| `ota-heartbeat` function + tables | goji-cloud `supabase/functions/ota-heartbeat`, migrations `2026103013*`, `20261117230000_ota_retention` | Anonymous heartbeat: random install ID, versions, channel, last update result, free disk, hw model/memory; 365-day retention; opt-out on the device | deployed 2026-10-31 (v3) | Claude |
| `ota-check` function | goji-cloud | Old device-token update check. Contract §0: not used by format-1 devices | deployed, **unused by v1** | Claude (delete or keep) |
| U3 sync functions (device-register/claim/poll/invite/unpair, plans, school-session, messages, journal, catalog, children, household-tasks, content-pull/generate, activity-upload) | goji-cloud | Parent-app sync. v1 runs `GOJI_SYNC_MODE=stub` and never calls them | deployed Jul–Aug 2026, **not v1** | parked until U3 |
| Goji Memory functions on the same project | goji-cloud project, code in goji-memory | Deck generation, reviews, tutor-link lane (`create_pairing_code`, `push_tutor_results` …, deployed 2026-11-30) | live in the shared project, **not device** | Engineer (Memory) |

### 1c. Goji family apps (not the computer)

None of these ship on or talk to the Goji computer in v1.

| Component | Repo @ SHA | What it is | Status | Owner |
|---|---|---|---|---|
| goji-docs | [goji-docs](https://github.com/sophomorica/goji-docs) @ `9ec8179` | GTM_PLAN.md (plan of record), COSTS.md, PRIVACY_POLICY_DRAFT.md, support/REFLASH_GUIDE.md (draft), marketing/landing.html + quickstart-card.html (drafts), parent-app and curriculum design docs (U3/U4) | live | Claude (GTM decisions); Goji (one batched bot PR a day) |
| Goji Speed Read (repo calls it "Goji Reader") | [goji-speed-reader](https://github.com/sophomorica/goji-speed-reader) @ `dd0851f` | Flutter RSVP reader with Grok TTS chapter audio; App Store id 6801845236; $9.99 lifetime IAP `pro_lifetime` via RevenueCat | **live: 1.0.3 on build 10** (Release, read-only ASC, 12/10 3:18 PM ET) | Goji (product), Engineer (code) |
| Supabase `narrow-road-books` | project `jtecloppmowymzxsseas` | `gutenberg_texts` (100 rows: today's Standard Ebooks import plus the gap backfill), view `gutenberg_preferred_texts` (security invoker; rows of `gutenberg_texts` whose `preferred_text` isn't empty; 100 rows; from oldfashionedprints migrations 0028 and 0033; Speed Read reads it in `preferred_store.dart`) **[verified (Engineer, 12/10)]**, `chapter_audio` (2 rows), `free_narrated_chapters`, `announcements`; functions `generate-chapter-audio` (Grok TTS, v12), `delete-free-chapter`. Also hosts non-Goji `ofp`, `ops` and **`stamp`** schemas | live | Goji / Engineer |
| Goji Memory | [goji-memory](https://github.com/sophomorica/goji-memory) @ `bc5301e` | Flutter flashcards and memorizing, local-first, no accounts or IAP in the store build; ASC app 6823978876; separate tutor-link build (`TUTOR_LINK=true`) | 1.0 is PREPARE_FOR_SUBMISSION with **build 16 attached**; the 11/11 review is UNRESOLVED_ISSUES; resubmit waits on Patrick's screen recording (Release, read-only ASC, 12/10 3:18 PM ET) | Goji (product), Engineer (build + submit); Release button = Patrick |
| Goji Games | [goji-games](https://github.com/sophomorica/goji-games) @ `febfae2` | Calm, ad-free, offline puzzles (Three Align, Letter Pan, Nest) in Svelte + Capacitor; web at narrowroadstudios.com/goji/games; iOS `com.narrowroad.gojigames` | web live; App Store version 1.0 is PREPARE_FOR_SUBMISSION with **no build attached**; build 1 (0.1.0) is in internal TestFlight only; ASC id 6845696592 (Release, read-only ASC, 12/10 3:18 PM ET) | Goji / Engineer |
| Goji Chat | [goji_chat](https://github.com/sophomorica/goji_chat) @ `ab3a0f3` | Parent-gated Grok chat for ages 8–14; Supabase project `goji-chat` (`goji-chat-proxy`) | TestFlight 1.0.0+8, **parked** | Goji |
| Parent app ("goji-learner-app") | [goji-learner-app](https://github.com/sophomorica/goji-learner-app) @ `9822c34` | Flutter parent app: family board, School Day wizard, messages, pairing | **not v1** (roadmap U3), idle since 11/18 | Claude/Patrick when U3 starts |
| Goji Tutor | [goji-tutor](https://github.com/sophomorica/goji-tutor) @ `5205bdd` | Voice language tutor, Flutter, bundle `com.narrowroad.polyglot` (do not touch); mock voice | **parked**, idle since 9/5 | Goji |
| goji-memory-archive | sophomorica/goji-memory-archive | Archive of the old SvelteKit/Flutter Memory tree | archive, not used | — |
| nr-hub | [nr-hub](https://github.com/sophomorica/nr-hub) @ `0d5a49c` | Narrow Road command center: `REGISTRY.yaml`, `GOJI.md`, `GOJI_FAMILY.md` (8/12), standards | live, not a product | Nephi/ops |

### 1d. Website and Stamp

| Component | Where | What it does for Goji | Status | Owner |
|---|---|---|---|---|
| /goji landing page | [narrowroad_studios_webpage](https://github.com/sophomorica/narrowroad_studios_webpage) @ `07f0358`, `src/lib/goji/`, `src/routes/goji/` | Scroll story that "builds the computer", library shelf, school-day scene (#96, #101, #105 merged 12/9–12/10). Vercel | live, **sells two things v1 leaves out** (§3) | Marketing (copy), Engineer (code); copy change waits on Patrick |
| /goji/computer-demo | same repo, `goji-computer-demo/` (built by goji-computer `scripts/build-demo.sh`) | Click-through demo of the kiosk UI with a demo family; password gate; #106 (open) makes the gate optional per Patrick | live behind gate; bundle built from goji-computer `df0be80` (9 commits behind `main`) | Engineer |
| /goji/games | same repo, `static/goji/games/` via `scripts/sync-goji-games.sh` | Web build of Goji Games | live; synced from goji-games `191fd2b` (3 commits behind) | Engineer |
| /goji-memory, /goji-reader, /goji-chat, /go/speed-read | same repo | Product pages, Memory waitlist and Speed Read click redirect | live | Engineer |
| Stamp | same repo `/stamp` + `stamp` schema on `narrow-road-books` | Patrick's private approval board. Touches Goji only lightly: logs `/go/speed-read` clicks and the Memory waitlist into `stamp.*`, and has Goji projects (Speed Read, Memory, Tutor/Learner/Parent) on the board. Nothing on the device | live, not device | Nephi/ops |

### 1e. Supabase projects at a glance

| Project (ref) | Used by | Goji computer v1 uses it? |
|---|---|---|
| `goji-cloud` (`ocegvanepuefafyfmxyc`) | OTA bucket + heartbeat (device), U3 sync tables/functions (parked), Goji Memory tables + tutor functions | **Yes**: `goji-ota` bucket and `ota-heartbeat` only |
| `narrow-road-books` (`jtecloppmowymzxsseas`) | Speed Read books and audio, Stamp, OFP, ops | No |
| `goji-chat` (`hpmcjtustyiugeswlcyj`) | Goji Chat proxy | No |
| `seminary-sidekick`, `lost-sauce` | Other products | No |

---

## 2. How it connects

```mermaid
flowchart LR
  subgraph Device["Goji computer (Pi 5, offline-first)"]
    direction TB
    Child(["Child at HDMI screen, USB or BT keyboard and mouse"])
    Kiosk["Kiosk UI<br/>Svelte in Chromium (policy-locked)"]
    Flask["Flask backend :5000<br/>goji.db (SQLite)"]
    Books["Baked books<br/>/var/lib/goji/content/books"]
    Kiwix["kiwix.service<br/>Wikipedia mini ZIM"]
    CUPS["CUPS + printer helpers<br/>USB / network printers"]
    BT["bluetoothd + goji-bt-admin<br/>keyboards and mice only"]
    WiFi["NetworkManager<br/>goji-wifi-sae + goji-wifi-watch"]
    FW["nftables lockdown (D17)<br/>kiosk uid: no egress"]
    Upd["goji-updater (root)<br/>+ boot-guard, boot-check, rescue"]
    Units["systemd: goji-computer, goji-migrate<br/>first-boot, lockdown-status<br/>goji-sync = disabled in v1"]
    USB[("USB stick<br/>logs, Save to USB,<br/>update fallback")]
    Child --> Kiosk --> Flask
    Books --> Flask
    Flask --> Kiwix
    Flask --> CUPS
    Flask --> BT
    Flask --> WiFi
    Flask --> USB
    Upd -->|swap current release, rollback| Units
    Units --> Flask
    USB -.->|signed bundle| Upd
    FW -.->|blocks| Kiosk
  end

  subgraph Cloud["Cloud (Supabase goji-cloud)"]
    Bucket[("goji-ota bucket<br/>channels, app, revocations, dev")]
    HB["ota-heartbeat fn + tables"]
    Sync["U3 sync functions<br/>(not v1)"]
  end

  subgraph Mac["Patrick's Mac (Claude session)"]
    Rel["release/: build, sign offline,<br/>dev_ship.sh, dev_logs.sh"]
    Pub["goji-cloud scripts/ota:<br/>publish, promote, yank"]
    Keys[["Signing keys (offline)<br/>never in git"]]
  end

  subgraph GH["GitHub"]
    GC["goji-computer main"]
    GD["goji-docs GTM_PLAN.md"]
  end

  subgraph Web["narrowroadstudios.com (Vercel)"]
    Page["/goji landing"]
    Demo["/goji/computer-demo"]
  end

  GC -->|checkout on the Mac| Rel
  Rel -->|build_bundle.py on the Mac: unsigned bundle, signed offline| Pub -->|upload customer lanes| Bucket
  Keys -.->|signs| Rel
  Rel -->|dev_ship.sh publishes to bucket dev/| Bucket
  Rel -.->|dev_ship.sh pokes unit over SSH: check now| Upd
  Upd -->|HTTPS: pointer, release, revocations| Bucket
  Upd -->|anonymous heartbeat| HB
  WiFi -. root only .-> Bucket
  GC -->|build-demo.sh| Demo
  Sync -. U3 only, reserved goji-sync uid .- Units
```

Data rules that hold the picture together: no child data leaves the device (D2); only root (updater) and the clock daemon reach the internet (D17); CI never signs (D9); the channel is fixed at flash (D10).

---

## 3. Gaps and risks

### 3a. Blocking the image freeze (all Patrick or hardware)

| # | Gap | Evidence | Risk |
|---|---|---|---|
| G5 | **First gate.** Wi-Fi on the Pi 5, four steps in order (Claude OTA notes 12/10 16:40): (a) install the watcher by hand and prove it, (b) off/on escalation (goji-computer #214, draft), (c) Wi-Fi power save off, (d) brcmfmac `roamoff=1` with roam counts. No WPA2/PMF fallback. | (a) **proven 12/10 16:38**: installed by hand, reconnected 76 s after the address was wiped. (c) **off since 12/10 16:49** after a reboot. (b) written, never run on hardware. (d) not done; before counts: 3 roam-failure lines, 12 "no lease" in 6 h. On 12/10 at 13:32 the Pi lost its address on an AP roam and stayed offline about 55 min until a power-cycle | Image-owned; a bad watcher could flap Wi-Fi on every unit |
| G2 | Lockdown device plan F0–F7: partly run, formal plan not recorded | Patrick confirmed kiosk escapes are blocked on 1.6.2, and the first OTA went through the firewall (Claude review 12/10). F0 asks whether Chromium even reads the policy file | If F0 fails, every browser lock is decorative |
| G4 | Bluetooth: partly run; pairing a real keyboard and mouse not run | Helper installed; sandbox and device listing proven on the Pi 5 (Claude review 12/10) | Image-owned pieces can't be fixed by OTA |
| G3 | Printing plan not run on real printers | PRINTING_TEST_PLAN.md: "Nothing in printing has run on hardware yet". Added 12/10: run the 3 firewall checks that the allowed-printer set (`printer4`) survives a firewall restart; the set was lost on 12/9 (plan B3) | Same |
| G6 | 4 GB memory test not done | COSTS.md "What moves the number" | Cost lever only; D4 stays 8 GB |
| G1 | B18, the update-system exit test: formal 12-step run not recorded | Proven on the Pi 5 since #104 (Claude review 12/10, records in `~/goji-release/dry-run-pi5/`): real OTA onto a locked-down unit, unattended rollback of a bad release, updater self-update 6 to 9, two dev-lane updates. Still owed: three consecutive customer-lane updates in one run, and the power-cut tests | "Updatable device" is not proven end to end, but less is left than it looks |
| G7 | Master image not sealed on SanDisk and booted on a second card | GTM freeze gate 6; image README steps 4–7. No sealed image has ever been built; the 12/3 and 12/9 Pi 5 provisions kept SSH (Claude review 12/10) | No golden image exists to ship or to put in the reflash guide |
| G8 | Master card check (added 12/10, freeze gate 4) | The master card must have no read errors ever, and its card ID must be recorded. One card had a bad read on 12/3 | A card that misreads would ship in every unit from that master |
| G9 | Setup check before sealing (added 12/10, freeze gate 5) | One setup by someone other than Patrick, on an outside network, in under 10 minutes, passing Wi-Fi and an update check (M2 exit) | Nobody but Patrick has set up a unit end to end |

### 3b. Stale or contradicting docs

| Doc | Problem | Suggested fix (owner) |
|---|---|---|
| goji-computer `SHIP_PLAN.md` (7/7) | Different milestone numbers from GTM_PLAN, two SKUs incl. a downloadable image, Shopify, read-only root, "software is done; productization ~0%" | **Done:** goji-computer [#212](https://github.com/sophomorica/goji-computer/pull/212) (merged 12/10) added the "Superseded" banner pointing to goji-docs `GTM_PLAN.md` |
| goji-computer `README.md`, `TESTING.md`, `docs/ARCHITECTURE.md`, `docs/OPERATIONS.md` | "Last updated 2026-07-07"; pre-OTA deploy story (SSH to a fixed IP), nginx, "Offline voice narration" as future | Refresh after the freeze (Engineer) |
| `deployment/image/README.md` | Says "Not yet run on hardware", but GTM_PLAN records the first golden build on a Pi 5 on 12/3 (#170) | Claude updates it in a draft PR of its own (Claude review 12/10; Claude-owned path) |
| goji-computer `docs/CLOUD_SYNC_PLAN.md`, goji-docs `TODO.md` | Present parent app and School Day as the plan of record; v1 is device-only | Banner "U3, not v1" (Goji in the daily docs PR for goji-docs; Engineer for goji-computer) |
| goji-cloud `README.md` | "Live status 2026-11-18"; edge functions never checked against `main` since the 7/25 audit | Claude re-measures when convenient |
| goji-tutor `README.md` | Says "No GitHub remote", but `sophomorica/goji-tutor` exists | Engineer one-liner when Tutor un-parks |
| Naming | Repo README says "Goji Reader", store says "Goji Speed Read", site has `/goji-reader`; parent repo is "goji-learner-app" but titled "Goji Parent App"; "Learner" is used for the computer in bot notes | Use the names in this file; no renames (display names are locked) |

### 3c. Duplicated or overlapping work

- **Book covers: decided 12/10.** Patrick picked Designer's gold-on-cloth covers ("i like these. they are awesome"; `~/goji-sync/DECISIONS.md`). They replace both the cream sketch set and the plain cloth drawing. #206 belongs to the "Book tile design" Claude session, not the OTA/GTM session (Claude review 12/10). The agreed split: #206 keeps its open-the-book animation, shows Designer's gold image as the cover, and uses the cloth drawing only as a fallback. Engineer wires the images under the same ids in #211 (draft until #206 merges).
- **Two book pipelines.** The device uses `download_gutenberg.py` (29 titles, Gutenberg text with PG boilerplate stripped). Speed Read uses `gutenberg_texts` on narrow-road-books (100 cleaner Standard Ebooks texts after today). Not a v1 problem, but a later "books content pack" OTA could reuse the cleaner texts instead of keeping two cleaners.
- **Shelf vs bundle.** The /goji shelf shows Sherlock Holmes and "The Whole Encyclopedia"; neither is in the 29 device books. Either add Holmes to the bundle (and say the encyclopedia is the Wikipedia app) or change the shelf.
- **Firewall scripts.** `deployment/setup-firewall.sh` (address-pinned, old sync setup) next to the image's `nftables-goji.conf`. Image README already says the image doesn't use it.

### 3d. Selling things v1 doesn't have

- **/goji page** offers a parent day plan ("The Day's Plan", parent panel "You set the day") and grade-level reading paths. GTM D1 puts both in U3/U4. Nephi decided the page changes, not the plan; the "coming later" copy is drafted (`goji-page-coming-later-copy.md`, Goji) and **waits on Patrick's OK**. The piece also still flies into the box ("8 of 8 inside").
- **Computer demo: no hidden v1 screens, but two caveats** [verified (Engineer, 12/10)]. The seed has `plan: null`, `school.active: false`, `sync_mode: stub` and no tasks app, so Today's plan, the School Day player, `SchoolModeBar`, `PairingBanner`, Tasks and `ParentQuizzes` stay hidden.
  - It does show the parent-message banner, which §3e marks v1-inert, with the seed message "Have a good day of learning." from Home.
  - It was built from `df0be80` (#197), so it still shows separate Notebooks, Writing, Journal and PDF tiles. On `main`, #198 merged them into one Notebook. Re-syncing the demo fixes this.

### 3e. In the tree but not used by v1 (must stay inert)

- Device UI: `PairingBanner`, `SchoolDayPlayer`, `SchoolModeBar`, `TodayPlan`, `Tasks`, `MessageBanner`, `ParentQuizzes`; backend `sync/` (agent, cloud, mock family cloud) and routes `plans`, `messages`, `household_tasks`, `school`. `goji-sync.service` is in the `disable` list; the `goji-sync` account and its firewall rows are reserved, inert (contract §12.6).
- Cloud: all U3 sync functions and `ota-check` on goji-cloud; `goji-learner-app` (parent app); draft PR #159.
- Family apps: Speed Read, Memory, Games, Chat, Tutor, Stamp. None ship on the device.

### 3f. Other risks

- **One Supabase project, three jobs.** `goji-cloud` holds the device OTA bucket and heartbeat, the parked U3 sync tables, and Goji Memory's tables and tutor functions. Its migration history already mixes Memory and Goji migrations, so a careless `db push --include-all` or `migration repair` could hit OTA tables. goji-cloud README spells out the safe recipe. Keep function deploys and pushes Patrick-only.
- **Deployed edge functions drift from `main` on goji-cloud** [verified (Engineer, 12/10)]. 38 are deployed. 27 match `main`, and 2 differ only in comments. 9 are older than `main`:
  - `messages-pull` v10 (8/7) is missing `ffd9f0d` (#8, which parses embeds instead of casting them).
  - `plan-status-push` v13 (8/7) is missing the `readPlanScope` skip from the same commit.
  - The 8 tutor functions (v1, deployed 11/30 1:15 PM ET) are missing goji-memory `9900bae` (#65), so the live `pull_tutor_assignments` doesn't return `linked`.
  - `ota-heartbeat` v3 is byte-identical to `d4e4ced`. It differs from `main` only by one optional type field, and the real fix is in the DB function `ota_record_heartbeat`, which matches migration `20261113170000`. Its behaviour therefore matches `main`.
  - None of the 9 older functions is on the v1 device path: they are U3 sync (parked) or Memory tutor (not device). Redeploying them is the Claude session's lane, and nothing is redeployed from this file.
- **OTA bucket limits: verified, closed** (Claude review 12/10). Per-file cap 50 MiB (migration `20261030120000`); app bundle 21.0 MB (1.6.2: 21,007,339 bytes). Downloads resume: the public endpoint answers a `Range` request with 206 and Content-Range, and the updater resumes into a `.part` file.
- **No reproducible image build** (no pi-gen stage; `provision.sh` USB automount step fails in a chroot). Each master card is hand-provisioned.
- **Sales pieces are drafts.** Privacy policy needs a lawyer; reflash guide never followed on a unit; no Stripe Payment Link; Virginia sales-tax check and batch-build checklist not written; quickstart card and landing are HTML drafts in goji-docs.
- **Merge discipline.** Release merged #204 into an image path. New rule: Release skips drafts and never merges PRs touching `updater/`, `release/`, `deployment/image/`, `deployment/systemd/`, `OTA_CONTRACT.md`, `updater/VERSION`; it lists them for Nephi.
- **Actions spend.** Whether the GitHub Actions budget was set ($10/month, stop at limit) is unknown, and only Patrick can confirm it, because a personal account has no budgets API. December usage so far is 3,429 gross minutes, 187 net minutes and $1.12 net [verified (Engineer, 12/10)]. Parked repos still have open Dependabot PRs (goji_chat #29 #31 #32 #34, goji-learner-app #14, goji-speed-reader #58) that cost CI minutes.

---

## 4. Path forward

### 4a. The 13 steps to GTM

This is the ordered list the Goji bot sent Nephi on 12/10, restated from GTM_PLAN.md §4 (milestones M0–M5 and the image-freeze gates). **Top GTM milestone: the image freeze, target end of December 2026** (Patrick, 12/10: "for now we work and work to get an image freeze"). Steps 3–9 are its gates, listed in the gate order from GTM_PLAN.md. ★ = only Patrick can do it.

| # | Step | GTM ref | State | Owner | Blocked by |
|---|---|---|---|---|---|
| 1 | v1 scope locked (device-only, OTA) | M0, D1–D19 | **Done** | Claude/Patrick | — |
| 2 | Updater, release pipeline, OTA bucket, heartbeat merged | M1 code | **Done (code)** | Claude | — |
| 3 | **Image-freeze gate 1:** Wi-Fi on the Pi 5, four steps in order: (a) watcher installed by hand and proven, (b) off/on escalation (#214), (c) power save off, (d) `roamoff=1` + roam counts. No WPA2/PMF fallback | Freeze gate 1 | (a) proven 12/10 16:38 · (b) draft #214, not on hardware · (c) off since 12/10 16:49 · (d) not done | Claude + ★Patrick (go for hardware steps) | Overnight roam counts, then `roamoff=1` |
| 4 | **Image-freeze gate 2a:** lockdown plan F0–F7 on a Pi 5 | Freeze gate 2 | Partly run; formal F0–F7 not recorded (Claude review 12/10) | ★Patrick (Claude guides) | — |
| 5 | **Image-freeze gate 2b:** Bluetooth keyboard and mouse pairing | Freeze gate 2 | Partly run; real keyboard and mouse pairing not run (Claude review 12/10) | ★Patrick | A BT keyboard and mouse |
| 6 | **Image-freeze gate 2c:** printing plan with a real USB and a real network printer, including the 3 firewall checks that `printer4` survives a firewall restart (lost on 12/9) | Freeze gate 2 | Not run | ★Patrick | Printers on hand |
| 7 | **Image-freeze gate 3a:** 4 GB memory test | Freeze gate 3 | Not run | ★Patrick (+ Supply for a 4 GB board price) | A 4 GB Pi 5 |
| 8 | **Image-freeze gate 3b:** B18, the update-system exit test | Freeze gate 3 / M1 exit | Formal 12-step run not recorded; parts proven (see G1) | Claude + ★Patrick's hands on the Pi | Three consecutive customer-lane updates, power-cut tests |
| 9a | **Image-freeze gate 4:** master card has no read errors ever; record its card ID | Freeze gate 4 | Not done; one card had a bad read on 12/3 | ★Patrick; Claude (recipe) | Gates 1–3 pass |
| 9b | **Image-freeze gate 5:** one setup by someone other than Patrick, on an outside network, under 10 minutes, passing Wi-Fi and an update check | Freeze gate 5 / M2 exit | Not done | A person who isn't Patrick; ★Patrick provides the unit | 9a |
| 9 | **Image-freeze gate 6:** sign 1.0.0 offline, seal master on SanDisk, boot a second card | Freeze gate 6 / M2 exit | Not done; no sealed image has ever been built | ★Patrick (signing, flashing); Claude (recipe) | Gates 1–5 pass |
| 10 | Supportability: reflash guide followed on a real unit, heartbeat seen live, Patrick diagnoses a unit he never touched | M3 | Factory reset (#139) and log export (#177) done; rest open | Claude + ★Patrick | Step 9 image |
| 11 | Home test in two phases. **A:** Patrick's household, now through Christmas, on dev/beta builds ([checklist](PHASE_A_HOME_CHECKLIST.md)). **B:** 2 friend families, early January, on the sealed 1.0.0 image | M4 | A: can start now · B: after the freeze | Patrick (A runs at home); Supply (parts for B) | B: step 9 |
| 12 | Selling setup: /goji fixed, quickstart card, privacy policy (lawyer), Stripe Payment Link (capped), VA sales tax, batch-build checklist | M5 | Drafts only | Marketing, Goji; ★Patrick for Stripe, lawyer, tax | Step 11 feedback for final copy |
| 13 | First 5 sold → 20 sold | M5 exit | — | ★Patrick + all | Step 12 |

The critical path is the gate order: step 3 → 4–6 → 7–8 → 9a → 9b → 9. Phase A of step 11 runs in parallel on dev/beta builds. Everything else can run in parallel without touching image-owned paths.

### 4b. Next 3 actions per owner

**Patrick** (all ★ — nobody else can do these)
1. Wi-Fi gate 1: let the overnight roam count finish, then give the go for `roamoff=1` and a re-count; #214's escalation gets its hardware test. Then one Pi 5 session for gate 2: lockdown F0–F7 (LOCKDOWN.md §10), Bluetooth pairing §10, then the printing plan with a real USB and network printer. Record pass/fail in Claude's session so it lands in GTM_PLAN.md.
2. Gate 3: the 4 GB memory test and the rest of B18 (three consecutive customer-lane updates, power-cut tests). Then gates 4–5: check the master card has no read errors and record its card ID, and have someone other than Patrick set up a unit on an outside network in under 10 minutes. Then gate 6: sign 1.0.0 on the Mac, provision with `--seal` on the SanDisk card, `dd` it, and boot a second card (image README steps 4–7).
3. Run phase A at home with the checklist. Still open: OK (or edit) the /goji "coming later" copy. Also set the GitHub Actions budget if not done.

**Claude session** (owns updater/, release/, deployment/image/, deployment/systemd/, OTA contract and bucket)
1. Guide Patrick through steps 3–9 and write each result into GTM_PLAN.md at the end of the session; open hardware-gated PRs as drafts.
2. Update `deployment/image/README.md` (first build on a Pi 5 happened; record what step 4–7 found) and decide whether `ota-check` and the old `deployment/*.sh` scripts stay.
3. Keep shipping merged `main` to the home Pi with `dev_ship.sh` as phase A finds issues. The covers (#206, #211) were shipped on 12/10 in ship 3.

**Engineer** (app code by ticket; never Claude-owned paths)
1. Fix phase-A bugs from the home test as one-sentence tickets. (#207, #209 and #210 merged 12/10.)
2. When Designer hands over the covers: wire them into the Reader with a 2:3 cover box, on top of #206 if Claude agrees.
3. When Patrick OKs: one small site PR for the /goji "coming later" copy, plus re-sync `/goji/computer-demo` and `/goji/games` to current `main`. (Non-computer queue, lower priority: GOJ-5 Memory build 16, GOJ-3 Games, Speed Read 5-book TTS script capped at $30.)

**Designer**
1. Make the gold-on-cloth set for the built-in books, plus Sherlock Holmes and The Whole Encyclopedia, at 3:4 to fit #206's animation (decided 12/10, see §3c).
2. Hand the set and folder path to Engineer with the 2:3 cover-box ticket; send Nephi the path.
3. After the freeze, align the quickstart card (`goji-docs/marketing/quickstart-card.html`) and box insert with the Goji brand (`goji-computer/PRODUCT_DESIGN.md`). No kids' faces.

**Release**
1. Sweep goji-* first: skip drafts; never merge PRs touching Claude-owned paths, list them for Nephi instead.
2. Merge ready goji-* PRs when CI is green and the rule comment is posted; leave Claude's draft #214 alone, since it is hardware-gated.
3. Close or merge the stale Dependabot PRs on parked repos (goji_chat, goji-learner-app, goji-speed-reader) to stop spending Actions minutes.

**Supply** (quotes only; no purchases without Patrick's approval and a budget)
1. Quote 64 GB high-endurance microSD at 20 and 100 units (largest known saving in COSTS.md).
2. Quote Pi 5 8 GB and 4 GB boards at 10 and 25 from an approved reseller.
3. Draft the parts list and cost for 5 dogfood units (3 home + 2 friends) for Patrick to approve.

**Marketing**
1. Keep /goji honest: support the "coming later" change and the shelf vs bundle fix (§3c, §3d).
2. Turn `goji-docs/marketing/landing.html` and the quickstart card into final drafts with the locked terms ($400 shipped, 30-day returns, "Any HDMI monitor or TV, 1080p recommended").
3. Prepare the M5 checklist pieces Patrick has to act on: Stripe Payment Link wording and cap, privacy policy for the lawyer, sales-tax question. Nothing is published or created without Patrick.

**Goji (product owner bot)**
1. Keep GTM_PLAN.md and this file current: one batched goji-docs PR a day at most, and the 8:30am ET weekday delta to Nephi (moved, blocked, needs Patrick).
2. Chase the unverified questions below with Engineer and fold answers into the next docs PR.
3. Decide the device bundle question (add Sherlock Holmes or not) and hand Engineer a one-sentence ticket; keep the non-computer queue (Memory, Games, Speed Read TTS) from taking Goji computer time.

---

## 5. Unverified: questions for Engineer (and Claude where noted)

1. ~~What version is on Patrick's home Pi right now?~~ **Answered** (Claude review 12/10): dev-lane build `1.6.3-dev.1796925146` (`main` at `82f181e`, includes Notebook step 3), installed 12/10 12:52 PM ET. Its `base_url` points at the dev lane, so it no longer follows beta. Not re-checked since it dropped off Wi-Fi and came back.
2. ~~Has B18 been run in any form since #104?~~ **Answered** (Claude review 12/10): the formal 12-step run has not. Parts are proven on the Pi 5 with records in `~/goji-release/dry-run-pi5/` (see G1). Still owed: three consecutive customer-lane updates in one run, and the power-cut tests.
3. ~~What did the 12/3 golden-image build find?~~ **Answered** (Claude review 12/10): first provision of a Pi 5 from the recipe, with `--keep-ssh`, not sealed (it is the dev unit). Findings went into #170 and `docs/IMAGE_DRY_RUN.md`, including one SD card read that returned bad data once. Re-provisioned 12/9 from `722e4f3`, again with SSH kept. No sealed image has ever been built.
4. ~~Bucket per-file cap, bundle size, and `Range` resume?~~ **Answered, closed** (Claude review 12/10): 50 MiB per-file cap, 21.0 MB bundle, downloads resume (see §3f).
5. ~~Are the deployed goji-cloud functions identical to `main`, in particular `ota-heartbeat` (deployed 10/31)?~~ **Answered** [verified (Engineer, 12/10)]: 38 deployed; 27 match, 2 differ only in comments, 9 are older (details in §3f). `ota-heartbeat` v3 behaves like `main`.
6. ~~Is `ota-check` called by anything still in the field?~~ **Answered** (Claude review 12/10): no format-1 device calls it, and no older device is in the field, so it's safe to delete. Deleting a deployed function is Patrick-only; it stays until he says so. No urgency.
7. ~~Does the computer demo's seed turn on any v1-inert UI?~~ **Answered** [verified (Engineer, 12/10)]: no, except the parent-message banner; the demo is also behind `main` on the Notebook merge (details in §3d).
8. ~~Is `gutenberg_preferred_texts` a view, a different schema, or gone?~~ **Answered** [verified (Engineer, 12/10)]: a security-invoker view in narrow-road-books `public` over `gutenberg_texts` (100 rows), read by Speed Read's `preferred_store.dart`.
9. ~~Store status?~~ **Answered** (Release, read-only ASC, 12/10 3:18 PM ET): Speed Read 1.0.3 is live on build 10. Goji Memory 1.0 is PREPARE_FOR_SUBMISSION with build 16 attached; the 11/11 review is UNRESOLVED_ISSUES, and the resubmit waits on Patrick's screen recording. Goji Games' App Store version is 1.0, PREPARE_FOR_SUBMISSION with no build attached; build 1 (0.1.0) is in internal TestFlight only.
10. ~~Is #206 meant to replace or sit under Designer's covers?~~ **Answered** (Patrick decided 12/10): Designer's gold-on-cloth covers; #206 keeps its animation, shows the gold image, and uses the cloth drawing as a fallback (see §3c).
11. Has the GitHub Actions budget been set ($10/month, stop at limit)? **Unknown.** Only Patrick can confirm it: a personal account has no budgets API. December so far: 3,429 gross minutes, 187 net minutes, $1.12 net [verified (Engineer, 12/10)].
12. ~~Which Claude sessions are active, and which PRs are theirs?~~ **Answered** (Claude review 12/10). On goji-computer: OTA/GTM (Claude), Notebook (#205), UI enhancement (#203, merged), Book tile design (#206 and the studios-site branch great-shannon). Not on goji-computer: webpage redesign, speed-read search (two sessions, one waiting on Patrick), learning paths audit, local UI testing (waiting on Patrick since 12/9), and one empty "GTM status" session.
