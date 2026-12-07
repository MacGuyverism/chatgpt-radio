# Dec. 7 Local News verification

Catalog scope only, with no change to the app or production.

## First verified local facts scopes

- **Seattle**: only permitted short-term non-construction street closures in the exact SDOT Open Data query. Excludes construction and live incidents. Validate dates, time zones and current advisory status before reporting; no raw storage.
- **Cambridge**: the exact PDDL FY2027 aggregate query provides budgeted operating revenue by fund. This is not actual revenue. Do not scrape the general city site. Verify context against the adopted budget; no raw storage.
- **Burrillville**: documented a municipal use of the existing RI Department of State exact Open Meetings RSS, which remains scoped to public body, meeting time and notice URL. The Dec. 7 sampled feed matched the Burrillville Planning Board notice once, at 7 p.m. Eastern on Dec. 7. [State notice](https://opengov.sos.ri.gov/OpenMeetingsPublic/OpenMeetingDashboard?EntityID=353&MeetingID=1096183&subtopmenuId=201) and the [revised town agenda](https://www.burrillvilleri.gov/AgendaCenter/ViewFile/Agenda/_12072026-479) corroborate the date through manual inspection. That agenda revision also demonstrates why a stale town listing is not sufficient to assert something remains on an agenda. No automatic retrieval or ingestion of agendas, descriptions, applications, contacts or private records. This is not comprehensive local reporting.

The [state export](exports/local-news-by-state.csv) counts only documented municipal/county scope, not imputed radii. The first pass tallies verified newsroom candidates separately from civic sources. Newsroom access observed during research is not permission for automated commercial reporting; no new newsroom listing was approved. Full credits, conditions and current exact decisions appear in the [endpoint decision register](exports/endpoint-reporting-decisions.csv).

## Original review queue

The original 179 endpoint IDs remain in the [baseline](exports/2026-12-06-unresolved-baseline.csv). This batch published five additional dated reviews for those same IDs (four not available and one remains unresolved). New endpoints do not change the original cohort denominator.
