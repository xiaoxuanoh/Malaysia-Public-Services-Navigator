# Data and evaluation plan

## Data collection principles

- Use only public information from a reviewed allowlist of official Malaysian government and agency sources.
- Do not crawl entire domains. Start with a compact, manually checked list covering the service areas in `PROJECT_SPEC.md`.
- Do not access login-only pages, personal records, private APIs, forms that contain user submissions, or pages behind technical controls.
- Use a respectful, manually triggered process. Do not claim that the index self-updates in real time.
- Record source title, agency, canonical URL, language, page/document type, retrieval/check date, content hash, extraction status, and notes.
- Keep a local source snapshot or extracted text for reproducibility where permitted and appropriate. Link back to the official source in results.
- When text changes, mark it for human review before replacing the trusted corpus. If parsing is unreliable, use a reviewed public document/text copy or leave that source out.
- Do not infer that an old page describes current eligibility. Surface the checked date and direct users to the agency for confirmation.

## Suggested initial source inventory

The following are target agencies and information types, not pre-verified URLs or current policy claims. During an approved build, Codex should locate and verify the exact official source pages and report which ones are accessible.

| Service area | Target source | Information to collect | Example user question |
|---|---|---|---|
| Education | KPM | Public school-assistance descriptions, target group, conditions, application route/contact | “Where can I find official information about school assistance for pupils?” |
| Transport | MOT or responsible transport agency/operator | My50 or another selected public transport service: published terms, route, and official next step | “Where can I check the official My50 pass information and how to apply?” |
| Finance/assistance | MOF and named implementing agency | SARA/MyKasih or one selected subsidy: published rules, official checking route, and help contact | “Where can I read the official SARA/MyKasih conditions and how do I check them?” |
| Health access | MOH/MySejahtera or named provider | Public appointment/service instructions and official support route | “How do I find the official instructions for managing a health appointment?” |
| Social welfare | JKM | Public assistance descriptions, general application steps, responsible office/contact | “What JKM assistance information is available and where do I find application guidance?” |
| Optional local authority | Relevant PBT | Official process for identifying the issuing authority and finding compound information/payment instructions | “I received a parking compound; where do I find the issuing council’s official instructions?” |

Do not present the example questions as facts about program availability. They are test intents to be answered only from verified sources. Parking compounds are handled by the issuing local authority, not automatically by MOT.

## Benchmark design

- Target at least 45 in-scope queries: 5 service areas × 3 languages × 3 natural phrasings.
- Add a separate small set of ambiguous, unsupported, or out-of-scope queries to test whether the system abstains instead of guessing.
- Store benchmark rows in CSV or JSONL with: `query_id`, `language`, `service_area`, `query_text`, `expected_agency`, `acceptable_source_ids`, `intent`, and `review_notes`.
- Use human-reviewed Malay, Chinese, and English wording. Machine translation may help draft variants but must not be treated as validated ground truth.
- Keep query variants meaning-equivalent while allowing natural language variation. Include direct questions, colloquial phrasing, and a small number of spelling/wording variations if review is possible.
- Keep development examples separate from the held-out evaluation set where the number of reviewed questions permits. Document the split and avoid tuning thresholds on held-out results.

## Retrieval comparison

Compare two methods on exactly the same benchmark and source snapshot:

1. **Keyword baseline:** token/term matching over indexed passages.
2. **Semantic retrieval:** a local multilingual embedding model, if it runs reliably on the available machine. A small model such as `intfloat/multilingual-e5-small` is a candidate; confirm its actual availability and use the model's documented query/document formatting. Do not make an external LLM API call.

If the embedding model cannot be used locally within the time or machine constraints, keep the keyword baseline and document the limitation; do not claim semantic retrieval was evaluated.

## Metrics and error review

- **Recall@1:** fraction of queries where an acceptable source is ranked first.
- **Recall@3:** fraction of queries where at least one acceptable source appears in the top three.
- **Mean reciprocal rank (MRR):** average reciprocal rank of the first acceptable source; report only if ranking labels are consistently reviewed.
- Break down Recall@1/Recall@3 by language and service area. Include sample counts beside percentages.
- For out-of-scope queries, report the number correctly abstained from and the number that produced unsupported matches. Define the abstention threshold before reporting results.
- Count inaccessible sources and extraction failures. These are data coverage limitations, not retrieval successes.
- Manually inspect representative errors: wrong agency, relevant source absent, language mismatch, stale/conflicting content, or semantically plausible but incorrect retrieval.
- Do not report a single aggregate score without language- and area-level results; small samples should be described as exploratory.

## Output artifacts after build approval

- Local source registry and extracted corpus with metadata.
- Reviewed benchmark CSV/JSONL and documented translation/gold-label review.
- Per-query evaluation CSV containing method, rank, retrieved source IDs, relevance outcome, and abstention outcome.
- Concise Markdown results summary containing corpus/source date, methods, metrics, language/area breakdowns, error examples, and limitations.
- Instructions for manual source refresh, running the local interface, and reproducing evaluation.

## Interpretation limits for the coursework report

The results can support claims about retrieval and source-routing performance on this small benchmark. They cannot by themselves establish generated-answer correctness, official eligibility accuracy, user comprehension, accessibility benefits, fairness in real deployments, increased benefit uptake, poverty reduction, or measured social impact. Describe those as design goals or hypotheses unless separately evaluated.
