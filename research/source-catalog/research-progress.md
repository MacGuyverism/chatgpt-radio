# Research progress

Counts are from the SQLite snapshot. Verified means usable data was checked, not clearance to use it commercially.

| Metric | Count |
|---|---:|
| Unique sources cataloged | 180 |
| Endpoint-verified sources | 147 |
| Commercially approved | 1 |
| Conditionally approved | 37 |
| Licensing review required | 128 |
| Prohibited | 14 |
| Paid only | 0 |
| Unavailable | 0 |
| Endpoint verified, excluding known prohibited/paid/unavailable | 136 |
| Production eligible | 0 |
| Endpoint verified and documented scoped rights | 38 |

## Verified source coverage

Category counts overlap. Geographic counts reflect explicit submitted coverage records, not inferred coverage.

| Segment | Verified sources |
|---|---:|
| Astronomy & Space | 4 |
| Business News | 33 |
| Cybersecurity | 1 |
| Daily Detour | 8 |
| Entertainment | 1 |
| Financial Markets | 18 |
| Health & Medicine | 12 |
| History | 15 |
| Interesting Facts | 13 |
| International News | 17 |
| Local News | 29 |
| National News | 18 |
| Personal Finance | 6 |
| Politics | 36 |
| Positive News | 9 |
| Regional News | 42 |
| Religion & Faith | 1 |
| Science | 17 |
| Sports | 1 |
| Technology | 8 |
| Weather | 7 |

| Country / subdivision | Verified sources |
|---|---:|
| AU / (no subdivision) | 1 |
| AU / AU-NSW | 1 |
| CA / (no subdivision) | 9 |
| GB / (no subdivision) | 3 |
| GB / GB-ENG | 1 |
| GB / GB-LND | 1 |
| US / (no subdivision) | 53 |
| US / US-AZ | 1 |
| US / US-CO | 1 |
| US / US-CT | 7 |
| US / US-MA | 10 |
| US / US-MD | 1 |
| US / US-MN | 1 |
| US / US-NJ | 1 |
| US / US-NY | 1 |
| US / US-OR | 1 |
| US / US-PA | 1 |
| US / US-RI | 53 |
| US / US-WA | 1 |

## Structured endpoints

| Provider | Endpoint | Status |
|---|---|---|
| Archives of American Art | <https://smithsonian-open-access.s3-us-west-2.amazonaws.com/metadata/edan/aaa/00.txt> | VERIFIED |
| Art Institute of Chicago | <https://api.artic.edu/api/v1/artworks?limit=2> | VERIFIED |
| Bank of Canada | <https://www.bankofcanada.ca/valet/observations/FXUSDCAD/json?recent=3> | VERIFIED |
| Cleveland Museum of Art | <https://openaccess-api.clevelandart.org/api/artworks/?cc0&limit=2> | VERIFIED |
| ClinicalTrials.gov | <https://clinicaltrials.gov/api/v2/studies?pageSize=3&fields=NCTId%2CBriefTitle%2CStudyType%2CStudyFirstPostDate> | VERIFIED |
| Colorado Information Marketplace | <https://data.colorado.gov/resource/2cpa-vbur.json?%24limit=3> | VERIFIED |
| Commodity Futures Trading Commission | <https://publicreporting.cftc.gov/resource/gpe5-46if.json?%24order=report_date_as_yyyy_mm_dd%20DESC&%24limit=3> | VERIFIED |
| Cooper Hewitt, Smithsonian Design Museum | <https://raw.githubusercontent.com/cooperhewitt/collection/master/objects/187/042/35/18704235.json> | VERIFIED |
| Crossref | <https://api.crossref.org/works?rows=3&sort=published&order=desc&select=DOI,title,published,type> | VERIFIED |
| Environment Agency (England) | <https://environment.data.gov.uk/flood-monitoring/id/floods?_limit=5> | VERIFIED |
| Environment and Climate Change Canada | <https://api.weather.gc.ca/collections/aqhi-forecasts-realtime/items?limit=2&f=json> | VERIFIED |
| Federal Deposit Insurance Corporation | <https://api.fdic.gov/banks/failures?fields=NAME,CITY,ST,CERT,FAILDATE&sort_by=FAILDATE&sort_order=DESC&limit=3&format=json> | VERIFIED |
| Federal Emergency Management Agency | <https://www.fema.gov/api/open/v2/DisasterDeclarationsSummaries?$orderby=declarationDate%20desc&$top=5> | VERIFIED |
| Federal Register | <https://www.federalregister.gov/api/v1/documents.json?per_page=5> | VERIFIED |
| J. Paul Getty Museum | <https://data.getty.edu/museum/collection/object/c88b3df0-de91-4f5b-a9ef-7b2b9a6d8abb> | VERIFIED |
| Library of Congress | <https://www.loc.gov/collections/chronicling-america/?fo=json> | VERIFIED |
| Maryland State Highway Administration | <https://opendata.maryland.gov/resource/ts37-7nfd.json?%24limit=3> | VERIFIED |
| Massachusetts Education-to-Career Research and Data Hub | <https://educationtocareer.data.mass.gov/resource/a9ye-ac8e.json?%24limit=3> | VERIFIED |
| Museum of Modern Art | <https://media.githubusercontent.com/media/MuseumofModernArt/collection/main/Artworks.csv> | VERIFIED |
| National Gallery of Art | <https://raw.githubusercontent.com/NationalGalleryOfArt/opendata/main/data/objects.csv> | VERIFIED |
| National Highway Traffic Safety Administration | <https://api.nhtsa.gov/recalls/recallsByVehicle?make=acura&model=rdx&modelYear=2012> | VERIFIED |
| National Science Foundation | <https://api.nsf.gov/services/v1/awards.json?keyword=manufacturing&printFields=id,title,date&offset=1> | VERIFIED |
| National Vulnerability Database | <https://services.nvd.nist.gov/rest/json/cves/2.0?resultsPerPage=2> | VERIFIED |
| National Weather Service | <https://api.weather.gov/gridpoints/BOX/51,78/forecast> | VERIFIED |
| National Weather Service | <https://api.weather.gov/alerts/active?status=actual&area=RI> | VERIFIED |
| New Jersey Economic Development Authority | <https://data.nj.gov/resource/vipq-5gcu.json?%24limit=3> | VERIFIED |
| New York State Department of Labor | <https://data.ny.gov/resource/shc7-xcbw.json?%24limit=3> | VERIFIED |
| NSW Rural Fire Service | <https://www.rfs.nsw.gov.au/feeds/majorIncidents.json> | VERIFIED |
| Office for National Statistics | <https://api.beta.ons.gov.uk/v1/datasets?limit=2> | VERIFIED |
| Oregon Newsroom | <https://data.oregon.gov/resource/j8eb-8um2.json?%24limit=3> | VERIFIED |

## Milestone 1 verification

The initial verified discovery target is 100 distinct usable endpoint sources, excluding known prohibited, paid-only or unavailable workflows. This bar is separate from commercial-use clearance and production readiness.
- Endpoint verification: **136/100** excluding known disqualifiers.
- Technically verified and supported by scoped commercial-use evidence: **38**.
- [Editorial citation vs. automated use](integration/editorial-use.md) · [Source-level status matrix](exports/source-workflow-status.csv).


## Coverage gaps, blockers, next batch

See [coverage-gaps.csv](coverage-gaps.csv) and [licensing-review.csv](licensing-review.csv).
Local ZIP and radius need evidence of an editorial footprint. Do not estimate these from the publisher’s office.
Start with rural and smaller municipalities in Rhode Island and nearby states, classify actual editorial ownership, then continue across the United States.
Before production use, implement evidenced conditions and validate them separately. No source in this research snapshot is production-enabled.
