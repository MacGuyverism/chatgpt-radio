# Roadmap

- 0.0.1 — Briefsona player, scheduled Morning Commute, archive and verified offline listening.
- 0.0.2 — Station profiles and configurable segments.
- 0.0.3 — Reporter personalities and script editing.
- 0.0.4 — User-defined scheduling and manual production.
- 0.0.5 — Accounts and provider configuration.
- 0.1 — Alpha.
- 0.5 — Commercial beta.
- 1.0 — Retail.

## Phase 4 implementation checklist

The [December 5 controlling handoff and verbatim prompts](Briefsona_Revised_Codex_Handoff.md) govern this checklist. Apply the owner's subsequent endpoint-specific factual research instructions. Luna owns the staging catalog on the research branch.

- [ ] Verify the signed upgrade baseline, owner isolation, backup restoration, production key attribution and a real scheduled Render publication.
- [ ] Finish station-driven production, queue fairness, recurrence, snapshot recovery, cancellation, atomic publication, diagnostics, cost and emergency controls. Existing SQL and local tests cover only part of this path.
- [ ] Seed the six public stations and all 24 segment choices from the verbatim handoff. Verify field limits and round-trip text on Android and backend. Keep International News intact pending field mapping. Keep Custom last with empty fields.
- [ ] Import pinned schema-v2 snapshots into relational PostgreSQL with dry-run, validation, provenance, audit, rollback, explicit revocation and stale-version protection. Preserve stable IDs, overrides and user selections. The local SQLite registry is a prototype.
- [ ] Implement account geography, optional supported overrides, private faith context and private custom sources. Recommend up to five eligible endpoints per research segment and surface gaps. Remove Valley Breeze, fixed Rhode Island routing, Patriots-only coverage and unconditional collection.
- [ ] Implement endpoint-specific adapters, access controls, scoped factual research, corroboration, provenance, credits, quotas, conditional requests, distributed refresh coordination and expiry. Test stale snapshots, outages and cross-owner isolation.
- [ ] Complete Phase 3 carry-forward checks, station-aware playback, captions, transcripts, archive and notifications. Astra builds v0.0.40 after Phase 4 implementation and component tests; record actual release evidence.

## Decisions and release dependencies

Confirm shared public-station schedules and the International News field mapping. Decide how anonymous Phase 4 users provide account-level geography before visible registration arrives in Phase 5. Preserve the six station prompts from the supplied handoff as the transcription of record. The handoff notes their original writing blocks could not be independently compared.

## Phase 5

After Phase 4 acceptance, implement visible accounts, durable linking and Free/Basic/Pro entitlements per the controlling matrix. Reporter personalities are available on all tiers. Evaluate reporter sharing and profile limits separately. Shared downloads cost zero production tokens. Weekly included balances reset; purchased balances carry forward. Use measured cost data to resolve prices, allowances and the proposed token conversion. AI web search is deferred. Alpha, commercial beta and retail follow the milestones above.
