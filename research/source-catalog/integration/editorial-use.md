# Editorial use and source permissions

Briefsona produces original reporting, not audio editions of someone else's articles. Evaluate the intended use of each **endpoint**, not just the publisher’s name. This is an editorial and engineering policy, not legal advice or a guarantee of permission.

## Keep these decisions separate

| Use | Decision rule |
| --- | --- |
| **Credit and link** | Name the publisher and link to the canonical public page when appropriate. This records provenance; it does not grant the right to fetch, copy, cache, analyze, or broadcast the publisher’s content. Follow any documented attribution format and do not imply endorsement. |
| **Report independently verified facts** | Verify the event, dates, amounts, or other facts against sources obtained through permitted methods. Write independently from the facts, in Briefsona’s own structure and language. Distinguish published claims, allegations and projections from confirmed results. An uncleared article may point editors to another lead; it is not an input to the production pipeline. |
| **Automatically retrieve or cache material** | Verify the rules for the exact URL, method, field set and purpose. Record rate limits, storage scope, and retention separately. Public access, an RSS feed, a successful HTTP response, or a permissive robots file is not a license for the commercial workflow. Never bypass a paywall, authentication or other access restriction. |
| **Send material to an AI system** | Separately verify that the permitted workflow supports analysis by the model provider, including any transfer or retention of source content. Permission to display or syndicate a feed does not by itself permit AI processing or training. Do not submit uncleared source text, images or audio to a model. |
| **Publish audio, captions and transcripts** | Verify the license covers the intended commercial output and any reuse it requires. Do not use copied prose, close paraphrases, copied selection or arrangement, logos, imagery, music, or publisher/broadcaster clips without an applicable rights basis. Do not equate the right to retrieve with the right to reproduce or distribute. |

The U.S. Copyright Office distinguishes underlying facts from the original expression used to convey them, and notes that some compilations are protectable. Attribution does not change that distinction. Fair use is case-specific; news reporting can qualify, but there is no blanket exception or safe word count. Do not automate a fair-use determination. Do not assume U.S. rules govern non-U.S. sources. [What Does Copyright Protect?](https://www.copyright.gov/help/faq/faq-protect.html) · [Copyright Basics, Circular 1](https://www.copyright.gov/circs/circ01.pdf) · [More Information on Fair Use](https://www.copyright.gov/fair-use/more-info.html)

## Catalog outcomes for Codex

- **Research reference only:** Keep publisher metadata, URLs and review notes. Record `REVIEW_REQUIRED` when terms are silent, unclear or incomplete, even if the source is technically verified. No automatic Briefsona production fetch, cache, model input or broadcast based on that endpoint. Use a separately cleared source to substantiate any lead.
- **Documented approval:** Record `APPROVED` only when official evidence supports the exact commercial path. Record `APPROVED_WITH_CONDITIONS` when that path is explicitly permitted subject to enforceable limits. Store the policy URL, date checked, exact endpoint, scope and controls; recheck terms before use. Keep production disabled until any required controls are implemented and verified.
- **Exclude from production:** Keep `PROHIBITED`, `PAID_ONLY`, or `UNAVAILABLE` records for audit and deduplication, not as fallback feeds. Do not bypass restrictions or substitute another endpoint without its own review. Escalate ambiguous rights or planned verbatim/asset reuse to the owner for qualified review.

**Example:** A newspaper reports a council vote. Record the newspaper link as a lead, then verify the vote and what it authorized against a cleared official source. Write the broadcast from the verified facts; do not pass the newspaper’s text to the model, read it aloud, or copy its framing. If the official endpoint is also uncleared, leave the item out of automated production.
