"""Export all 50 states plus DC from documented local coverage, not inferred ZIP reach."""
import csv

REGIONS = sorted("AK AL AR AZ CA CO CT DC DE FL GA HI IA ID IL IN KS KY LA MA MD ME MI MN MO MS MT NC ND NE NH NJ NM NV NY OH OK OR PA RI SC SD TN TX UT VA VT WA WI WV WY".split())

def write_local_news_by_state(db, output):
    summary = dict()
    for code, *counts in db.execute("""
        WITH local_sources AS (
            SELECT DISTINCT g.region_code, s.source_id, s.source_class, s.verification_status
            FROM geographic_coverage g
            JOIN sources s USING (source_id)
            JOIN source_categories c USING (source_id)
            WHERE c.category_id = 'local-news' AND g.country_code = 'US'
              AND g.geographic_evidence_url IS NOT NULL
              AND ((g.coverage_type = 'MUNICIPALITY' AND g.municipality_name IS NOT NULL)
                OR (g.coverage_type = 'COUNTY' AND g.county_name IS NOT NULL)
                OR (g.coverage_type = 'RADIUS' AND g.coverage_radius_km IS NOT NULL))
        )
        SELECT region_code, count(*),
               sum(verification_status = 'VERIFIED'),
               sum(source_class = 'NEWS'),
               sum(source_class = 'NEWS' AND verification_status = 'VERIFIED'),
               sum(source_class = 'GOVERNMENT'),
               sum(EXISTS (SELECT 1 FROM endpoint_reporting_decisions e
                           WHERE e.source_id = l.source_id AND e.reporting_status = 'AVAILABLE'))
        FROM local_sources l GROUP BY region_code
    """):
        summary[code] = counts
    with output.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(("region_code", "documented_local_providers", "verified_local_providers",
                         "newsroom_providers", "verified_newsroom_providers",
                         "government_providers", "facts_available_providers", "next_priority"))
        for region in REGIONS:
            code = "US-" + region
            counts = summary.get(code, [0] * 6)
            total, verified, news, verified_news, government, cleared = counts
            priority = ("Find first documented municipal or county coverage" if not total
                        else "Verify usable local listing" if not verified
                        else "Add independently operated local reporting and clear endpoint rights" if not verified_news and not cleared
                        else "Add rural and independent reporting" if not verified_news
                        else "Clear exact endpoint reporting permissions" if not cleared
                        else "Expand rural coverage and independently operated corroboration")
            writer.writerow((code, *counts, priority))
