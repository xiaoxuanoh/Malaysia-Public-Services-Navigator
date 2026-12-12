# Project specification: Malaysian public-service information navigator

## Coursework purpose

This is a prototype for PSP301 Coursework 2, due 9 December 2026. The report must discuss the proposed model's privacy, explainability, fairness, transparency, security, and ethical risks; connect the design to social benefit; and explain a technically plausible framework. The prototype is intended to produce evidence and evaluation results for the report. It is not intended for submission as a finished public application.

## Problem and proposed contribution

People may need to search across multiple Malaysian government departments and service portals to understand which service is relevant, what published conditions apply, and where to continue. The proposed navigator acts like an information counter: a person describes a public-service question in ordinary language; the system routes it to relevant official information, presents a concise source-linked explanation, and directs the person to the responsible agency or official portal.

The proposed contribution is an evidence-grounded, multilingual, privacy-minimizing retrieval workflow across a small set of public sources. It does not claim that existing services lack particular features unless those features have been directly verified. Its social benefit is a design hypothesis to evaluate: clearer, multilingual source navigation may reduce search friction, but a small prototype cannot establish real-world take-up or impact.

## Intended users and language

- General members of the public seeking published service information.
- MVP languages: Malay, Chinese, and English. Tamil is out of scope for this version.
- Treat Chinese script as an implementation setting; use Simplified Chinese initially unless the user specifies otherwise.
- Do not require a profile, login, or personal details. The interface is not a substitute for in-person, telephone, or assisted help.

## Scope

### In scope

- Free-text public information questions.
- Service/agency routing over a curated source collection.
- Retrieval of official source passages and concise summaries with citations.
- Direct links to official eligibility information, application portals, contact channels, or public procedures.
- A locally run text interface for manual exploration.
- Repeatable offline evaluation of information retrieval, with explicit limitations.

### Out of scope

- Making official eligibility decisions or estimating a user's eligibility from personal details.
- Asking for or storing identity, income, address, medical, financial-account, or application data.
- Payment processing, completing forms, submitting applications, or accessing government user accounts.
- Medical diagnosis or individualized medical advice.
- An LLM API or an uncited generative answer.
- Public deployment, voice input, authentication, and a production-grade automatic crawler unless separately approved.

## Initial service areas

| Area | Example intent | Authority boundary |
|---|---|---|
| Education | Find school assistance information and official guidance | KPM or the agency named by the source |
| Transport | Find information about a transport service such as My50 | MOT or the responsible transport operator/agency |
| Finance and assistance | Understand published SARA/MyKasih or subsidy guidance | MOF and the named implementing agency |
| Health access | Find public instructions for a health service or appointment | MOH/MySejahtera or the named health provider |
| Social welfare | Find JKM assistance information and application instructions | JKM or the named state/implementing office |
| Optional local-authority route | Find which PBT handles a parking compound and where its public instructions are | The issuing PBT; do not route as MOT or assume a single national process |

These are source-collection areas, not claims that any current scheme is open or that a user qualifies. Verify current conditions and source dates before presenting details.

## User journey

1. User selects a language and types a question without entering personal information.
2. The system detects or uses the selected language and searches the corresponding curated corpus; cross-language retrieval may be explored if supported and evaluated.
3. It ranks relevant source passages and associated agencies.
4. It shows a short template-based explanation using retrieved evidence, with agency, title, URL, and checked date.
5. It gives a next step that links to the official source or contact route; it never performs the official action.
6. If evidence is insufficient, conflicting, stale, or out of scope, it says so and abstains from a specific answer.

## Technical mechanism

1. **Source registry:** reviewed allowlist and metadata for official public pages/documents.
2. **Ingestion:** manually triggered extraction of public text; record failures and source changes.
3. **Cleaning and chunking:** preserve headings and enough context for each passage; attach source metadata to every chunk.
4. **Indexing:** keyword index plus optional local multilingual embeddings for semantic retrieval. No remote LLM calls.
5. **Retrieval:** rank candidate chunks and enforce a confidence/abstention threshold chosen through evaluation.
6. **Response:** deterministic/template-based output composed from retrieved text, citations, and links; do not add uncited policy assertions.
7. **Interface:** minimal local browser interface for entering questions and inspecting results.
8. **Evaluation:** fixed benchmark compares retrieval methods and examines error/fairness patterns.

For a small corpus, SQLite or structured local files are enough. A hosted database or dedicated vector database is not required unless implementation evidence shows a real need.

## Responsible design requirements

- **Privacy:** do not collect profiles or personal facts; do not persist user queries by default. If logs are needed for evaluation, use synthetic benchmark queries and omit identifiers.
- **Security:** allowlisted domains; safe document parsing; no execution of retrieved content; size/time limits; avoid unsafe rendering; keep dependencies minimal; no secrets; document source-poisoning and stale-content risks.
- **Explainability:** show why a result was returned through matched source passage, agency, title, and retrieval method; distinguish published criteria from system decisions.
- **Fairness:** compare retrieval results across Malay, Chinese, and English and across service areas; review phrasing/translation and source coverage; report unequal performance and missing language sources instead of concealing it.
- **Transparency:** disclose that this is a student prototype, list its source coverage and checked dates, identify retrieval limitations, and provide an abstention path.
- **Human oversight:** scraped changes are flagged for review before trusted index content is updated. Refresh is manual for the MVP.

## Success criteria

- A user can type a question and inspect useful official sources in the local interface.
- Source attribution and checked dates are visible for every retrieved item.
- The system abstains when it cannot support a reliable answer.
- The evaluation is reproducible and reports actual per-language/per-area retrieval results and errors.
- The report distinguishes prototype evidence from broader assumptions about social benefit.
