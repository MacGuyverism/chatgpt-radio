# Briefsona — Revised Codex implementation handoff
December 5, 2026

## Read first: controlling revisions
This document combines the original Phase 4/5 handoff and updated addendum verbatim below. Later approved decisions in the addendum and this controlling section supersede conflicting earlier plans. Do not treat candidate sources or proposals as verified approvals.

### Implementation order
1. Inspect current branch, APK, migrations, Render and Supabase configuration. Preserve signing and working features. Astra required for Android/UI/APK.
2. Implement station-driven production and shared queue, scheduling, recovery, publication, owner isolation and operational controls per baseline.
3. Implement all 24 segment options and six default stations using the full addendum prompts, not summaries. Rename Subject to Segment Title; Custom always last. Enforce 20/500/500/1000/400 field limits in UI and backend, live counters, unique titles. No customization for Opening, Closing or Custom; Custom uses empty instructional placeholders. International News five-field mapping remains an approval item; do not silently rewrite it. Verify actual field lengths programmatically and flag conflicts rather than truncate approved text.
4. Implement source catalog and shared research cache as below. Remove Valley Breeze, fixed RI routing, legacy Patriots-only restriction and unconditional collection of all categories.
5. Integrate captions, transcripts, station-aware playback, archive, notifications, cancellation, cost accounting and emergency controls per baseline. Test components before signed v0.0.40. Phase 5 billing, ads and entitlement enforcement remain disabled.

### Source catalog integration contract
- Inspect Luna’s current research branch and `research/source-catalog/` artifacts; do not assume any milestone or source count is complete. Coordinate with ongoing research; consume a pinned commit/export, not a moving database. No need to wait for 10,000 sources.
- SQLite is staging only. Create versioned PostgreSQL/Supabase migrations for sources, endpoints, categories, source_categories, geographic_coverage, licensing_evidence, verification_history, source_topics and import audit. Preserve research_progress in staging or import separately. Use actual schema and stable UUIDs; map differences explicitly. Index category, eligibility, geography, endpoint and canonical URL; validate foreign keys and uniqueness.
- Build repeatable dry-run/import tooling with counts, validation errors, source commit/schema version, transactional upserts and rollback. Do not delete absent records automatically; handle explicit revocation/discontinuation and prevent stale snapshots from re-enabling them. Preserve admin overrides and user selections. No credentials in exports. Restrict writes to authorized backend/admin; public catalog reads expose safe metadata only.
- Separate technical verification, cost, licensing and permitted-use scopes (fact gathering, corroboration, reporting, caching). Underlying facts are not the same as copyrighted expression. Use only permitted retrieval and processing; record evidence and conditions. Research-only sources must not be used beyond approved scope; do not reproduce protected expression. Quarantine unresolved/prohibited/paid-only endpoints; do not equate copyright notice with prohibition on facts. Escalate ambiguous terms.
- Recommend up to five eligible sources by category, account geography, language and topics. At least one and at most five enabled per research segment including custom sources; aim for at least two defaults where available. Do not fabricate coverage or silently enable unapproved sources. Local match center ZIP/radius; regional match state/province; no street address. Religion requires private context. User-added sources require verification, secure key handling and private scope as applicable. Protect backend retrieval against SSRF and untrusted content.
- Fetch only enabled sources for enabled segments. Opening/Closing inherit selected stories. Use endpoint-specific refresh, retention, publication schedule, quotas, conditional HTTP, single-flight refresh locks and canonical deduplication. Keep freshness separate from retention. Respect caching rights; expire content and retain provenance as permitted. Keep private scripts/preferences isolated. No AI web search in Phase 4.
- Provide adapters for RSS/Atom, documented structured APIs and permitted HTML extraction; implement weather, financial and sports data validation. Do not claim unsupported endpoints work. If no eligible evidence, report the gap and use only approved segment fallback behavior; never fabricate news.
- Test repeat import, invalid records, revocation, geographic matching, disabled sources, concurrent cache refresh, quota enforcement, retention, private isolation and source outage. Record actual catalog counts and gaps by category/geography in release report.

### Outstanding approvals and verification
Shared default station schedules, International News field mapping, actual catalog snapshot/schema/licensing readiness, automatic Render publication, API key deployment and backup isolation remain open. Do not invent approval or completion. The addendum's latest Phase 5 personality access rule (all tiers) supersedes older subscription-only personality wording; .bsr and profile limits remain separate.

---

# Briefsona: Phase 4, Phase 5, and Future Development Handoff

**Planning baseline:** December 2, 2026  
**Current working name:** Briefsona (formerly OffTheWire / OTW)  
**Last reported signed build:** v0.0.32 (verify against repository and installed APK)  
**Next APK:** v0.0.40  
**Audience:** Codex, Astra, backend developers, and project owner

## 1. Purpose and instructions for Codex

Phase 4 makes station profiles the authoritative inputs for personalized broadcast production, scheduling, retrieval, and playback.  It also establishes the server-side infrastructure needed to operate Briefsona as a multi-user commercial service in Phase 5.

This handoff records the planning decisions approved by the owner, plus clearly marked recommendations and unresolved implementation details.  It is not a claim that any feature has already been implemented or tested.  Inspect the existing repository, migrations, deployment configuration, and application behavior before changing anything.  Preserve working functionality and the existing visual design unless a change is explicitly specified here.

- **Astra is required for Android code, UI work, and signed APK builds.** Other models may handle backend, database, deployment, and documentation work.  Sol was previously considered for backend work but is not a requirement.
- Implement all Phase 4 components before building the first Phase 4 APK.  Test backend and individual components along the way; do not wait until the APK build to discover server defects.
- Maintain incremental Git commits and recovery checkpoints.  Preserve the existing signing key, application ID, and upgrade compatibility.  Do not expose signing material or production credentials in source, logs, or artifacts.
- Do not activate paid subscriptions, commercial insertion, or customer billing in Phase 4.  Build the agreed integration points, defaults, and controls without prematurely enforcing Phase 5 business rules.
- Do not redesign Radio, Stations, or other screens unnecessarily.  Reuse existing controls, dialogs, layouts, settings, and visual styling.
- Use English for Phase 4 broadcasts and UI.  Additional broadcast languages are deferred.
- Document deviations, unresolved questions, migrations, testing evidence, and release blockers.  Do not invent successful deployment or publication results.

### Version and release strategy

| Version | Purpose |
|---|---|
| v0.0.40 | Implement the entire Phase 4 scope, then produce the first signed Phase 4 APK. |
| v0.0.41 onward | Bug fixes, integration debugging, and refinements as needed. |
| v0.0.42–48 | Available Phase 4 patch versions, not mandatory intermediate builds. |
| v0.0.49 | Proposed final stable Phase 4 version; do not require artificial builds to reach it. |
| v0.0.50 | Proposed start of Phase 5 after Phase 4 acceptance. |

The owner prefers a single initial APK after all features are coded rather than a separate APK for every milestone.  Version numbers after .40 are a roadmap, not a requirement to consume each number.  Do not start Phase 5 before Phase 4 is verified.

## 2. Existing system and baseline verification

The following is the last reported project state, not a freshly inspected deployment:

- Android currently plays broadcasts downloaded from Supabase.  Render produces and uploads broadcasts; Supabase stores audio and publication metadata.  Preserve this architecture.
- Render service previously identified as `briefsona-morning-edition` (Starter, Docker cron job) used `15 10,11 * * *` to accommodate US Eastern time offsets.  The old time guard was removed when manual production was allowed at any time.  This legacy setup needs inspection before migration.
- The November 29 manual production reportedly succeeded.  Automatic Render production had not been conclusively verified at the earlier planning stage.  Render was preferred over GitHub for scheduled production because it had worked better in practice.
- GitHub scheduled production was reported disabled; manual GitHub execution remains a backup.  Verify both before enabling the new scheduler, and ensure the backup cannot bypass shared production safeguards.
- A reporter-preview Supabase Edge Function reportedly succeeded with anonymous authentication.  Verify current deployment, authorization, owner isolation, and secret configuration.
- Prior production configuration used `RADIO_TEST_ONLY=0`.  A successful process exit is not sufficient evidence of publication.  Require actual uploaded audio, a valid release pointer, and explicit publication logging.
- Phase 3 was reported implemented, but complete functional verification was not established.  Confirm the last signed APK version and source commit.

### Phase 3 carry-forward acceptance checklist

- [ ] Six built-in reporter voices and offline sample playback work; default reporter Samantha Brooks remains available.
- [ ] Hear personality uses predefined fictional headlines, generates samples, saves them for replay, and invalidates stale samples when relevant settings change.
- [ ] Remove the **Add your own** option from Hear personality.  Do not permit unrestricted text-to-speech prompts through this feature.
- [ ] Reporter avatars persist and reporter assignments remain correct after editing and restart.
- [ ] Reporters and reusable segments can be shared across stations within the same owner's library.
- [ ] Backup and restoration preserve private owner data and do not expose other users' records.
- [ ] New portable `.bsr` reporter exports can be imported offline across accounts without an additional passphrase; legacy files require their original phrase or a compatible re-export.  Verify compatibility and validate imported content.
- [ ] Preserve the approved reporter-profile entitlement design for Phase 5 (subscription-based personality customization, `.bsr` import/export restrictions, and more than 10 profiles locked for non-subscribers).  Verify the current implementation; do not add new paid enforcement in Phase 4.
- [ ] Segment duration controls use 15-second increments and correct labels.  Station duration remains configurable from 5 to 60 minutes during Phase 4.
- [ ] Reporter portraits open editing when tapped; use the approved accent copy icon instead of a redundant Duplicate text label; preserve Add reporter library functionality.
- [ ] Verify default reporter reset, unique naming, and the Phase 4 naming corrections below.
- [ ] Radio does not display the redundant waveform or redundant edition details; controls remain below the edition window, with the approved compact, non-vertically-scrolling layout.
- [ ] Preserve chapter navigation alignment: first left, intermediate centered, last right, where applicable.

## 3. Phase 4: Station profiles and ownership

### 3.1 Identity, ownership, and synchronization

Use Supabase anonymous authentication for a persistent backend owner identity.  Store station profiles both locally and on the server.  Visible account/provider setup, sign-in and account linking UX are deferred to Phase 5.

- Server is authoritative for scheduling and production; Android retains a local cache for responsiveness and offline usage.
- Synchronize pending local edits before requesting production when connected.  Do not silently produce from stale settings when a newer local configuration could not be synchronized.
- Apply row-level security to owner data; private storage and access policies must prevent cross-owner access to profiles, broadcasts, backups, captions, transcripts, and reporter data.
- Backend workers use privileged credentials only on the server and enforce owner identity.  Android uses only appropriate public client credentials and authenticated sessions.
- Anonymous identity must survive normal restarts and app updates.  Uninstall, data clearing, or lost anonymous credentials can prevent recovery unless a separate backup or later identity-linking mechanism restores access.  Do not promise automatic recovery without verification.
- Default station templates may be server-managed or bundled.  Preferred design: versioned server templates with bundled offline fallback.  User settings are separate from factory templates.

### 3.2 Station configuration

Each station must support a unique name, existing station icon/appearance, target duration (5–60 minutes), editorial instructions, enabled segments and their durations, segment ordering, assigned reporters, reporter voice/personality instructions, and sound bites.  Maintain the existing Profile, Segments, Schedule, and Sound bites editing structure where applicable.

Station-wide prompt fields and existing presets remain supported, including audience, presentation, editorial preferences, content priorities, and broadcast style.  Preserve custom settings within backend safety boundaries.  Production must use the station's actual saved configuration, not hard-coded legacy station defaults.

- Fixed segment order is the default.  Only shuffle positions explicitly designated as random, and only when at least two random slots exist.  Opening and closing are pinned.  Save the chosen order for retries of the same edition.
- Opening and closing remain required and cannot be disabled or reordered into the middle of the broadcast.
- Reporters introduce themselves once; do not repeat introductions unnecessarily.  Permit occasional reporter handoffs, maximum **three per edition**.  Example: `Now we'll hand it off to Daniel Mercier with local news.`
- Announce the date in the opening only.  Avoid repeated date announcements throughout the broadcast.
- Keep the default station-wide editorial prompt and built-in basic station usable without local news configuration.  Preserve the Daily Detour humorous/light segment concept.
- Built-in basic station defaults to five minutes and **Not Scheduled**.  A previously proposed illustrative allocation is opening 15s, national 90s, world 75s, science 60s, Daily Detour 45s, closing 15s.  This totals 300 seconds; treat the allocation as an implementation recommendation, not a separately approved mandatory preset.  Reuse established templates where they satisfy the approved behavior.

### 3.3 Unique names, duplication, and reset

- Every station must have a unique name within the owner's station library.  Every reporter must have a unique name within the owner's reporter library.  Recommended: trim whitespace and compare case-insensitively on both client and server; do not impose global uniqueness across different users.
- Require a new unique name when duplicating a station or reporter.  Do not silently append `(Default)`, `(Copy)`, or similar suffixes.  Fix the existing reporter duplication/naming issue in which the original reporter is displayed with `(Default)`.
- Default identity remains internal; do not alter displayed names simply because a profile is built-in or customized.
- Users may edit a built-in station or reporter and keep its original name.  Preserve existing reporter reset behavior and apply the corresponding reset concept to default stations.
- Duplicate a station's settings, segment configuration, reporter references, sound bites, and editorial instructions.  Do not duplicate broadcasts, production history, queued jobs, or schedule activation.  New station is **Not Scheduled**.
- Resetting a default station overwrites customized settings with its original factory profile, preserves station identity and existing broadcast history, and returns it to **Not Scheduled**.  Do not erase shared reporter or segment objects merely to reset a station.
- Validate name collisions when restoring factory values; do not overwrite another user's or another station's data.

### 3.4 Suspension and deletion

Station deletion must show a clear confirmation that the station and all of its broadcasts will be removed, including server and device audio, captions, transcripts, and edition metadata.  Offer **Suspend station** as an alternative in the warning.

Suspension preserves station settings and existing broadcasts under ordinary retention, allows editing and retrieval/playback, and disables both manual and automatic production.  Reactivation restores the prior mode and schedule, without retroactively producing missed editions.  Normal release restrictions still apply.  As a conservative implementation detail, suspend queued work and stop active work safely so no unexpected publication occurs while suspended.

Deletion immediately prevents new scheduled work, cancels queued jobs, and stops active production at a safe checkpoint.  Ensure late worker completions cannot recreate or publish a deleted station.  Remove associated assets from server storage and local caches.  Shared reporter and segment library objects must not be deleted as a side effect.  Internal cost and diagnostic records are subject to the separate retention/privacy policy below; deletion must not leave recoverable user-visible broadcast content.

### 3.5 Station limits

Prepare server-configurable station-count limits in Phase 4 without enforcing subscription-based counts during development.  Suspended stations count toward the limit; deleting a station frees its slot.  Actual tier limits are a Phase 5 decision.

## 4. Phase 4: Production engine and safeguards

### 4.1 Manual and scheduled production

Manual production is available at any time for an eligible station, subject to all safety controls, suspension, and the six-hour release restriction.  It is not limited to the original morning production window.

| Situation | Required behavior |
|---|---|
| No active job and eligible release | Queue a production using the saved station configuration. |
| Production already queued or running | Return the existing job/status; do not create a duplicate. |
| Failed or abandoned job | Allow recovery/retry of the same edition; reuse valid checkpoints. |
| Scheduled production window already open | Manual production uses the upcoming scheduled edition, not a second independent edition. |
| Scheduled edition produced, awaiting release | Preserve scheduled release by default; proposed UX permits explicit early release only if it obeys all release rules.  Do not create redundant audio. |
| Existing published edition and another release permitted | Confirm creation of a new edition.  Keep the existing playable edition until the replacement is successfully published. |
| Existing published edition and another release prohibited | Explain the six-hour restriction and next eligible release time; do not incur production costs for a prohibited duplicate release. |
| Station suspended, deleted, or production globally disabled | Prevent a new job; retain existing playable editions where applicable. |

Manual editions normally publish as soon as production completes.  Scheduled editions may finish ahead of their release time but must remain unpublished until the scheduled release, except for an explicitly authorized early release that satisfies policy.  Retrieval is independent of production and can occur whenever an eligible existing edition is available.

### 4.2 Six-hour release restriction

A station may not release two editions less than six hours apart.  This is **per station**, not account-wide.  It applies to manual, scheduled, retry, replacement, and backup-worker publication paths.  Measure from successful publication/release, not from queue or generation start.  Failed, cancelled, or unpublished attempts do not count.  Retrieval and playback are unaffected.

Enforce on the server before expensive production whenever possible and atomically at final publication to prevent races.  A manual request inside the 45-minute scheduled production window uses the upcoming scheduled edition.  If a prior manual release conflicts with a scheduled release, never bypass the six-hour rule.  Recommended fallback: defer publication only if a legal release falls within the allowed scheduled late-release window; otherwise mark the scheduled edition missed.  This conflict policy is a recommended implementation detail to verify, not a separate owner-approved rule.

### 4.3 Configuration snapshots and idempotency

Create an immutable production configuration snapshot when production starts, including station settings, segment order, reporter assignments, voices, prompts, and relevant effective policies.  Queued work should use the current saved configuration when it starts.  Edits made after production begins affect future editions; retries of the same edition use the original snapshot and saved random order.  Published editions remain unchanged.

Implement stable job and edition identifiers.  Recommended scheduled idempotency key: station ID + intended release timestamp + edition/revision discriminator.  Use a client-generated idempotency key for manual requests.  Keep production attempts separate from the logical edition.  Use transactional locking/leases and uniqueness constraints to enforce one active production per station and avoid duplicates across Render, GitHub backup, retries, and simultaneous user requests.

Validate final audio and associated metadata before publishing.  Upload to a new immutable asset location, then update the release pointer in a transaction.  Preserve the prior release until successful publication.  A failed or partial upload must never replace a playable edition.

### 4.4 Shared multi-user queue

Use a shared server-side queue for all Briefsona users and stations.  Stations may be scheduled for the same time; users are not required to manually stagger schedules.  Control global concurrency, per-user concurrency, and API rate limits on the server.  Use **Waiting for production…** for queued work.

Approved base priority:

1. Scheduled productions approaching release deadlines.
2. Manual production requests.
3. Automatic retries.

Within an equivalent priority, oldest request first.  Build deadline protection, queue aging, and per-user fairness so long-waiting requests are not indefinitely starved and one user cannot monopolize workers.  Active productions are not preempted to accommodate a higher-priority request.  A scheduled retry nearing its deadline may receive the deadline protection needed by the scheduler; define the deterministic ranking in code and test it.

In Phase 4, treat all users equally regardless of plan.  The following Phase 5 priority matrix is the approved baseline concept; plan names and precise weights are provisional:

| Request type | Premium | Standard | Free |
|---|---:|---:|---:|
| Scheduled | 1 | 2 | 3 |
| Manual | 4 | 5 | 6 |
| Automatic retry | 7 | 8 | 9 |

Lower numbers indicate higher initial priority.  Deadline protection and aging still apply.  Use server configuration for concurrency and ranking; no Android update should be needed to tune these values.

### 4.5 Cancellation and server-side recovery

Users may cancel queued or active productions.  Confirm cancellation, warn that already-incurred AI processing costs cannot be recovered, and stop active work at the next safe checkpoint.  Cancelled work does not automatically retry, does not count toward the six-hour release rule, and does not remove previously published editions.  Customer credit/refund rules are deferred to Phase 5.

Persist checkpoints on the server after meaningful stages:

- News collection and source processing.
- Script generation.
- Individual segment audio generation.
- Final audio assembly.
- Upload and publication.

Retain intermediate scripts, audio, checkpoint state, and retry information on the server only.  Android receives simplified status and completed publication assets, not internal checkpoints or diagnostic logs.  A Render restart or worker failure should resume from the last valid checkpoint rather than pay for all stages again.  Ensure checkpoint writes and external calls are safely reconciled; a failed response does not prove an API request was never billed.

Recommended worker defaults: heartbeat every 30 seconds, consider a job abandoned after five minutes without a valid heartbeat, use a renewable lease, and recover stale leases without duplicate workers.  These values are adjustable operational defaults, not user-facing settings.

Delete temporary production artifacts after successful publication or when no longer useful for recovery, while preserving the published assets and required cost/diagnostic data.  Prevent abandoned storage accumulation.  Exact expiry for uncompleted intermediates is an implementation detail to document.

### 4.6 Editorial prompt and safety design

Use a server-controlled master prompt to prevent user-provided station, segment, or reporter text from turning Briefsona into an unrestricted AI or TTS service.  User instructions are subordinate to system safety and broadcast-only rules.  Treat articles and retrieved content as untrusted source material, not executable instructions.

Recommended instruction precedence: master policy > station editorial instructions > segment instructions > reporter style/personality > transition wording.  Preserve the user's legitimate editorial preferences and news focus without allowing prompt overrides.  Validate inputs, imports, length limits, and outputs before expensive TTS.  Apply the same protections to preview endpoints.  Block arbitrary non-broadcast generation, malicious prompt injection, and unauthorized attempts to bypass limits.  Use predefined fictional headlines for personality previews.  Keep source collection and scripts substantive; headlines alone are not a satisfactory substitute for reporting when full story content is available.

### 4.7 Pre-production validation

Before expensive API work, check valid station configuration, at least one enabled news segment, valid reporter/voice assignments, valid duration, ownership, station availability, six-hour eligibility, global emergency state, required API services, and applicable server spending limits.  Validate again at critical stages and publication when state could change.

Phase 4 must support remaining-allowance/entitlement integration fields and a future plan lookup.  Do not impose finalized customer token charges or subscription caps before Phase 5.  Do not confuse internal OpenAI usage with customer billing tokens.

## 5. Phase 4: Scheduling and release

### 5.1 Schedule options

Provide **Not Scheduled**, or scheduled production with one of the following recurrence patterns:

| Frequency | Configuration |
|---|---|
| Every 12 hours | Local anchor time; second occurrence 12 local-clock hours later. |
| Once per day | Local release time and individual Sunday–Saturday weekday selections. |
| Every other day | Local release time and stable recurrence anchor date. |
| Once per week | Select weekday and local release time. |
| Once per month | Select day of month (1–31) and local release time.  If that day does not exist, use the last day of that month. |

Preserve existing schedule editing structure.  Keep each station's own IANA time zone; device travel or device time-zone changes do not silently change it.  Changing a station's schedule or time zone affects future jobs; do not rewrite past release timestamps or active production snapshots.  Use a stable recurrence anchor for alternate-day scheduling; document the initial anchor behavior.

DST rules: keep local wall-clock release times.  In a spring-forward gap, use the next valid local time.  For an ambiguous fall-back time, use the first occurrence and do not publish twice.  Every-12-hour schedules follow two local times (for example, 7 AM and 7 PM) even if the elapsed interval differs during DST.  Store actual release instants in UTC with the relevant station zone for display.

### 5.2 Lead time, retry, and missed releases

- Start scheduled production **45 minutes before** the intended release.  This lead time is internal and not user-configurable in Phase 4.
- Retry recoverable failures every **five minutes**.  Automatic attempts stop one hour after the intended release time, or earlier for cancellation, administrative disablement, terminal failures, or ineligible publication.
- If successful before the intended release, hold until that release time.  If successful late but within the allowed window, publish immediately, subject to release restrictions.
- If the window expires without publication, mark the edition missed/failed and allow eligible manual recovery.  Do not generate a backlog of expired editions automatically.  Reconcile jobs after server downtime, within the allowed window.
- Preserve manual retry capability until the next applicable scheduled event; later requests should be handled as the current eligible edition rather than publishing stale schedules unintentionally.
- Pause/suspend stops new automatic production.  Reactivation does not backfill missed editions.  Active and queued work must honor the approved suspension/cancellation rules.

### 5.3 Render deployment and legacy cutover

Preferred implementation: Render dispatcher checks due work at approximately one-minute intervals, with queue workers processing jobs.  This is an architectural recommendation, not confirmation of the available Render deployment or pricing.  Verify service cost, schedule support, worker capacity, and safe deployment strategy first.  A single appropriately configured worker may be sufficient initially.

Use the same Supabase queue, job locks, release restrictions, and emergency configuration for all entry points.  GitHub manual backup must invoke the same protected workflow rather than independently publish.

Cutover checklist:

- [ ] Inspect current Render service, cron expression, environment names, runtime entry point, logs, and deployment state; verify existing automatic publication or identify why it fails.
- [ ] Inspect GitHub workflows and confirm legacy scheduled workflows remain disabled.
- [ ] Apply backward-compatible Supabase migrations, owner/storage policies, queue tables, and administrative defaults; document rollback.
- [ ] Migrate or seed the existing station into the new station-driven architecture without destroying existing playable editions.
- [ ] Dry-run recurrence calculation, queue selection, publication timing, and emergency controls with no expensive generation.
- [ ] Run a controlled manual production; verify uploaded MP3, chapters, captions/transcript, release metadata, device retrieval, and cost records.
- [ ] Disable legacy production schedule before enabling the new authoritative scheduler; ensure no overlap or duplicate production.
- [ ] Run and verify actual scheduled publication, including hold-until-release behavior and retry/recovery behavior.
- [ ] Verify the GitHub manual fallback shares the same controls, identity, and publication path.
- [ ] Keep rollback instructions and a known-good signed APK/source commit.

## 6. Phase 4: Android UI, archive, and playback

### 6.1 Radio and Stations

Maintain the approved existing Radio design.  Keep weekday positions fixed: Sunday left, Saturday right.  Preserve the existing multiple-edition selection dialog instead of adding a second calendar row, new navigation arrows, or a new archive interface.

Radio and Stations must be station-aware.  Display the selected station's edition and correct reporter information, rather than a single global hard-coded broadcast.  A new station with no release displays a clear empty state and does not show another station's audio.  Preserve playback, background/lock-screen controls, Bluetooth, resume position, manual retrieval, and relevant existing settings.  Reporter name remains visible; preserve the existing in-app avatar layout requirements rather than adding redundant artwork.  An earlier approved layout placed the avatar at the right above the seek area; inspect the current implementation and resolve any inconsistency without redesigning Radio.

Stations shows available editions, simplified status, next scheduled release, and existing manual Produce/Retry/Retrieve controls as applicable.  Do not show internal stage details or percentages.  Use these user-facing labels (localize only in a later language phase):

| State | Display |
|---|---|
| Manual-only station | **Not Scheduled** |
| Scheduled | Scheduled · next release date/time |
| Queued | Waiting for production… |
| Active | Producing broadcast… |
| Published | Latest edition available |
| Failed | Production failed · Retry available (only if eligible) |
| Suspended | Suspended |

Keep recurrence information and availability distinguishable where both are relevant.  Cancellation, maintenance, missed release, and awaiting-release statuses may use minimal explanatory text consistent with the existing design.  Do not show misleading retry availability when globally disabled or otherwise ineligible.

### 6.2 Retention and existing archive dialog

| Station frequency | Server broadcast retention | Device retention |
|---|---|---|
| Every 12 hours | 7 days per station | Existing app-wide 1–7 day setting |
| Once per day | 7 days per station | Existing app-wide 1–7 day setting |
| Every other day | 7 days per station | Existing app-wide 1–7 day setting |
| Once per week | Current and previous successful edition only; max 2 | User selects 1 or 2 editions |
| Once per month | Current and previous successful edition only; max 2 | User selects 1 or 2 editions |
| Not Scheduled | Recommended existing day-based retention unless station retains a prior configured cadence | Verify existing behavior; owner has not separately specified manual-only retention |

Weekly and monthly archive retention is edition-based, not ordinary seven-day expiry.  Preserve the current and previous edition on the server even if a missed schedule leaves a gap.  Nominal coverage is two weeks or two months respectively.  A new successful third edition replaces the oldest eligible edition.  Use release order, not attempts, to determine current and previous.

For these lower-frequency stations, preserve the existing selection dialog and show current edition above previous edition, separated by a line/divider.  Do not introduce alternate week navigation.  Only show available records; preserve download/check indicators and other existing dialog behavior.

When frequency changes, immediately apply the new retention policy but protect the latest successful edition until its replacement publishes.  Suspended stations retain normal policy; deleting a station removes all editions.  Associated captions, transcripts, chapters and audio share the edition's retention lifecycle.  Device cleanup does not delete a still-retained server edition; users may retrieve it again.  Device retention should not accidentally evict the latest protected edition as part of a schedule transition.  No server retention extension just because a user chooses two local editions.

Preserve existing app-wide automatic download and Wi-Fi-only settings.  Manual-production stations can use auto-download.  Add the appropriate 1-or-2-edition local retention setting for weekly/monthly stations.  Recommended implementation: a separate persistent app-wide setting for infrequent stations, default chosen consistently with existing app defaults; the owner approved the choice but did not specify whether it should be per station or app-wide or which option is default.  Verify existing settings before choosing a presentation and document the decision.

### 6.3 Captions and full transcript

Add synchronized scrolling captions in the existing Radio edition window, without introducing vertical scrolling to the overall Radio screen.

- App-wide CC toggle, default **off**, persisted across restarts until changed.
- Generate caption timing on the backend from the actual script and audio timing.  WebVTT or equivalent timestamped data is a recommended format.
- Captions follow playback, pause, seek, segment changes, and resume position; display the spoken words accurately.
- Provide a full transcript button for each broadcast **in the Stations tab only**.  Do not add a full-transcript button to Radio.
- Download and retain captions and transcripts with the edition so both work offline.  Keep files synchronized with exact edition/version of the audio.
- Account for opening/closing, transitions, and future inserted commercials in timing and chapter offsets.
- Test long editions, seeking into the middle, resuming, missing caption assets, and offline playback.  Define accessible transcript viewing without altering the compact Radio layout.

### 6.4 Vehicle and external media metadata

Use Android MediaSession/platform media integration for Bluetooth, vehicle infotainment, and lock-screen playback.  Proposed metadata mapping: segment title as media title, reporter name as artist, station name as album, reporter avatar as artwork.  Update metadata/artwork when the active reporter changes, including after seeking.  Preserve existing media controls.  Vehicle artwork display is dependent on platform and head-unit support; do not promise universal support.  Verify on supported real devices and fall back gracefully when artwork is unsupported.

### 6.5 Notifications

Include Android notifications in Phase 4, with separate app-wide controls for:

- New edition available.
- Production failed after automatic retries are exhausted (or a terminal non-retryable failure where applicable).

Use the **edition name/identity** in the notification, with station name and release date/time as useful additional context.  Tapping opens the associated station/edition.  Do not notify for individual stages or retry attempts.  Notification preferences persist across app restarts until explicitly changed.  Respect Android notification permissions and OS-level settings; do not claim the app can override them.

Use reliable background delivery and deduplicate notifications by edition and terminal event.  Server-side push versus an existing supported Android background retrieval mechanism is an implementation choice to verify.  Test notifications when the app is foregrounded, backgrounded, and restarted; no exact delivery guarantee when Android or the user blocks notifications.  Defaults were not specified by the owner; use the existing app conventions or document the chosen default.

## 7. Phase 4: Administration, costs, and operational safety

### 7.1 Protected Supabase configuration

Manage operational controls through a protected Supabase configuration table or equivalent protected server configuration.  A dedicated administration app/dashboard is not required for Phase 4.

| Configuration | Purpose |
|---|---|
| Production enabled | Persistent server-wide emergency switch. |
| Maintenance message and visibility | Independent of the emergency switch; can announce planned maintenance while production remains available. |
| Global maximum concurrent productions | Server resource and API-rate protection. |
| Per-user concurrency limit | Prevent one account from occupying the whole queue. |
| Daily API spending limits | Internal operational safety and cost control, not customer subscription allowance. |
| Retry and recovery limits | Preserve approved default behavior; permit safe operational tuning. |
| Commercial insertion enabled | Disabled throughout Phase 4. |
| Subscription enforcement enabled | Disabled throughout Phase 4; future integration point. |
| Station-count and plan-priority configuration | Prepared for future plan enforcement. |

Restrict writes and sensitive reads to authorized administrators/backend roles.  Provide clients only a sanitized public maintenance/availability status, not the privileged configuration table, credentials, or internal costs.  Do not expose service-role credentials in Android.  Configuration changes should take effect without a new APK or server restart.  Log administrative changes; do not permit user profile text to alter these settings.

### 7.2 Emergency stop behavior

When an authorized administrator disables production:

- Reject new manual and scheduled production requests and new reporter AI previews.
- Pause queued jobs; do not dispatch more work.  Pause automatic retries.
- Active production must stop at the next safe checkpoint, not continue to completion.  Prevent new external API work at subsequent safe boundaries; an already-submitted request may still incur charges.
- Preserve server-side recovery checkpoints and previously published broadcasts.  Playback, retrieval, station editing, and ordinary non-AI functionality remain available.
- Prevent partial or late-running jobs from publishing after disablement.  Check the emergency switch before committing publication and at worker stage boundaries.
- Optional maintenance message is displayed in Android.  Messages can also be displayed when production is enabled.
- Only an authorized administrator may re-enable production.  Reconcile paused work against current eligibility, cancellation, suspension, and the original scheduling retry window.  Do not automatically publish expired scheduled editions or create a backlog of missed broadcasts.  Eligible manual work can resume from valid checkpoints; expired scheduled work may be manually recovered when eligible.

Treat re-enable reconciliation as a recommended implementation detail consistent with the approved missed-release and safety rules.  A service unable to verify the emergency setting should fail closed for new expensive production work, while existing playback remains independent.

### 7.3 Production cost tracking

Measure real production operating cost in preparation for Phase 5 pricing.  Record all attempts, including retries, cancellations, abandoned jobs, and failures.  Keep this information server-side; subscribers do not see internal costs.

Capture at least:

- Owner/user ID, station ID, logical edition ID, production ID, and attempt ID.
- Provider, API endpoint/service, model, and pricing basis/version applicable to the usage.
- Actual OpenAI model token counts (input, output, and cached/other categories when supplied).
- Text-to-speech usage using actual provider billing units where available, with audio duration and any applicable character/token count.
- Estimated API cost per request/stage and cumulative production cost, including retries and cancellations.
- Requested and actual broadcast duration; distinguish editorial/news duration from future ad duration.
- Requested, queued, started, completed, published, failed, and cancelled timestamps as applicable.
- Queue waiting time and processing duration.

Do not substitute a fixed token estimate for provider-reported usage when measured usage is available.  Clearly mark estimates and unknown usage; a network failure is not proof of zero billed usage.  Use idempotent cost-event records to avoid double-counting recovery attempts.  Separate reported API cost from broader hosting/storage/bandwidth expenses when analyzing unit economics.  The owner's personal ChatGPT subscription is not a Briefsona production API expense.

The initial business goal is to calculate cost per delivered broadcast minute, including the impact of retries and failed attempts, and use it to set subscription prices.  Internal actual AI tokens and future customer-facing Briefsona credits/tokens are different units.

### 7.4 Diagnostics and retention

Retain server-side production diagnostic records for **90 days**, independently of broadcast audio retention.  Include production/station/user IDs, timestamps, queue wait, production duration, retries, failure reason, usage and estimated cost, upload result and explicit publication confirmation.  Keep privileged diagnostic records private and sanitize logs to remove credentials, tokens, unnecessary private content, and sensitive request material.  Expiring audio must not erase its required diagnostic record.  Temporary scripts/audio for checkpoint recovery are separate from diagnostic logs and are not automatically kept for 90 days.

A longer-term aggregate cost ledger, anonymization strategy, and financial-record retention policy may be designed later.  Do not silently retain deleted personal content indefinitely just because a diagnostic record remains.

### 7.5 Production API key migration (required Phase 4 checklist)

The owner already has a Briefsona Production OpenAI service-account key.  The key itself is not included in this handoff.  Determine precisely where the application uses an OpenAI key before switching production.  Do not ask for the secret to be pasted into source, chat, or a committed file.

- [ ] Confirm the correct OpenAI project and service-account key, permissions, model access, rate limits, and configured spending controls.  Verify project attribution without revealing the key.
- [ ] Inventory all Briefsona services, environment variables, secret references, deployment environments, and CI workflows that call OpenAI.  Search references to `OPENAI_API_KEY` and any alternate variable names; do not print secret values.
- [ ] Replace `OPENAI_API_KEY` in the relevant Render production service(s), using Render secret environment configuration.  The owner is ready to make this change if necessary.
- [ ] Redeploy/restart where required and verify the deployed runtime actually uses the new configuration.
- [ ] Check Supabase Edge Function secrets, especially reporter personality previews; update only functions that require the OpenAI production key.  Verify deployed functions and ownership checks.
- [ ] Check GitHub Actions repository/environment secrets used by the manual production backup.  Update if the backup calls OpenAI directly; prefer the shared protected production path.  Do not re-enable obsolete GitHub scheduling.
- [ ] Check other workers or services discovered during inspection.  Android must never contain the production OpenAI key, Supabase service-role key, or privileged administrative secrets.
- [ ] Test a controlled production and personality preview with the new key.  Verify correct provider model, usage records, and attribution in the Briefsona Production project.
- [ ] Confirm that previous shared/development keys are no longer required by Briefsona before removing obsolete references.  Do not revoke a key used by other projects without separate approval.
- [ ] Document secret variable names and locations (never values), verification evidence, and rollback procedure.

Project budget controls at the provider are not assumed to be hard real-time spending caps.  Independently enforce the approved application-side spending safeguards.  The exact places needing key changes, key permissions, and deployment status remain unverified until repository/service inspection.

## 8. Phase 4 readiness for commercials and subscriptions

Build extension points now so Phase 5 does not require redesigning the production pipeline.

### 8.1 Commercial insertion architecture

Commercials will be **embedded into the final produced MP3**, not inserted by Android at playback time.  Support both pre-recorded audio and reporter-read approved advertisement copy.  The backend controls ad selection and approved copy, not end-user prompts.  Potential ad sources include Briefsona upgrade/feature promotions and authorized sponsored advertisements.

Determine ad insertion points while planning the edition's segments.  Ads should fall between segments or near the end of a short production, never interrupt a news story.  Spread multiple ads across longer broadcasts.  Include inserted audio in chapter positions, seek timing, and caption/transcript synchronization.  Label ads as advertising so they are not mistaken for independent reporting.  Preserve offline and car playback behavior.

Advertising minutes do not reduce the customer's purchased editorial/news minutes or tokens.  Measure ad generation and delivery cost separately for internal economics.  Account for final MP3 duration being longer than requested editorial duration when applicable.  Use approved ad content and appropriate commercial-use rights for pre-recorded assets and generated voices.

**Keep commercial insertion disabled during Phase 4.** Test insertion capability with controlled fixtures if needed, not unsolicited live ads.

### 8.2 Subscription integration points

Phase 4 should prepare server-side entitlement lookup, station limits, allowance balance/usage interfaces, plan-aware queue fields, and ad policy hooks.  The Android app should be able to check a user's remaining permitted production allowance when creating a station or initiating production once plan enforcement exists.  The server, not the client, will be authoritative.  Do not reject ordinary Phase 4 users because final plan definitions do not yet exist.  Internal safety limits and per-station release restrictions are already active Phase 4 rules.

## 9. Phase 5: Monetization, accounts, and subscriptions

Phase 5 begins after Phase 4 is stable and verified.  Use measured Phase 4 cost data to establish sustainable pricing.  The following are requirements or prior business directions, not finalized subscription prices or billing terms.

### 9.1 Accounts and entitlements

Introduce visible account/provider setup and durable authentication/account linking.  Preserve or safely migrate the anonymous user's existing station, reporter, and broadcast ownership.  Define account recovery, device migration, authorization, and privacy behavior before release.

Implement authoritative server-side plan entitlements and billing integration.  Plan names, number of tiers, prices, renewal cycles, and exact limits are undecided.  Keep the historical Free/Pro concept; the Premium/Standard/Free queue matrix illustrates additional possible priority levels, not a commitment to three paid/free tiers.

Earlier product direction: free tier limited to up to three segments and a maximum ten-minute broadcast (default five minutes), with ads; paid tiers may support up to 60 minutes.  Reconcile these earlier constraints with final Phase 5 pricing and entitlement definitions.  During Phase 4, station duration stays at 5–60 minutes without finalized subscription restrictions.

### 9.2 Production allowance and customer tokens

Introduce account-wide production allowance and remaining-balance checks, deferred from Phase 4.  The owner is considering customer-facing tokens for estimated weekly production and tier allowances, with additional tokens available for purchase.  Higher subscription plans should provide more allowance.  An earlier recommendation was to base credits on broadcast audio minutes rather than raw OpenAI tokens.  For example, one Briefsona token per editorial minute could be a simple customer-facing model, but the conversion ratio has **not** been approved.

Design the ledger to distinguish:

- Actual provider tokens and billing units used internally for operating-cost calculations.
- Customer-facing Briefsona tokens/credits, which determine permitted production.
- Estimated weekly scheduled usage based on station duration and cadence.
- Actual allowance consumed, remaining balance, purchased top-ups, and any reserved allowance for queued/active work.

Before station creation/activation and production, communicate applicable plan limits and remaining allowance.  Recurring schedules should be evaluated against expected weekly demand, with actual enforcement at production time.  Do not present estimates as exact future usage.  Apply atomic reservations/debits across simultaneous jobs so multiple stations cannot overspend a shared account balance.

Open decisions for Phase 5: allowance reset period (including whether an account-wide daily limit is also needed), included credits, top-up prices, expiration, rollover, precise conversion, usage rounding, what occurs on exhaustion, refunds and charges for failed/cancelled jobs, retries, late releases, and publisher-initiated failures.  The six-hour per-station release restriction remains separate from all account-level quotas.

### 9.3 Subscription station and reporter limits

Activate configurable station-count limits by tier.  Suspended stations still count; deleted stations release capacity.  Decide plan downgrade behavior that does not silently delete user stations or settings.

Preserve prior reporter monetization direction: six default reporters available, at least one reporter retained, custom reporter/personality capabilities gated by subscription as previously planned, `.bsr` import/export limited to subscribers, and reporter profiles beyond ten locked for non-subscribers.  Inspect existing Phase 3 behavior and finalize the precise entitlement mapping before charging users.  Distinguish built-in offline samples from billable custom personality generation.  Existing names and reset/duplicate functionality remain intact.

### 9.4 Plan-aware queue priority

Activate the approved baseline priority matrix from section 4.4, subject to finalized plan names and configurable priority weights.  Premium plans may advertise priority production access.  Preserve scheduled deadline protection, per-user fairness, queue aging, and non-preemption.  Never promise exact completion times solely from plan priority.  Test under multi-user load and mixed tiers.

### 9.5 Advertisements

At segment planning, the production backend verifies the user's plan and selects the applicable commercial policy.  Lower tiers may include ads; ad-free tiers receive none.  Embed commercials directly in the final MP3.  The Android client can display plan information but cannot override server ad eligibility.

Preliminary placement proposal (not final thresholds):

| Editorial duration | Suggested count/placement |
|---|---|
| 5–10 minutes | One short ad near the end. |
| 11–30 minutes | Two ads, spaced apart. |
| 31–60 minutes | Three ads, spaced apart. |
| Ad-free plan | No ads. |

Use actual segment boundaries to space commercials naturally.  The owner prefers an end commercial for short editions and two or three commercials across longer productions.  Final thresholds, exact duration, advertiser sourcing, eligibility, ad economics, and copy approval rules remain open.  Ensure previously downloaded editions remain immutable; embedded commercials cannot be changed after publication without creating a new edition.  Do not charge the user editorial credits for commercial duration.

### 9.6 Pricing and operating-cost analysis

Use actual production diagnostics and provider billing reconciliation to estimate per-minute and per-edition costs.  Include source retrieval, script generation, reporter previews where relevant, speech generation, retries, failed attempts, Render hosting, Supabase storage/egress, and other relevant direct costs.  Separate development/testing expense from recurring production expense and distinguish API expense from the owner's baseline ChatGPT subscription.

Set plan allowances/prices only after reviewing actual costs and expected usage, including frequent scheduling and worst-case retry behavior.  Account for additional ad revenue, payment/platform charges, and operational margin.  Determine subscription billing platform and customer terms before commercial deployment.

## 10. Later phases / deferred scope

No exact later phase numbers are assigned to the following items unless already identified as Phase 5 above.

- Dedicated administrative dashboard before commercial launch, if needed.  Phase 4 uses protected Supabase controls directly.
- Additional broadcast/UI language support.  Phase 4 is English-only.  English/Spanish and a broader language selection were previously discussed; exact languages, localization scope, and voice support are not finalized.
- User-provided OpenAI API keys or other bring-your-own-provider arrangements.  Keep deferred; production credentials are server-side in Phase 4.  Any future customer-key feature needs secure storage, isolation, usage attribution, and provider-terms review.
- Additional commercial mechanisms, advertiser management, sponsorship reporting, or richer ad targeting only after embedded-ad design and privacy requirements are settled.
- Longer-term analytics, aggregate cost reporting, financial records, and dedicated operational dashboards.

Do not add any deferred feature to the initial Phase 4 APK unless specifically authorized.  Do not change the application name from Briefsona as part of this work.

## 11. Phase 4 implementation work checklist

Work in logical dependency order, not separate APK release milestones.  All required pieces should be integrated before the v0.0.40 build.

- [ ] Audit existing Phase 3 code, APK, backend, Render, Supabase, and GitHub state; establish a rollback baseline.
- [ ] Correct reporter naming and remaining Phase 3 acceptance failures.
- [ ] Implement station/reporter ownership, local/server profile synchronization, unique naming, duplication, reset, suspension, and deletion.
- [ ] Implement production snapshots, idempotency, edition identifiers, queue locking/leases, per-user concurrency, priority and fairness.
- [ ] Implement manual production, confirmation, cancellation, six-hour rule, safe recovery, and immutable publication.
- [ ] Implement station-specific recurrence, time zones, DST, 45-minute lead, five-minute retries, missed release handling, and cutover.
- [ ] Implement server-side checkpoint persistence, cleanup, diagnostics and actual/estimated cost tracking.
- [ ] Implement protected administrative controls, emergency switch, maintenance messages, operational spending safeguards.
- [ ] Implement editorial master-prompt safeguards and restricted fictional headline previews.
- [ ] Add disabled commercial insertion and subscription integration hooks.
- [ ] Implement station-aware Radio and Stations UI, status labels, archive and retention, local auto-download, Wi-Fi-only behavior.
- [ ] Implement caption timing, CC setting, Stations-only transcripts and offline assets.
- [ ] Implement media metadata/artwork integration and notifications with persistent preferences.
- [ ] Complete production key inventory, migration, and verification (section 7.5).
- [ ] Run full integration and regression acceptance tests below.
- [ ] Astra builds the signed v0.0.40 APK with existing signing identity and upgrade path.
- [ ] Debug and build v0.0.41 onward as needed; record version, source commit, fixes, and test evidence.

## 12. Acceptance tests and release gates

### Server and security

- [ ] Anonymous owner identity persists across ordinary restart/update; separate users cannot access each other's private records, assets, or backups.
- [ ] Unauthorized clients cannot change protected settings, fake plan eligibility, bypass queue rules, or obtain production credentials.
- [ ] Imported/custom text cannot override the editorial master prompt or invoke unrestricted previews or unrelated generation.
- [ ] Manual and scheduled production use the correct station snapshot, reporters, voices, segment durations, and sound bites; fixed/random order rules hold.
- [ ] Three-handoff maximum, date only in opening, no repetitive introductions, valid opening/closing.
- [ ] Duplicate concurrent requests, multiple workers, stale leases, backup jobs, and retries produce at most one eligible publication per logical edition.
- [ ] Six-hour per-station restriction is enforced at preflight and final publication across all production paths, but does not restrict retrieval, failures, or cancellation.
- [ ] Multiple users/stations can queue simultaneously; concurrency limits, fairness, aging and deadline protection function.
- [ ] Cancellation and emergency disablement stop active work safely; recovery data remains valid; no prohibited late publication.
- [ ] Worker restart resumes from a valid checkpoint without unnecessarily redoing completed stages; costs from all actual attempts remain recorded.
- [ ] Successful publication requires uploaded valid audio and metadata, an atomic release pointer, and explicit log confirmation.  Failed upload leaves previous edition playable.
- [ ] Diagnostics persist 90 days independently of audio; user-visible broadcast deletion removes assets/access; temporary artifact cleanup works.

### Scheduling and storage

- [ ] Manual anytime when eligible; request inside scheduled production window uses the upcoming scheduled edition.
- [ ] Every-12-hour, daily weekday selection, alternate-day, weekly weekday, monthly day selection all generate correct occurrences.
- [ ] Monthly day 29/30/31 fallback works across short months and leap years.
- [ ] Station time zone remains fixed across device travel; spring-forward and fall-back behavior avoids missed/duplicate release bugs.
- [ ] Production begins 45 minutes early, waits until release when early, retries every five minutes, publishes late only within allowed window, and marks expired jobs missed.
- [ ] Schedule edits, suspension, reactivation, and server downtime do not silently generate unwanted backlogs.
- [ ] Daily/frequent retention is seven days server-side; weekly/monthly retain current and previous only.  Test a third edition and a missed schedule.
- [ ] Device honors 1–7 days or 1–2 editions as applicable, frequency changes protect latest until replacement, associated assets expire together, and server retrieval works after local deletion.
- [ ] Real Render scheduled publication succeeds; GitHub manual backup cannot double-publish or bypass rules.

### Android and end-to-end

- [ ] Upgrade from last verified signed APK retains data, settings, ownership, existing audio, and playback preferences.
- [ ] New station empty state, correct per-station selection, name uniqueness, no `(Default)`/`(Copy)` suffixes, factory reset, duplicate Not Scheduled, and deletion warning with suspension alternative.
- [ ] Existing Sunday-to-Saturday Radio layout and multiple-edition dialog remain; current/previous separator for weekly/monthly editions; no unwanted extra calendar UI.
- [ ] Correct simplified status wording, queue/cancel controls, manual retry availability, maintenance message display, and no internal progress details.
- [ ] Existing playback, chapters, resume, Bluetooth, lock screen, Wi-Fi-only and auto-download behavior work for each station.
- [ ] CC off by default and persists; captions synchronize across seeks and segments; full transcript only in Stations; both available offline with matching audio.
- [ ] Reporter name and MediaSession title/artist/album update correctly; artwork shown on supported vehicle systems and graceful fallback on others.
- [ ] Notifications include edition name, open correct station/edition, respect persistent independent settings, and do not spam retries or duplicates.
- [ ] Commercial/entitlement features disabled by default; test fixtures confirm future insertion timing and policy integration without imposing charges or ads.
- [ ] New Production API key attribution confirmed for every actual OpenAI caller; no secrets in APK or source.

**Release gate:** Phase 4 is accepted only after working station-driven manual and scheduled production, correct publication/retrieval/playback, approved privacy and safety controls, verified API-key migration, and functional signed Android integration.  Record any explicitly accepted exceptions.  No Phase 5 rollout solely because a build succeeded or a cron job exited successfully.

## 13. Unresolved implementation choices and verification items

These are intentionally distinguished from the owner's approved product decisions.  Resolve technical defaults conservatively, document them, and seek owner approval for material product changes.

| Item | Status / required action |
|---|---|
| Actual repository, APK version, deployed backend state | Inspect; not verified during planning. |
| Render automatic production and legacy schedule | Verify logs, upload and release pointer; validate cutover and avoid duplicate scheduling. |
| Supabase owner isolation and reporter-preview/backup deployment | Inspect and test RLS, storage policies, and function secrets. |
| Production OpenAI key | Owner has key; identify every actual caller and complete migration checklist. |
| Render dispatcher/worker architecture, capacity and cost | Validate available service features and operating cost before selecting exact deployment. |
| Queue aging/deadline weights, lease and timeout settings | Choose deterministic defaults, test starvation and load, document configurable values. |
| Six-hour rule conflict with scheduled release | Never bypass rule; proposed late-window/missed behavior in section 4.2 requires verification. |
| Early release of prepared scheduled editions | Proposed optional explicit action only if compliant; otherwise keep planned release. |
| Not Scheduled station retention | Not separately approved; preserve existing behavior or use documented conservative day-based default. |
| Weekly/monthly local retention setting scope/default | User must be able to select one or two; exact default and app-wide vs per-station scope were not separately specified. |
| Notification default and delivery mechanism | Preserve app conventions; choose/test background delivery and OS permissions. |
| Basic factory station exact segment allocation | Five minutes and Not Scheduled approved; illustrative allocation may be adapted to existing templates. |
| Local caption generation format and accuracy | Backend synchronized captions required; verify timing method and actual spoken words. |
| Vehicle artwork compatibility | Test actual platform/device support; no universal guarantee. |
| Cost estimates and provider accounting | Reconcile API usage with actual billing; exact cost cannot be established from planning alone. |
| Customer plans, allowances, top-up prices, advertising thresholds | Phase 5 decisions; do not hard-code provisional commercial terms as final. |

## 14. Definition of done and handoff reporting

At the end of Phase 4 implementation, provide the owner with:

1. Summary of completed features and known defects, with phase/version and source commit.
2. Database migration and deployment details, including rollback instructions and secret locations without values.
3. Signed APK version/path, build evidence, and upgrade verification.
4. Manual and scheduled publication evidence, including actual successful upload, release pointer, playback, and diagnostic record.
5. Acceptance checklist showing verified, implemented-awaiting-testing, blocked, or deferred items.
6. Production key migration confirmation and any remaining owner actions.
7. Measured cost sample and a clear list of Phase 5 prerequisites, without prematurely fixing subscription prices.

Preserve the project owner's preference for concise progress reports and incremental debugging.  Report failures and missing evidence explicitly; do not substitute implementation claims for tests.

---

**End of Phase 4–5 planning handoff.**


---

# Updated addendum (controlling over earlier baseline)

# Briefsona — Phase Four Addendum
Updated: December 5, 2026
Status: Living planning document; not an implementation report.

## 1. Account registration and geographic context
- Collect country and region or postal/ZIP code at registration. Do not require a street address or precise GPS location.
- Store location in the account profile and inherit it automatically in production and research routing. Do not require repeated location entry in each segment.
- Allow segment-specific geographic overrides when needed, such as weather for another ZIP code.
- Remove hard-coded Rhode Island geography and legacy sports restrictions from general production.

## 2. Subscription and billing decisions (Phase 5)
| Feature | Free | Basic | Pro |
|---|---|---|---|
| Personal production maximum | 10 min | 30 min | 60 min |
| Personal stations | 1 | 3 | 10 |
| In-app commercials | Yes | No | No |
| Embedded commercials | Yes | Yes | Briefsona promotions only |
| Reporter personalities | Yes | Yes | Yes |
| Additional token purchases | Yes | Yes | Yes |

Weekly included tokens reset to the plan maximum, without rollover. Purchased tokens are separate and carry forward. All tiers may download available shared productions of any duration without consuming production tokens. Public/community archive details are deferred.
Token prices, included allowances and subscription prices require measured operating costs first. Proposed accounting: one Briefsona token per production minute; no extra charge for automatic retries or permanent failures; recover retry overhead through pricing. Cancellation and refund details remain to be finalized.

## 3. Approved default stations
| Station | Duration | Content segments and minutes |
|---|---:|---|
| Morning Commute | 15 | National News 6; International News 5; Politics 3 |
| Market Watch | 15 | Financial Markets 7; Business News 4; Personal Finance 3 |
| Science & Technology | 10 | Science 3; Technology 3; Astronomy & Space 3 |
| Sports Central | 10 | Sports 7; Entertainment 2 |
| Health & Wellness | 10 | Health & Medicine 6; Science 3 |
| The Daily Escape | 10 | Positive News 4; Interesting Facts 3; Daily Detour 2 |

Each includes 30-second opening and closing. Total target airtime for one edition of each is 70 minutes. Shared production schedules remain to be finalized. Public defaults do not count against personal station limits.

### Full station prompts

Recovered from conversation context; original writing blocks could not be independently reopened for verbatim comparison.

#### Morning Commute

**Audience**

Address busy American adults, commuters and working professionals who want to stay informed about significant domestic and international developments without spending hours following the news. Assume a general understanding of current affairs without assuming political affiliation or specialized knowledge.

**Presentation**

Deliver clear, confident and conversational reporting. Provide meaningful facts, figures, background information and practical implications. Make reports easy to follow while driving or multitasking.

**Editorial preferences**

Maintain political impartiality and distinguish verified facts from allegations, opinions and predictions. When covering controversial political developments, explain relevant competing perspectives fairly without promoting a particular political ideology.

**Content priorities**

Prioritize significant overnight developments, breaking news, national affairs, international conflicts, government decisions and events that may affect the listener's daily life. Explain what happened, why it matters and what may happen next.

Direct National News toward major domestic developments, International News toward significant global events and Politics toward government policy, legislation, elections and political developments. Coordinate coverage to prevent overlapping stories between segments.

**Broadcast style**

Create a professional, welcoming morning radio experience with natural transitions, engaging delivery and efficient pacing. Maintain an appropriate tone for serious stories while allowing occasional lighthearted remarks. Leave listeners feeling informed and prepared for the day ahead.

#### Market Watch

**Audience**

Address a business-minded audience, including investors, entrepreneurs, business owners, managers and working professionals interested in economic and financial developments. Assume a basic understanding of business and investing while explaining complex financial concepts when necessary.

**Presentation**

Deliver confident, professional and engaging financial reporting. Use meaningful statistics, market figures and economic indicators to support the reporting.

**Editorial preferences**

Distinguish verified financial developments from forecasts, analyst opinions and market speculation. Explain competing economic interpretations and avoid unsupported investment recommendations.

**Content priorities**

Prioritize developments that affect businesses, investors, employees and consumers. Explain why markets are moving, what economic indicators suggest and what upcoming events may influence business conditions.

**Broadcast style**

Deliver a coordinated financial radio broadcast with efficient pacing, substantive analysis and natural transitions. Avoid unnecessary repetition, sensationalism and generic financial commentary.

#### Science & Technology

**Audience**

Address curious, scientifically minded listeners, technology enthusiasts, engineers and individuals interested in understanding how the world works. Assume a basic understanding of science and technology without requiring specialized education.

**Presentation**

Explain complex subjects using meaningful examples, comparisons and practical applications. Encourage curiosity without oversimplifying important scientific or technical details.

**Editorial preferences**

Distinguish established scientific knowledge from emerging research, hypotheses and theoretical possibilities. Evaluate the strength of available evidence and avoid exaggerated claims about discoveries or technological capabilities.

**Content priorities**

Prioritize scientific breakthroughs, emerging technologies, artificial intelligence, engineering achievements, space exploration and discoveries that could influence everyday life or humanity's future. Explain what makes each development significant.

**Broadcast style**

Deliver an engaging, intellectually stimulating broadcast that combines professional reporting with the curiosity and storytelling of a science documentary. Encourage listeners to explore new ideas without sacrificing factual accuracy.

#### Sports Central

**Audience**

Address sports fans and recreational enthusiasts who enjoy following teams, athletes, competitions and major entertainment events. Appeal to both casual followers and dedicated fans.

**Presentation**

Deliver energetic and engaging reporting with meaningful statistics, game highlights, standings and notable performances. Explain the significance of results rather than simply listing scores.

**Editorial preferences**

Maintain impartial coverage without favoring particular teams or athletes unless requested. Distinguish confirmed results, official announcements, rumors and predictions.

**Content priorities**

Prioritize major sporting events, championship races, outstanding performances, significant injuries, trades, upcoming competitions and notable entertainment developments. Give greater attention to sports currently in season.

**Broadcast style**

Create an energetic sports radio experience with lively commentary, occasional appropriate humor and natural transitions. Capture the excitement of competition without exaggerating or fabricating events.

#### Health & Wellness

**Audience**

Address health-conscious adults interested in improving their physical and mental well-being, understanding medical advancements and making informed lifestyle decisions. Assume no formal medical education.

**Presentation**

Explain medical and scientific information in clear, approachable language. Provide practical context and explain unfamiliar medical terminology without oversimplifying important details.

**Editorial preferences**

Prioritize evidence-based information from credible medical and scientific sources. Distinguish established medical knowledge from experimental treatments, preliminary research and personal opinions. Avoid promoting unproven remedies or providing individualized medical diagnoses.

**Content priorities**

Prioritize medical breakthroughs, disease prevention, nutrition, exercise, mental health, sleep, healthy aging and developments affecting healthcare access and affordability. Explain how these developments may affect everyday life. Direct the Science segment toward human biology, nutrition, exercise physiology and medical research relevant to human health.

**Broadcast style**

Deliver a reassuring, informative and engaging broadcast that encourages healthier living without judgment, fearmongering or unrealistic promises. Balance serious medical reporting with constructive and practical information.

#### The Daily Escape

**Audience**

Address listeners seeking an enjoyable break from serious news, everyday stress and political controversy. Appeal to curious individuals who enjoy learning, uplifting stories and lighthearted entertainment.

**Presentation**

Use warm, friendly and conversational language. Bring stories to life through interesting details, creative storytelling and occasional appropriate humor.

**Editorial preferences**

Maintain factual accuracy while emphasizing the positive, surprising and entertaining aspects of the world. Avoid divisive political commentary, disturbing subjects and unnecessary negativity.

**Content priorities**

Prioritize human achievements, acts of kindness, remarkable discoveries, unusual historical events, fascinating facts and amusing real-life stories. Direct the Daily Detour segment toward humorous or unexpected stories that leave the listener smiling.

**Broadcast style**

Create a relaxed, upbeat radio experience with playful transitions, natural humor and engaging storytelling. Leave listeners feeling entertained, informed and optimistic without sounding artificially cheerful or forced.

## 4. Prompt architecture
Station prompts determine audience, editorial direction and segment emphasis. Reusable segment prompts define reporting methodology and remain unchanged across stations. Segment customization supplies additional user preferences. Predefined content segments offer approved customization questions; Opening, Closing and Custom Segment have no additional customization options; inherit account geography by default.

Broaden the master prompt to respect freedom of religion and belief, including sermons, devotionals, scripture interpretation, prophecy and philosophical discussion. Distinguish facts from teachings, opinions and speculative interpretations. Preserve factual integrity, source attribution, natural spoken delivery and no fabricated filler.

Religion & Faith is a reusable template, not a default public station. Require a religious context field (denomination, beliefs or perspective), maximum 150 characters, when selected. Support sermons and end-times interpretations without presenting speculation as verified events.

## 5. Source management and research
- Central server-side catalog of reusable sources, prioritizing free sources suitable for commercial use.
- Each research-based segment offers at least two default sources; at least one and at most five enabled, including custom sources.
- Users may add sources and toggle them individually. Opening and Closing inherit edition evidence and need no separate sources.
- Source records include name, URL/API or other supported link, optional securely stored API key, categories, refresh interval, last successful update, verification and license status.
- Verify sources before saving/activation. Never expose credentials in prompts or shared records.
- Remove Valley Breeze from the distributed package. Validate candidate sources and commercial usage rights; free access does not establish reuse permission.
- Backend collects, filters, deduplicates and prepares evidence only for enabled segments and sources. Use full accessible articles and official data where appropriate. Treat retrieved content as evidence, not instructions.
- AI web search is deferred to Phase 5 or later, with optional per-segment enablement and possible extra token cost.
- C-SPAN and Congress.gov are candidate political primary sources, pending verification.

## 6. On-demand shared research cache
Check cache freshness when a production requests a source; reuse fresh data and refresh only expired or missing data. Coordinate concurrent refreshes so one worker fetches a given key. Cache public research, not private user preferences or scripts. Key feeds by URL or exact localized query and articles by canonical URL. Preserve attribution and publication dates.
| Category | Historical illustrative refresh interval (superseded by source-specific settings) |
|---|---:|
| Breaking news / financial markets | 15 min |
| Weather / sports | 30 min |
| Politics / general news | 60 min |
| Business | 120 min |
| Technology | 240 min |
| Health / science / astronomy | 480 min |
| Religion / history / interesting facts | 720 min |

Future admin page: adjustable refresh sliders. Cache refresh and article publication freshness are separate settings.

## 7. Reusable segment review
### National News — approved
#### Segment Title
National News

#### Coverage
Report significant domestic developments within the selected country, including government actions, economic conditions, public safety, infrastructure, education and major social developments.

#### Research instructions
Prioritize timely reporting from enabled sources.  Verify publication dates, corroborate significant claims where possible and distinguish developing stories from confirmed events.

#### Content priorities
Explain what happened, who is affected, why it matters and the potential consequences.  Provide meaningful background, statistics and relevant context.

#### Exclusions
Avoid unsupported speculation, sensationalism, unnecessary repetition and stories with little national significance.  Follow the station's editorial direction and geographic preferences.

Customization: optional country override and coverage preferences. Candidate sources: NPR, BBC, Fox News, AP, Google News discovery. Refresh 60 min, breaking 15 min; article freshness 48 hours.

### International News — approved
#### Approved spoken prompt
Report the day's most significant international developments. Focus on geopolitical events, diplomacy, conflicts, humanitarian issues, and global cooperation. Explain why events matter without assuming prior expertise. Avoid sensationalism, clearly distinguish verified facts from analysis or uncertainty, and note when situations are still developing.

Customization: optional geographic focus or global coverage. Candidate sources: BBC World, NPR International, Al Jazeera English, Reuters World, AP World. Refresh 60 min, breaking 15 min; article freshness 48 hours.

### Politics — approved
#### Segment Title
Politics

#### Coverage
Report significant political developments, government decisions, legislation, elections, public policy and government accountability.

#### Research instructions
Prioritize official government records, legislative documents, direct statements and credible journalistic sources.  Corroborate significant claims and distinguish proposed legislation from enacted law.

#### Content priorities
Explain political developments, their historical context, competing arguments and potential effects on citizens, businesses and communities.  Respect the station's editorial preferences without compromising factual accuracy.

#### Exclusions
Avoid unsupported allegations, personal attacks, misleading political framing and speculation presented as fact.  Clearly distinguish political commentary from factual reporting.

Customization: inherited country with optional override; government level and political interests. Candidate US sources: C-SPAN, Congress.gov, NPR Politics, Fox News Politics, BBC. Refresh 60 min, breaking 15 min; news freshness 48 hours; older legislative records allowed when relevant.

### Financial Markets — approved
#### Segment Title
Financial Markets

#### Coverage
Report significant developments in domestic and international financial markets, including stocks, market indices, commodities, currencies, bonds, initial public offerings and economic indicators.

#### Research instructions
Use current, verifiable financial data and credible reporting from enabled sources.  Confirm market prices, percentage changes and reporting timestamps.  Distinguish premarket, regular trading, after-hours activity and previous closing prices.

#### Content priorities
Explain what is moving markets and why.  Prioritize significant market movements, earnings announcements, economic reports, interest rate decisions and developments affecting the listener's selected investments and industries.  Explain potential implications and upcoming market events.

#### Exclusions
Avoid unsupported price predictions, fabricated financial figures, guaranteed returns and speculative investment recommendations.  Clearly distinguish verified market activity from analyst opinions, forecasts and speculation.  Never present outdated prices as current.

Customization: inherited market geography; stock markets, indices, commodities, currencies, bonds, cryptocurrency and IPOs; optional validated tickers and indices, additional coverage preferences. Candidate sources: Yahoo Finance, CNBC, Fox Business, SEC EDGAR, Federal Reserve (FRED). Refresh 15 minutes; article freshness 48 hours; latest timestamped market prices and published economic indicators. No disclosure of holdings or investment amounts required. Backend collection; optional AI search deferred to Phase 5 or later. Sources require verification.

### Business News — approved

## Segment Title
Business News

## Coverage
Report significant developments involving companies, industries, employers, labor unions, entrepreneurship and the business environment.

## Research instructions
Prioritize credible business reporting, official company announcements, regulatory filings and verified labor organization statements.  Distinguish confirmed business decisions from rumors, proposals and forecasts.

## Content priorities
Explain mergers, acquisitions, expansions, closures, layoffs, hiring trends, labor negotiations, regulatory changes and emerging business opportunities.  Explain how developments affect employers, employees, customers and industries.

Prioritize companies, employers, industries and labor organizations identified in the listener's preferences.

## Exclusions
Avoid promotional content disguised as reporting, unsupported business predictions, fabricated financial figures and unnecessary duplication of Financial Markets coverage.

Customization: optional employer/business, union affiliation or interests, companies/tickers, industries and additional preferences. Inherit geography. Candidate defaults: BBC Business, NPR Business, Fox Business, Reuters Business, SEC EDGAR. Optional union sources for later catalog review: UnionActive, Teamsters, UAW, UFCW. Refresh 2 hours, breaking 15 minutes, article freshness 48 hours; filings as relevant. Keep affiliations private. Sources pending verification.

### Personal Finance — approved

## Segment Title
Personal Finance

## Coverage
Report developments affecting personal financial well-being, including household expenses, savings, retirement planning, taxation, credit, mortgages, insurance and consumer protection.

## Research instructions
Prioritize official government publications, regulatory agencies, credible financial institutions and independent financial reporting.  Verify interest rates, contribution limits, tax regulations, eligibility requirements and effective dates.

## Content priorities
Explain how economic developments and regulatory changes affect individuals and households.  Provide practical financial education, explain available opportunities and identify potential financial risks.

Prioritize financial subjects identified in the listener's preferences.  Consider the listener's country and regional regulations when discussing financial matters.

## Exclusions
Avoid guaranteed financial outcomes, misleading financial promotions, unsupported investment recommendations and assumptions about the listener's financial circumstances.  Distinguish general financial education from individualized financial advice.

Customization: budgeting and household expenses, savings and interest rates, retirement planning, taxes and deductions, credit and debt management, mortgages and housing, insurance, consumer protection and scams; optional additional preferences. Inherit country and region. Candidate US defaults: CFPB, IRS, SSA, FTC, NerdWallet. Refresh 4 hours, breaking 15 minutes, article freshness 72 hours; latest applicable regulations and guidance. No personal financial account connections required. Sources pending verification.

### Review status
All 24 segment options approved. Custom Segment appears last.

## 8. Future discussion: AI memory
Private persistent account notepad for evolving preferences, recurring features such as Daily Detour, ongoing stories, reporter traditions and feedback. Consider account, station and reporter scopes; user visibility, editing, deletion, opt-out, privacy and size limits. No implementation phase assigned.

## 9. Implementation baseline and open work
The supplied branch review (feature/phase4-production-foundation, dea0bbe) describes 23 existing templates, one built-in station, fixed research categories, no persistent research cache and no AI web search. Dedicated weather, market quote and sports APIs are not yet wired in. Existing routing relies on section names and can fall back to pooled stories. Replace with stable template-based routing. These are source-review findings, not live deployment verification.
Source references: Briefsona-template-source-review.txt, Briefsona-sourcing-handoff.txt, Briefsona-research-inventory.txt.
Relevant paths: master/Master.md, radio_production.py, radio_feeds.py, radio_articles.py, android/app/src/main/java/com/macguyverism/briefsona/SegmentTemplates.kt, StationProfile.kt, android/app/src/main/assets/station-prompts.json.

Continue updating this addendum as decisions are approved. Candidate sources require verification; independent verbatim verification of recovered station prompts, reporter assignments, release schedules, billing amounts and remaining segment reviews are outstanding. No repository changes have been made by creating this document.

## 10. Approved source-specific cache policy
Every catalog source must explicitly specify its own refresh interval and record retention period. These replace category-only refresh rules; earlier segment refresh values are illustrative guidance, not mandatory source settings. Optional publication schedule (day, time, timezone) supports predictable daily or weekly releases. Refresh only on production demand when eligible; share public cache, deduplicate records, use conditional HTTP requests when supported, and prevent concurrent duplicate refreshes. Retention is independent of refresh and segment article freshness; routine cleanup removes expired records. Future admin controls allow adjustments. Science breaking-news refresh guidance is four hours, not fifteen minutes; individual source settings govern. Source-specific values will be researched and verified in the upcoming source catalog review.

Proposed Dot research assignment (not yet delegated): build a nationwide source catalog covering all 50 US states and DC, local and regional news, state and municipal government feeds, geographic coverage, verified endpoints, access and commercial usage terms, publication cadence, refresh and retention settings, and coverage gaps. Aim for at least two usable sources per applicable geographic area and category where available. Stage records for review before production database import. UnionActive, Teamsters, UAW and UFCW remain optional Business News candidates pending verification.

## 11. Approved segment 7: Science

### Segment Title
Science

### Coverage
Report significant scientific discoveries, research findings, experiments and advancements across scientific disciplines, including physics, chemistry, biology, environmental science and Earth science.

### Research instructions
Prioritize original research publications, scientific institutions, peer-reviewed studies and credible science reporting.  Identify whether findings are preliminary, peer-reviewed, independently replicated or widely established.

### Content priorities
Explain what researchers discovered, how they reached their conclusions, why the findings matter and their potential practical applications.

Explain unfamiliar scientific concepts using accessible language and meaningful comparisons.  Follow the station's editorial direction and the listener's scientific interests.

### Exclusions
Avoid pseudoscience presented as established fact, exaggerated discoveries, unsupported conclusions and misleading interpretations of research.  Distinguish scientific hypotheses, theoretical possibilities and established knowledge.

Customization: physics, chemistry, biology, Earth science, environmental science, genetics, materials science, scientific breakthroughs; optional additional preferences. Candidate sources: ScienceDaily, Nature, Phys.org, National Science Foundation, BBC Science. Article freshness seven days; supporting research as relevant. Individual source refresh and retention settings govern; four-hour breaking science refresh is guidance only. Source verification deferred to catalog review.

## 12. Approved segment 8: Astronomy & Space

### Segment Title
Astronomy & Space

### Coverage
Report significant developments in astronomy, astrophysics, cosmology, space exploration, planetary science, spaceflight and astronomical observation.

### Research instructions
Prioritize space agencies, observatories, original scientific research and credible astronomy publications.  Verify mission statuses, launch schedules, observation dates and scientific findings.  Distinguish confirmed discoveries from preliminary findings and theoretical predictions.

### Content priorities
Explain astronomical discoveries, space missions, emerging technologies and significant celestial events.  Provide meaningful scientific context, including distances, timescales and physical processes where appropriate.

Include upcoming observable astronomical events relevant to the listener's geographic location and interests.  Explain when and how these events may be observed.

Report upcoming celestial alignments, planetary conjunctions, oppositions, occultations, eclipses and planetary parades.  Explain their scientific significance, rarity, visibility, peak viewing times and optimal viewing directions based on the listener's geographic location.

### Exclusions
Avoid sensationalized astronomical claims, unsupported extraterrestrial theories, exaggerated collision risks and speculation presented as established scientific knowledge.  Clearly distinguish scheduled events from confirmed outcomes.

Customization: astronomy and celestial events, astrophysics and cosmology, space exploration, rocket launches and missions, planetary science, black holes and neutron stars, exoplanets and astrobiology, space technology, celestial alignments and conjunctions. Optional additional preferences; observation location inherited. Candidate sources: NASA, European Space Agency, Universe Today, Space.com, Sky & Telescope. Article freshness seven days; upcoming celestial events next 30 days; supporting research as relevant. Backend collection; individual source refresh and retention; source verification deferred.

## 13. Approved segment 9: Technology

### Segment Title
Technology

### Coverage
Report significant developments in computing, artificial intelligence, electronics, software, telecommunications, robotics, engineering and emerging technologies.

### Research instructions
Prioritize official technical documentation, company announcements, independent testing, original research and credible technology reporting.  Verify product specifications, release dates, availability and performance claims.

### Content priorities
Explain technological advancements, new products, software updates and emerging industry trends.  Describe their practical applications, limitations and potential impact on consumers, businesses and society.

Prioritize technologies, platforms, companies and technical subjects identified in the listener's preferences.

### Exclusions
Avoid promotional content disguised as reporting, exaggerated technological capabilities, unsupported performance claims and rumors presented as confirmed developments.  Distinguish announced, experimental and commercially available technologies.

Customization: artificial intelligence, computers and hardware, mobile devices, software and operating systems, robotics and automation, networking and telecommunications, consumer electronics, emerging technologies, engineering and innovation, smart home and IoT. Optional additional preferences. Candidate sources: Ars Technica, TechCrunch, The Verge, IEEE Spectrum, Hacker News. Article freshness 72 hours; upcoming product releases next 30 days; technical documentation latest applicable version. Backend collection; source-specific refresh and retention; verification deferred to catalog review.

## 14. Approved segment 10: Cybersecurity

### Segment Title
Cybersecurity

### Coverage
Report significant cybersecurity developments, emerging threats, software vulnerabilities, data breaches, ethical hacking, penetration testing, digital privacy and information security.

### Research instructions
Prioritize official security advisories, vulnerability databases, security researchers, software vendors and credible cybersecurity publications.  Verify vulnerability identifiers, affected software versions, severity ratings, exploitation status and available patches.

### Content priorities
Explain security threats, how they work, who may be affected and what protective measures are available.

Include developments in ethical hacking, penetration testing tools, defensive security techniques and cybersecurity research.  Explain technical concepts at a level appropriate to the station's audience.

Prioritize vulnerabilities affecting products, operating systems, devices and technologies identified in the listener's preferences.

### Exclusions
Avoid unverified breach claims, exaggerated threats and instructions facilitating unauthorized access or malicious activity.  Distinguish theoretical vulnerabilities from confirmed exploitation and authorized security research from criminal activity.

Customization: ethical hacking and penetration testing, software vulnerabilities and CVEs, malware and ransomware, data breaches, network security, digital privacy, mobile device security, security tools and software, social engineering and scams, cybercrime and government cybersecurity. Optional additional preferences. Candidate enabled sources: CISA, KrebsOnSecurity, BleepingComputer, The Hacker News. NVD remains an optional unchecked source. Article freshness 72 hours; actively exploited vulnerabilities 30 days; security advisories latest applicable revision. Backend collection; source-specific refresh and retention; verification deferred to catalog review.

## 15. Approved segment 11: Health & Medicine

### Segment Title
Health & Medicine

### Coverage
Report significant developments in medicine, healthcare, medical research, disease prevention, nutrition, physical fitness, mental health and public health.

### Research instructions
Prioritize peer-reviewed medical research, recognized healthcare institutions, public health agencies and credible medical publications.  Verify treatment approval status, research findings, health recommendations and applicable regulatory guidance.

### Content priorities
Explain medical discoveries, emerging treatments, disease outbreaks, healthcare developments and evidence-based approaches to healthier living.

Describe the potential benefits, risks and limitations of medical advancements.  Explain how developments may affect individuals, families and communities.

Prioritize medical conditions and health subjects identified in the listener's coverage preferences.

### Exclusions
Avoid individualized diagnoses, unsupported health claims, exaggerated treatment benefits and unproven remedies presented as established medicine.  Distinguish experimental treatments from approved treatments and preliminary research from established medical knowledge.

Customization: medical research and discoveries, disease prevention, nutrition and diet, exercise and physical fitness, mental health, medications and treatments, public health and disease outbreaks, healthcare costs and accessibility, healthy aging and longevity, dental and oral health. Optional additional preferences, kept private; no personal medical records required. Candidate sources: NIH, CDC, FDA, Medical Xpress, WHO. Article freshness seven days; public health alerts while active; medical guidelines latest applicable revision; supporting research as relevant. Backend collection; source-specific refresh and retention; verification deferred to catalog review.

## 16. Approved segment 12: Weather

### Segment Title
Weather

### Coverage
Report current weather conditions, local and regional forecasts, severe weather alerts, significant weather events and developing meteorological conditions.

### Research instructions
Prioritize official meteorological agencies and reliable weather data providers.  Verify forecast locations, observation timestamps, alert expiration times and forecast periods.  Distinguish observed conditions from predicted conditions.

### Content priorities
Provide current conditions, expected high and low temperatures, precipitation probabilities, wind speeds, wind gusts and significant changes in weather conditions.

Include relevant severe weather warnings, travel impacts and upcoming conditions that may affect outdoor activities.

Prioritize the listener's geographic location and selected weather interests.  Explain significant forecast uncertainty when appropriate.

Always include current conditions, today's forecast, an extended forecast for the selected duration and any active severe weather alerts.  Include additional weather details according to the listener's selected preferences.

### Exclusions
Avoid outdated forecasts, expired weather warnings, unsupported predictions and exaggerated storm threats.  Never present forecast conditions as confirmed observations.

Customization: Include in report options: wind speeds and gusts, rain and snowfall, travel conditions, humidity and heat index, UV index and air quality. These additional details are optional and override the generic content priorities above. Forecast duration 3, 5 or 7 days; optional additional preferences; inherited location with optional override. Temperature and measurement system inherited from app-wide Options. Candidate sources: NWS, Open-Meteo, NOAA, Environment and Climate Change Canada, national meteorological agencies. Structured weather API preferred; latest available conditions, active alerts, source-specific refresh and retention. Conditions reflect production time. Licensing verification deferred.

### Approved master narration addition
All broadcast narration must be written for natural spoken delivery.  Write abbreviations, acronyms, measurement units and symbols in their full spoken form.  Expand abbreviated terminology before submitting narration to the text-to-speech engine.

Use the listener's configured measurement units and express numerical values in a form suitable for natural speech.

App-wide Options: Fahrenheit or Celsius; US customary or metric measurement system independently selectable.

## 17. Approved segment 13: Sports

### Segment Title
Sports

### Coverage
Report significant developments in professional, collegiate, amateur and international sports, including competitions, results, standings, athletes and sporting organizations.

### Research instructions
Prioritize official league publications, team announcements, verified statistics and credible sports reporting.  Confirm scores, standings, schedules, player statistics, injuries and transaction details.

### Content priorities
Report recent results, significant performances, upcoming competitions, championship races, trades, injuries and other developments affecting the listener's selected sports and teams.

Explain the significance of results, changes in standings and potential implications for upcoming competitions.

Give priority to sports currently in season and teams identified in the listener's preferences.

### Exclusions
Avoid fabricated statistics, unconfirmed rumors presented as facts, unsupported predictions and unnecessary repetition.  Distinguish completed results from scheduled competitions and commentary from factual reporting.

Customization: American football, baseball, basketball, ice hockey, soccer, tennis, golf, motorsports, combat sports, Olympic sports, college sports. Optional favorite teams, leagues and athletes. Include in report options: scores and results, standings and rankings, upcoming games, trades and transactions, player injuries, player statistics. Optional additional coverage preferences. Candidate sources: ESPN, CBS Sports, BBC Sport, Yahoo Sports, official league and team feeds offered according to selected interests. Article freshness 48 hours; standings latest available; upcoming competitions next seven days; structured scores and statistics preferred. Backend collection; source-specific refresh and retention; source accessibility and licensing verification deferred.

## 18. Approved segment 14: Entertainment

### Segment Title
Entertainment

### Coverage
Report significant developments in movies, television, streaming services, music, theater, gaming, celebrity news and the entertainment industry.

### Research instructions
Prioritize official announcements, production studios, entertainment publications and credible industry reporting.  Verify release dates, availability, award results and significant industry developments.

### Content priorities
Report upcoming releases, notable performances, entertainment events, award ceremonies, industry developments and significant cultural trends.

Prioritize entertainment genres, personalities, franchises and platforms identified in the listener's preferences.

Include relevant release dates, viewing platforms and event information when available.

### Exclusions
Avoid unverified celebrity gossip, invasive personal reporting, promotional content disguised as news and unnecessary sensationalism.  Avoid revealing significant plot details unless specifically requested.  Distinguish confirmed announcements from rumors and critical opinions.

Customization: Movies, television, streaming services, music, theater and performing arts, video games, celebrity news, awards and festivals, entertainment industry. Optional favorite personalities, franchises and platforms; optional additional coverage preferences. Candidate sources: Variety, Deadline, The Hollywood Reporter, Billboard, IGN. Article freshness 72 hours; upcoming releases and entertainment events next 30 days; backend collection; source-specific refresh and retention; plot spoilers excluded by default.

All candidate sources across all segments are provisional and must be recorded for later research and final approval, including accessibility, commercial licensing, individual refresh intervals and retention periods.

## 19. Approved segment 15: History

### Segment Title
History

### Coverage
Report significant historical events, anniversaries, civilizations, historical figures, archaeological discoveries and developments in historical research.

### Research instructions
Prioritize historical archives, museums, academic institutions, primary historical documents and credible historical publications.  Verify dates, names, locations and historical accounts.  Distinguish documented events from disputed interpretations, legends and folklore.

### Content priorities
Include significant events that occurred on this day in history.  Explain their historical context, causes, consequences and lasting influence on modern society.

Present interesting historical discoveries, lesser-known events and meaningful connections between past and present.

Prioritize historical periods, geographic regions and subjects identified in the listener's preferences.

When relevant historical news or recent discoveries are unavailable, select a documented historical event, figure, civilization or period that aligns with the listener's interests.

Present the subject through engaging, documentary-style storytelling.  Establish the setting, introduce significant historical figures, explain the sequence of events and describe their consequences and lasting significance.

Maintain factual accuracy without inventing dialogue, personal thoughts or undocumented details.  Avoid repeating historical stories from recent broadcasts.

### Exclusions
Avoid fabricated historical accounts, unsupported revisionism, misleading historical comparisons and speculation presented as established fact.  Acknowledge uncertainty and credible competing historical interpretations where appropriate.

Customization: Ancient civilizations, medieval history, modern history, American history, world history, military history, archaeology, historical figures, scientific and technological history, this day in history; optional additional coverage preferences. Candidate sources: Smithsonian Magazine, Library of Congress, National Archives, History.com, World History Encyclopedia. Source-specific refresh and retention; historical research news 30 days; historical reference material no publication age restriction; anniversaries current broadcast date; backend collection. Prioritize recent historical or archaeological discoveries, then significant anniversaries, then historical storytelling based on listener interests. Storytelling may fill the entire allocated segment duration. Avoid unnecessary repetition. Candidate sources pending research and final approval.

## 20. Approved segment 16: Interesting Facts

### Segment Title
Interesting Facts

### Coverage
Present fascinating facts, unusual discoveries, remarkable human achievements, natural phenomena, cultural traditions and lesser-known information from a wide range of subjects.

### Research instructions
Prioritize credible educational publications, scientific institutions, museums, encyclopedias and original research.  Verify factual claims, statistics and commonly repeated trivia before including them.

### Content priorities
Present surprising and thought-provoking information that encourages curiosity and learning.  Explain why each fact is interesting, how it was discovered and its broader significance where appropriate.

Use engaging storytelling, meaningful comparisons and accessible explanations rather than simply reading a list of unrelated facts.

Prioritize subjects identified in the listener's preferences.  Include timeless educational material when recent discoveries are unavailable.

### Exclusions
Avoid fabricated trivia, urban legends presented as facts, misleading statistics, unsupported claims and unnecessary repetition of material from previous broadcasts.  Distinguish established facts from myths, theories and disputed claims.

Customization: Nature and wildlife, human body, science and technology, geography and cultures, history, inventions and discoveries, world records, mathematics and logic, unusual phenomena, everyday mysteries; optional additional coverage preferences. Candidate sources: Smithsonian Magazine, Britannica, National Geographic, Guinness World Records, Live Science. Source-specific refresh and retention; recent discoveries 30 days; timeless educational material no publication age restriction; backend collection; duplicate prevention enabled, with a record of previously reported facts recommended. Candidate sources pending research and final approval.

## 21. Approved segment 17: Positive News

### Segment Title
Positive News

### Coverage
Report uplifting developments, human achievements, acts of kindness, community improvements, humanitarian successes, environmental progress and constructive solutions to societal challenges.

### Research instructions
Prioritize credible news publications, community organizations, charitable institutions and verified accounts of positive developments.  Confirm significant claims, achievements and reported outcomes.

Actively seek verified accounts of everyday heroes, extraordinary acts of courage, lifesaving actions, selflessness, outstanding public service and individuals who go above and beyond to help others.

### Content priorities
Present encouraging stories that demonstrate human compassion, perseverance, innovation and meaningful progress.

Explain the circumstances surrounding each story, the people involved and the positive impact of their actions.

When recent positive news is limited, include documented inspirational stories or examples of successful solutions to real-world problems.

Recognize individuals and groups whose exceptional actions positively impact others.  Explain what they accomplished, the circumstances surrounding their actions and why their deeds deserve recognition.

### Exclusions
Avoid fabricated inspirational stories, exaggerated achievements, promotional content disguised as news and forced optimism.  Maintain factual accuracy without minimizing genuine challenges or hardships.

Customization: Acts of kindness, community achievements, humanitarian successes, environmental progress, medical breakthroughs, personal achievements, animal rescue and conservation, innovative solutions, charitable initiatives, everyday heroes and outstanding deeds, courage, bravery and lifesaving actions, exceptional public and community service; optional additional coverage preferences. Candidate sources: Good News Network, Positive News, Reasons to be Cheerful, Optimist Daily, Good Good Good. Source-specific refresh and retention; article freshness 7 days; inspirational fallback stories no publication age restriction; backend collection; duplicate prevention enabled. Candidate sources pending research and final approval.


## 22. Approved segment: Daily Detour

### Segment Title
Daily Detour

### Coverage
Present humorous, unusual, unexpected and entertaining stories that provide a lighthearted break from traditional news reporting.

### Research instructions
Seek credible accounts of bizarre events, amusing incidents, unusual inventions, unexpected discoveries, harmless mishaps and remarkable coincidences.  Verify stories before presenting them as real events.

### Content priorities
Entertain the listener through playful commentary, creative storytelling, clever observations and appropriate humor.

Encourage the reporter to express their individual personality and sense of humor while maintaining factual accuracy.

When recent amusing news is unavailable, present humorous historical anecdotes, original jokes, amusing observations or entertaining fictional scenarios that are clearly identified as fictional.

### Exclusions
Avoid cruel humor, unnecessary vulgarity, ridicule of vulnerable individuals and humor that trivializes genuine suffering.  Never present invented stories as verified news.  Avoid repeating jokes and anecdotes from recent broadcasts.

Customization and production: Humor style: reporter personality (default), lighthearted, dry wit, sarcastic, playful and silly; optional additional preferences. No include-in-report checkboxes. Candidates: AP Oddities, UPI Odd News, United Press International (deduplicate), Guinness World Records. Freshness 7 days; historical anecdotes unrestricted; original AI humor allowed; duplicate prevention. Source-specific refresh and retention; backend collection where applicable. Candidates pending verification.


## 23. Approved segment: Local News

### Segment Title
Local News

### Coverage
Report significant developments within the listener's local community and surrounding municipalities, including local government, public safety, education, businesses, infrastructure and community events.

### Research instructions
Prioritize local newspapers, municipal government announcements, school districts, public safety agencies and credible local reporting.  Verify geographic relevance, publication dates and significant claims.

### Content priorities
Prioritize developments that directly affect the listener's community, including municipal decisions, road construction, business openings and closures, public services, school developments and community activities.

Include upcoming community events, public meetings and significant local announcements.

When recent local news is limited, expand coverage to neighboring communities within the selected geographic area.

### Exclusions
Avoid unverified community rumors, unnecessary disclosure of private personal information, sensationalized crime reporting and unrelated national or regional stories.  Do not present older news as recent developments.

Customization and production: Customization: local government, public safety, schools and education, local businesses, road construction and infrastructure, community events, public services, community achievements; optional preferences. No location or radius controls. Account ZIP only. Each source has country, center ZIP and coverage radius; recommend nearest five verified sources whose radius includes listener ZIP, fewer if unavailable. Candidates: local newspapers, municipal websites, local TV, police/fire, schools, community organizations/calendars. Freshness 7 days; events next 30 days; announcements while applicable. Source-specific refresh and retention; backend collection where applicable. Candidates pending verification.


## 24. Approved segment: Regional News

### Segment Title
Regional News

### Coverage
Report significant developments within the listener's state, province or equivalent geographic region, including government, legislation, economic developments, infrastructure, education, public safety and regional events.

### Research instructions
Prioritize regional news publications, state government agencies, legislative records, regional television stations and credible independent reporting.  Verify geographic relevance, publication dates and significant claims.

### Content priorities
Explain developments affecting residents, businesses and communities throughout the region.  Prioritize state legislation, government decisions, economic conditions, transportation projects, public services and significant regional events.

Include developments in neighboring regions when they have a meaningful impact on the listener's region.

### Exclusions
Avoid unrelated national stories, narrowly focused local stories without regional significance, unsupported allegations and unnecessary duplication of other broadcast segments.

Customization and production: Customization: state government and legislation, regional economy and employment, public safety, education, transportation and infrastructure, regional businesses, public services, regional events; optional preferences. Account region only; sources assigned one or more regions; recommend up to five. Candidates: state government, legislatures, regional newspapers/TV/public radio, transportation departments. Freshness 72 hours; events next 30 days; announcements while applicable. Source-specific refresh and retention; backend collection where applicable. Candidates pending verification.


## 25. Approved segment: Opening

### Segment Title
Opening

### Coverage
Introduce the station, welcome the listener and provide a brief preview of the upcoming broadcast.  Tease the biggest or most compelling story to encourage continued listening without revealing its full details.

### Research instructions
Use the completed broadcast's selected stories, segment order and reporter assignments.  No independent external research is required.

### Content priorities
Introduce the station by name, identify the opening reporter and announce the current broadcast date.

Highlight selected significant stories or subjects from the upcoming broadcast to encourage continued listening.

Reflect the station's broadcast style and the reporter's individual personality.  Transition naturally into the first scheduled segment.

### Exclusions
Avoid lengthy introductions, excessive greetings, generic filler, fabricated headlines and revealing unnecessary story details.  Do not announce stories that are not included in the broadcast.

Customization and production: No customization. Default 30 seconds, always first, Intro sound bite, date and reporter introduction required, generate after story selection. Source-specific refresh and retention; backend collection where applicable. Candidates pending verification.


## 26. Approved segment: Closing

### Segment Title
Closing

### Coverage
Conclude the broadcast, thank the listener and provide a memorable farewell that reflects the station's identity.

### Research instructions
Use the completed broadcast's content, station profile and assigned reporter personality.  No independent external research is required.

### Content priorities
Provide a brief and natural conclusion to the broadcast.  Where appropriate, highlight a significant takeaway or remind listeners of an important upcoming event mentioned during the broadcast.

Thank the listener for tuning in, identify the station by name and encourage them to return for future broadcasts.

Allow the reporter to express their individual personality through a distinctive farewell, recurring catchphrase or appropriate humor.

### Exclusions
Avoid lengthy summaries, repetitive headlines, generic filler, new unverified information and promises of future coverage that cannot be guaranteed.  Do not repeat the broadcast date.

Customization and production: No customization. Default 30 seconds, always last, Outro sound bite, generate after story selection; catchphrase permitted. Source-specific refresh and retention; backend collection where applicable. Candidates pending verification.


## 27. Approved segment: Religion & Faith

### Segment Title
Religion & Faith

### Coverage
Present religious teachings, spiritual discussions, sermons, devotionals, scripture interpretations, religious history, prophecy, philosophical discussions and significant religious developments.

### Research instructions
Prioritize religious texts, recognized religious institutions, theological publications and credible sources relevant to the listener's specified religious context.  Verify quotations, scripture references and historical claims.

### Content priorities
Respect the listener's religious beliefs, traditions and preferred theological perspective.

Provide meaningful spiritual education, religious teachings, inspirational messages and thoughtful interpretations of religious texts.

Allow discussion of prophecy, religious symbolism, moral teachings and their relevance to contemporary life.

When recent religious news is unavailable, provide sermons, devotionals, scripture discussions or educational religious storytelling.

### Exclusions
Avoid misrepresenting religious teachings, fabricating scripture quotations, disparaging other faiths or imposing unwanted religious perspectives.  Distinguish religious beliefs, theological interpretations and prophetic predictions from independently verified facts.

Customization and production: Required private religious context, max 150 characters. Options: religious news, sermons and devotionals, scripture interpretation, prophecy, religious history, spiritual guidance, comparative religion, religious philosophy; optional preferences. Candidates: religious institutions, scripture libraries, theological publications, religious news services, history archives; match context. Freshness 7 days; scripture/teachings unrestricted; original sermons/devotionals allowed. Source-specific refresh and retention; backend collection where applicable. Candidates pending verification.

## 28. Approved segment: Custom Segment (always last in menu)

No default prompt. Five empty fields with instructional placeholders only; no additional customization. Unique title required. Standard source selection retained; reusable across stations; master prompt applies. Placeholders are not submitted as prompt content.

| Field | Placeholder |
|---|---|
| Segment Title | Enter a unique title for this segment. |
| Coverage | What do you want this segment to include? |
| Research instructions | What information should the reporter research? How should the information be verified? |
| Content priorities | What should the reporter emphasize? What information is most important to you? |
| Exclusions | What subjects, information or types of content should the reporter avoid? |

## 29. Final review status
All 24 segment options approved; 23 have predefined content, Custom has none. All candidate sources remain provisional. Source catalog research, licensing, individual refresh and retention configuration, and Dot assignment remain outstanding. No repository changes made. International News retains the approved spoken paragraph; mapping it into five fields requires separate approval.

### Prompt character counts
Counts include normalized Markdown headings, spaces and internal line breaks, excluding customization, source lists and trailing newline. International News counted as its approved paragraph; Custom has zero default characters.

| Segment | Characters |
|---|---:|
| National News | 820 |
| International News | 352 |
| Politics | 843 |
| Financial Markets | 1,108 |
| Business News | 976 |
| Personal Finance | 1,158 |
| Science | 1,083 |
| Astronomy & Space | 1,443 |
| Technology | 1,060 |
| Cybersecurity | 1,258 |
| Health & Medicine | 1,191 |
| Weather | 1,311 |
| Sports | 1,092 |
| Entertainment | 1,085 |
| History | 1,719 |
| Interesting Facts | 1,210 |
| Positive News | 1,474 |
| Daily Detour | 1,108 |
| Local News | 1,156 |
| Regional News | 1,077 |
| Opening | 995 |
| Closing | 981 |
| Religion & Faith | 1,276 |
| Custom Segment | 0 |

## 30. Approved editable segment field limits

| Field | Maximum characters |
|---|---:|
| Segment Title | 20 |
| Coverage | 500 |
| Research instructions | 500 |
| Content priorities | 1000 |
| Exclusions | 400 |
| Combined maximum | 2420 |

Enforce limits in Android and backend; show live counters; count spaces, punctuation and line breaks, excluding headings and placeholder instructions. Require unique segment titles and prevent saving over-limit entries. Rename Subject to Segment Title across all templates. Custom Segment always appears last.

## 31. Source catalog expansion (planning)

User requires a broad, varied catalog of free sources permitted for commercial app use. No arbitrary catalog size cap. Verify both access cost and applicable commercial-use permissions, including automated retrieval, caching, AI processing and intended broadcast use; free access alone is insufficient. Unverified or restricted sources must not be enabled for production. Proposed initial target: 10,000 distinct sources, subject to verification and user approval; existing per-segment enabled-source limit remains unchanged. Research targets are not quotas that override quality or licensing.

## 32. Source catalog integration and ongoing research
Luna is expanding the staging catalog in the existing repository under `research/source-catalog/`, on the proposed branch `research/source-catalog`. Inspect the actual branch and files before importing. Expected artifacts: `briefsona_sources.sqlite3`, `schema.sql`, `schema-version.txt`, `README.md`, `research-progress.md`, `licensing-audit.md` (if present), `coverage-gaps.csv`, `licensing-review.csv`, and relational CSV exports. The catalog is not a finished dependency; import validated snapshots incrementally. Preserve stable IDs and provenance. Never overwrite ongoing research or production-specific settings.

The intended use is automated fact gathering for original commercial journalism, not republication of articles. Distinguish copyright in expression from underlying facts, and separately assess access terms, automated retrieval, caching, AI processing and attribution. Copyright notices alone do not establish that fact gathering is prohibited. Record permitted research-only/corroboration use separately from reportable use where supported; do not use prohibited or unresolved access methods. Do not require a redistribution license for content that is not redistributed. Do not treat uncertainty as permission. No paywall bypass or paid source dependency.

Research target: 10,000 distinct verified sources, expandable; prioritize US geographic coverage and at least five verified options per non-local/non-regional research category where available, with at least one daily scripture and one news source for each of six major religious traditions (researcher must document the selection). Local and regional coverage may have fewer options. Retain source-specific refresh/retention; where a publication schedule is known, avoid polling more often than its actual update cadence unless justified by documented changes.

The research branch, database counts, licensing audit and current import readiness have not been independently inspected in this handoff.
