# Resume Briefsona Phase 4 (December 7, 2026)

Use MacGuyverism/chatgpt-radio branch `feature/phase4-production-foundation`. Read AGENTS.md, Briefsona_Revised_Codex_Handoff.md, ROADMAP.md, PHASE4_BASELINE.md and BACKEND.md. Luna independently maintains `research/source-catalog`. Use pinned revisions. Keep development broadcasts in test mode. Astra handles Android, UI and signed APKs. The next initial signed release is v0.0.40 after component acceptance.

## Verified checkpoints
- Upgrade baseline: archived v0.0.32, code 12. The certificate fingerprint and archived APK digest are in PHASE4_BASELINE.md. The installed-device upgrade is pending.
- Manual production: a0cccc3. Authenticated queue, renewable worker lease, private MP3 and chapter sidecar, station-aware retrieval. The worker-generated test MP3 played on an Android emulator and listening progress persisted. 22 backend tests passed.
- Paid Supabase preview branch phase4-milestone2, ref ajzdjudlckbciipuliyr. Migrations through 202612060003_worker_snapshot_access applied there. Hosted queue/lease/failure checks passed. Actual private Storage upload and retrieval on that branch remain open. Production project ref pcdatjzywrnrordacytn.
- Catalog: 87b184f, aba1686 and 1a03d5a. Local PostgreSQL tests cover v2/v3 imports, endpoint approvals, revocation, owner isolation and credit propagation. Last validated research commit 980511d (295 sources, 313 endpoints, 312 coverage records). The three December 7 migrations await hosted deployment.
- Sefaria calendar endpoint: tested exact route, daily refresh gate, zero raw retention, scoped credit and revocation locally. Live retrieval was blocked by cloud egress. Next test is dated reference and credit through a test edition, and reuse by a second station.
- Daily editions: MP3, full transcript and timed captions share a seven-day archive lifecycle; latest edition is protected until replacement. Nine local reliability tests passed. Hosted retention remains unverified. Collect actual script words, narration seconds and skipped sections during Phase 4. Defer tuning the 28-minute target (observed 22–23 minutes) to Phase 5.

## Environment and release configuration
Keep the existing production Supabase URL/key pair. For the preview worker use the preview project URL and securely bind BRIEFSONA_PREVIEW_SUPABASE_SECRET_KEY as its SUPABASE_SECRET_KEY. Allow outbound HTTPS to ajzdjudlckbciipuliyr.supabase.co. Verify the new machine's actual access before running the hosted check. Never send a production key to the preview origin. Render's morning production and the GitHub manual backup are separate from this test. OpenAI service key planning refers to the Briefsona Production project.

Android CI expects secret names BRIEFSONA_DEBUG_KEYSTORE and BRIEFSONA_DEBUG_PASSWORD. The prior workstation held signing material under /workspace/.briefsona-signing; treat the keystore and password as secrets. Verify secure recovery and the certificate against PHASE4_BASELINE.md before signing. Cloud secrets, service credentials, user-device data and workstation caches are outside Git.

## Remaining phase sequence
1. Complete installed-device upgrade and restore checks.
2. Close the hosted private edition round trip.
3. Deploy and validate catalog staging and review controls.
4. Finish geographic recommendations and private custom-source handling.
5. Finish live scoped collection, shared caching, corroboration and listener credits.
6. Finish recurrence, queue fairness, cancellation, diagnostics, costs and operational controls.
7. Complete device and release acceptance before signing v0.0.40. Keep subscriptions, visible accounts and duration calibration for Phase 5.

## Google Drive recovery backup

The owner-only Google Drive folder Briefsona / Workstation Recovery contains
the existing password-protected `briefsona-debug.p12` keystore and recovery
information. Retrieve the keystore there and obtain its password separately
from the existing secure copy or an authorized secret store. The old
workstation stored the password in `/workspace/.briefsona-signing/password`.
Verify the certificate against PHASE4_BASELINE.md before signing.

[Workstation Recovery](https://drive.google.com/drive/folders/1YVu1PNkTqDUR3YnnOu1el3i7MM1DlfsH)

## APK build manifest

- Signing keystore: `briefsona-debug.p12` in [Briefsona → APK Builds → Signing Key](https://drive.google.com/drive/folders/1FvbTX-cuP3Rn_ozZkdTSsIouwEV4jd9F). Retrieve the password from the separate secure copy and verify the signing certificate against PHASE4_BASELINE.md.
- Name each new APK `Briefsona-<versionName>.apk` using the version embedded in the APK. For example, version `0.0.12` is `Briefsona-0.0.12.apk`.
- After verifying each new APK built for delivery, copy it into [Briefsona → APK Builds](https://drive.google.com/drive/folders/1frwN--075abjcnTwsfvXKBxouDzUnQ4p) and verify the filename in Drive. Use a new version for a different build so the archive retains both APKs.
