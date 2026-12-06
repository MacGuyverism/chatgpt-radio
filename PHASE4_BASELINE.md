# Phase 4 upgrade baseline, December 6

The archived Briefsona-v0.0.32.apk has application ID com.macguyverism.briefsona, version code 12 and SHA-256 5afd9498f96b62a99315595448289fdd4a37fac12929be1df96b0bde08dce659. Android build-tools 35 apksigner verified v0.0.23 (code 9), v0.0.31 (11) and v0.0.32 (12) with certificate SHA-256 554dc7789bd5f8b0ff1986be21133b0de498cebfcaa00bcf0da3b4b85ac7d949.

Starting Phase 4 source checkpoint is 9ed5003 on feature/phase4-production-foundation. This identifies the branch baseline. The precise v0.0.32 build commit and currently installed device version are unverified. Preserve the archived APK and existing signing identity. An APK downgrade with existing app data requires separate device validation.

Working tree at baseline includes pending roadmap and revised handoff, Android version configuration, station labels, segment slider edits and reporter voice assets. These are outside the starting commit. Database inventory includes the private station and reporter backup migrations and the three December 3 job/publication migrations. Live migration state, Render revision, backup configuration and automatic publication require a deployment audit before cutover.

Local results: 17 Python tests passed with RADIO_TEST_ONLY=1. Android testDebugUnitTest passed with all 26 Gradle tasks executed. Embedded PostgreSQL passed duplicate request, lease recovery, publication, release interval and two-owner asset-access tests. No connected-device playback or upgrade was verified.
