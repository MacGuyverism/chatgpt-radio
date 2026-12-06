# Briefsona research plan

Build toward 10,000 verified sources, then continue international expansion and maintenance. Track reach separately from endpoint verification, freshness, rights and effective production eligibility. These milestones guide research, not admission: quality, geographic diversity and commercially usable documentation come first.

| Discovery category | Initial target |
|---|---:|
| Local news | 5,000 |
| Regional news | 1,000 |
| National and international news | 500 |
| Politics and government | 500 |
| Finance and business | 400 |
| Science, astronomy and technology | 500 |
| Health and medicine | 300 |
| Sports and entertainment | 500 |
| Weather | 100 |
| Religion and faith | 300 |
| History and interesting facts | 400 |
| Positive news and humor | 200 |
| Other specialized sources | 300 |
| Total | 10,000 |

## Research queue

1. Continue rural and smaller-community U.S. coverage across all 50 states and Washington, D.C. Score geography by actual editorial or legal jurisdiction, not a publisher HQ. Look for two independent owners per place when available. Seek municipalities, counties, local newspapers/radio/TV, state governments and legislatures, emergency management, police and fire announcements, school districts, transportation agencies, local public events, commerce and community organizations. Check the local outlet plus primary issuer; syndicated stories and commonly owned publications do not establish independent corroboration.
2. Cover all 21 segments with reputable original sources. For politics, seek separate editorial perspectives and primary records. Markets: verified timestamped indicators, filings and official announcements rather than late quotes labeled as live. Business: companies, regulators, industry and labor, including Teamsters, UAW and UFCW where rights allow. Health/science: agencies, peer-reviewed work and recognized institutions. Weather: structured observations, forecasts and alerts. Sports: official leagues and teams for scores, schedules and standings; do not infer licensing from public availability. Cybersecurity: legitimate defensive advisories and metadata only. Faith: represent multiple traditions, denominations and perspectives. Positive News and Daily Detour: check original documentation and distinguish genuine events from satire and fiction.
3. Scale Canada, United Kingdom, Australia, and other countries, with their own languages, postal codes, and region conventions. No residential data required.
4. Recheck expired and discontinued sources; close licensing and coverage gaps; expand and replace sources as needed.

## Releases and progress

Milestone 1: schema, procedure and about 100 researched candidates. Milestone 2: 1,000 sources and meaningful depth across all segments. Milestone 3: 5,000 sources and substantial U.S. coverage. Milestone 4: 10,000 verified sources with remaining gaps and a PostgreSQL/Supabase migration handoff. Milestone 5: continue international expansion, source checks and maintenance. Aim for roughly 100 newly researched sources in a batch where practical; never mark untested or restricted sources as approved to meet this pace.

Start each release from the current catalog branch head. No production code, services, database, workflow dispatch, merge, costs, account creation, or API key enrollment. Use named batch input files, retain older evidence, preserve stable source identities, generate snapshots/exports, and validate before an atomic, non-force branch update. Publish actual counts and coverage after each batch. Before larger releases, check GitHub file/API limits and use an authorized Git client for larger binary batches if required; if publishing is blocked, retain a versioned copy and disclose what did not publish. Escalate significant legal uncertainty; proceed with other sources independently.

For each newly approved or conditionally approved endpoint, add a matching template in `integration/credit-templates.json` after checking the publisher’s attribution and disclosure rules. Rebuild the episode-credit handoff, and distinguish optional publisher credit from Briefsona’s spoken and visible credit requirements. A publisher-specific restriction overrides the default spoken formulation. Do not turn attribution into permission where reuse rights remain unresolved.

## Milestone 1 acceptance and next work

Count distinct source records with a real, usable, parsed provider response. Do not count discovery links, HTTP success alone, duplicate publishers or any known prohibited, paid-only or unavailable workflow toward the 100-source bar. Report the separate totals for verified-and-documented rights and production eligibility. Archive sources must be described as archives; an old, successful feed is not current reporting. All current batch rights gaps remain research work, not a request for the owner to inspect policies.

For the next batch, prioritize actually licensed local and regional data APIs and agency feeds, including explicit open-data terms, before adding more review-only candidates. Find cleared primary sources for the cities that currently have only editorial leads. The [editorial use policy](integration/editorial-use.md) prevents a commercial automation restriction from being reported as a ban on ordinary journalistic citation.

## Segment floor and initial Religion & Faith coverage

Keep at least five distinct endpoint-verified providers for each research segment other than Local News and Regional News, excluding providers whose only audited workflow is known prohibited, paid-only, or unavailable. Track counts with actual scoped commercial permission separately. Do not broaden a specialized source’s categories simply to meet the count. Custom Segment uses those same sources; Opening and Closing need none.

For Christianity, Islam, Hinduism, Buddhism, Sikhism, and Judaism, target one verified publisher-scheduled daily scripture endpoint and one verified timely faith-news endpoint each. This is the initial set of named traditions, not a claim that all demographic surveys rank them separately; [Pew groups Sikhism with several other religions](https://www.pewresearch.org/dataset/dataset-of-global-religious-composition-estimates-for-2010-and-2020/). Identify the edition, language, denomination or tradition, scope, and exact news and text rights. A scripture corpus for a Briefsona-created daily selection is a fallback, not a publisher's daily endpoint. Modern English translations and audio may have different rights from original texts. Record exact credits and app-facing obligations for cleared scopes, and do not enable sources in production.

## Facts-first licensing review

Prioritize documented permission to collect only facts for Briefsona's original commercial reporting. Separately assess exact automatic access, minimum caching, and AI use; article republication rights are not required for independently written facts when the actual acquisition and use are supported. Keep broad content restrictions and production eligibility unchanged. Record narrower grants and exclusions in fact-gathering-reviews, rebuild the fact-gathering export and licensing audit, and report the counts of distinct available sources and endpoints.

For a newly cleared exact endpoint, add a dated scope under endpoint-reporting-reviews with both site/host terms and route policy, permitted factual fields, AI and credit conditions, and an explicit corroboration rule. Keep the full exact-route inventory, including blocked and unresolved endpoints, in endpoint-reporting-decisions.csv; never use the lower-level evidence view as the app allowlist. Rebuild and check that a source-wide prohibition that only limits article reuse does not by itself prohibit ordinary facts; uncertain automated access still means unresolved.
