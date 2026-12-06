# Research progress

Counts are from the SQLite snapshot. Verified means usable data was checked, not clearance to use it commercially.

| Metric | Count |
|---|---:|
| Unique sources cataloged | 111 |
| Endpoint-verified sources | 75 |
| Commercially approved | 1 |
| Conditionally approved | 22 |
| Licensing review required | 75 |
| Prohibited | 13 |
| Paid only | 0 |
| Unavailable | 0 |
| Endpoint verified, excluding known prohibited/paid/unavailable | 65 |
| Production eligible | 0 |

## Verified source coverage

Category counts overlap. Geographic counts reflect explicit submitted coverage records, not inferred coverage.

| Segment | Verified sources |
|---|---:|
| Astronomy & Space | 3 |
| Business News | 21 |
| Cybersecurity | 1 |
| Daily Detour | 3 |
| Entertainment | 1 |
| Financial Markets | 9 |
| Health & Medicine | 7 |
| History | 6 |
| Interesting Facts | 5 |
| International News | 2 |
| Local News | 20 |
| National News | 9 |
| Personal Finance | 4 |
| Politics | 25 |
| Positive News | 2 |
| Regional News | 18 |
| Religion & Faith | 1 |
| Science | 10 |
| Sports | 1 |
| Technology | 5 |
| Weather | 4 |

| Country / subdivision | Verified sources |
|---|---:|
| CA / (no subdivision) | 1 |
| GB / (no subdivision) | 1 |
| US / (no subdivision) | 36 |
| US / US-CT | 2 |
| US / US-MA | 5 |
| US / US-MN | 1 |
| US / US-RI | 30 |

## Structured endpoints

| Provider | Endpoint | Status |
|---|---|---|
| Art Institute of Chicago | <https://api.artic.edu/api/v1/artworks?limit=2> | VERIFIED |
| Cleveland Museum of Art | <https://openaccess-api.clevelandart.org/api/artworks/?cc0&limit=2> | VERIFIED |
| Environment and Climate Change Canada | <https://api.weather.gc.ca/collections/aqhi-forecasts-realtime/items?limit=2&f=json> | VERIFIED |
| Federal Emergency Management Agency | <https://www.fema.gov/api/open/v2/DisasterDeclarationsSummaries?$orderby=declarationDate%20desc&$top=5> | VERIFIED |
| Federal Register | <https://www.federalregister.gov/api/v1/documents.json?per_page=5> | VERIFIED |
| Library of Congress | <https://www.loc.gov/collections/chronicling-america/?fo=json> | VERIFIED |
| National Vulnerability Database | <https://services.nvd.nist.gov/rest/json/cves/2.0?resultsPerPage=2> | VERIFIED |
| National Weather Service | <https://api.weather.gov/gridpoints/BOX/51,78/forecast> | VERIFIED |
| National Weather Service | <https://api.weather.gov/alerts/active?status=actual&area=RI> | VERIFIED |
| Office for National Statistics | <https://api.beta.ons.gov.uk/v1/datasets?limit=2> | VERIFIED |
| The Metropolitan Museum of Art | <https://collectionapi.metmuseum.org/public/collection/v1/objects/436535> | VERIFIED |
| U.S. Geological Survey | <https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/all_day.geojson> | VERIFIED |
| U.S. Securities and Exchange Commission | <https://data.sec.gov/submissions/CIK0000320193.json> | VERIFIED |
| U.S. Treasury Fiscal Data | <https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v2/accounting/od/debt_to_penny?sort=-record_date&page%5Bsize%5D=5> | VERIFIED |

## Coverage gaps, blockers, next batch

See [coverage-gaps.csv](coverage-gaps.csv) and [licensing-review.csv](licensing-review.csv).
Local ZIP and radius need evidence of an editorial footprint. Do not estimate these from the publisher’s office.
Start with rural and smaller municipalities in Rhode Island and nearby states, classify actual editorial ownership, then continue across the United States.
Before production use, implement evidenced conditions and validate them separately. No source in this research snapshot is production-enabled.
