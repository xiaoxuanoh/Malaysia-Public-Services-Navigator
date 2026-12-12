# Codex build prompt: Malaysian public-service information navigator

> **Approval status: NOT APPROVED TO BUILD.** This file is a prepared prompt for a later build session. The current authorization is to prepare documentation only. Do not start implementation until the user explicitly approves after reviewing a concrete plan.

## Copy-and-paste prompt for Codex

You are helping with a PSP301 Coursework 2 prototype. Read `AGENTS.md`, `PROJECT_SPEC.md`, and `DATA_AND_EVALUATION_PLAN.md` before acting.

### First response: planning only

Before creating or changing application code, installing dependencies, accessing/scraping source websites, or running the prototype:

1. Inspect the current folder and identify existing files and any relevant constraints.
2. Present a short, concrete build plan: proposed folder/file structure, technology choices, source-collection approach, evaluation approach, and estimated steps.
3. List any assumptions or blockers that materially affect implementation.
4. Ask the user for explicit approval to implement, then stop. Do not start implementation in the same turn as asking.

The user has not yet approved the build. A request to discuss, plan, or prepare a prompt is not build approval. Proceed only after an unambiguous instruction such as “I approve; start building the prototype.” If approval is limited, stay within that scope.

### Goal after approval

Build a small, local-only prototype that helps a user find and understand Malaysian public-service and assistance information across official agencies. It must let the user type a question and see source-backed information. Its purpose is to generate transparent, reproducible retrieval-evaluation results for a coursework report; it is not a production service.

### Product behavior

- Provide a minimal local browser interface, preferably Streamlit, opened on the user's computer. Do not build or deploy a public website or spend time on visual polish.
- Let a user select Malay, Chinese, or English and enter a free-text question.
- Show the best matching official source passages, agency, source title, URL, language, and date last checked. Make it easy to open the official source.
- Provide a short, fixed-format summary assembled from retrieved passages only. Every factual statement must be tied to a visible source. Do not invent policy details or answer from model memory.
- If retrieval is weak, sources conflict, a source is stale/unavailable, or the question is outside the source collection, say that the prototype could not verify an answer and direct the user to the relevant official source or contact channel when known. Do not guess.
- Do not request or store a user's name, ID number, income, address, health information, account credentials, or other personal data. Do not implement user profiles.
- Do not accept payments, process transactions, submit forms/applications, or make official eligibility decisions. It may explain published criteria and direct users to official checking/application channels; label any criteria summary as informational, not a decision.
- Include the previous parking-compound use case only as a routing/information example: identify that the issuing local authority (PBT) sets the instructions, and help locate its official checking/payment information. Never process payment. Keep it optional if it materially expands the MVP.
- The prototype may show voice input as a future extension, but do not implement voice unless the user explicitly approves it after the text MVP.

### Data collection and update behavior

- Collect information only from a reviewed allowlist of public, official Malaysian government or agency pages/documents. Prioritize source links verified by the user or official agency portals. Do not crawl the open web or entire government domains indiscriminately.
- Do not bypass access controls, CAPTCHAs, login pages, robots restrictions, or technical blocks. Do not scrape personal records, application forms, or user-specific pages. Use modest request rates and a clear, descriptive user-agent where appropriate.
- Save each source's agency, title, URL, language, page/document type, retrieved date, content hash, and extracted text. Preserve source text or snapshots locally only as needed for reproducibility and within reasonable copyright limits; the user-facing output should link to the original source and quote only short relevant passages.
- Detect extraction failures and changed content. A changed page must be marked for review; do not silently replace trusted indexed content or represent an automated scrape as validated policy. The initial MVP can use manually triggered refresh only.
- If a source is inaccessible, dynamic, or extraction is unreliable, record this and use a manually reviewed public document/text snapshot or omit it. Never fabricate extracted data.

### Technical approach

- No LLM API and no remote generative-AI calls. Clearly label the prototype as retrieval-based. A local multilingual embedding model may be used for semantic retrieval; it is not an LLM API. Keep it small enough for a student laptop and verify its availability before committing to it.
- Compare a simple keyword baseline with multilingual semantic retrieval. A multilingual sentence-embedding model such as `intfloat/multilingual-e5-small` is a candidate, not a hard dependency; use appropriate query/document prefixes if selected. If it cannot run reliably, document the limitation and provide a keyword fallback.
- Keep the system simple: structured local source files/SQLite are sufficient for a small corpus. Do not introduce a hosted database, vector database, authentication, cloud service, or paid API without asking first. If semantic vectors are few, local/in-memory storage is sufficient.
- Keep source acquisition, parsing/cleaning, indexing, retrieval, response formatting, UI, and evaluation as distinct modules so each can be inspected.
- Pin or record dependency versions, provide clear setup/run instructions, and ensure secrets are not required or committed.

### Source and service areas

Seed the collection with a small verified set of official sources across these five service areas:

1. Education: Ministry of Education (KPM), such as school assistance and where to find official application guidance.
2. Transport: Ministry of Transport/related official transport agencies, such as My50 information or another clearly transport-related service. Do not misclassify local-authority parking compounds as MOT services.
3. Finance/assistance: Ministry of Finance and the official SARA/MyKasih or relevant subsidy information sources.
4. Health: Ministry of Health/MySejahtera public instructions, such as appointment/service access information; no diagnosis or personal medical advice.
5. Social welfare: JKM assistance and application guidance.

Parking-compound directions belong to the relevant PBT/local authority and may be included as a clearly identified optional sixth route. Do not assume that one national payment process applies to every authority.

Do not assume any current policy details. Verify pages and dates during implementation; source-specific claims in the interface and evaluation set must be grounded in those pages.

### Evaluation deliverables

- Build a small manually reviewed benchmark, preferably at least 45 in-scope questions: 5 areas × 3 languages × 3 phrasings. Include a small separate out-of-scope/ambiguous set to check abstention. Expand only if reliable translations and gold labels can be reviewed in time.
- Each benchmark row should have an ID, language, query, expected agency, expected source/document or acceptable source set, intent, and notes. The gold source and translated phrasing must be reviewed; do not treat machine-generated translations as validated.
- Compare keyword and semantic retrieval on the same benchmark. Report at least Recall@1, Recall@3, and results broken down by language and service area. Also report out-of-scope abstention behavior, failed-source counts, and a short error analysis with examples.
- Save raw per-query results as CSV and a concise Markdown summary with method, data/source snapshot date, metrics, limitations, and representative errors. Calculate actual results from program output; never invent or estimate results.
- State clearly that these tests evaluate source retrieval/routing, not the accuracy of generated answers, policy eligibility, accessibility outcomes, or real-world impact.
- Keep an evaluation command separate from launching the interactive interface. Provide reproducible commands and explain any manual review needed.

### Acceptance checks after approval

The work is ready for review when:

1. The user can run the local interface, choose one of the three languages, type a question, and inspect ranked source-backed results.
2. No result claims an official eligibility decision, payment completion, or submitted application.
3. Every displayed result exposes its official source and checked date; weak matches produce an honest abstention.
4. Source ingestion uses only the allowlist and records extraction/update problems.
5. The evaluation compares keyword and semantic retrieval on the same reviewed benchmark and saves actual CSV/Markdown outputs.
6. Setup, data refresh, limitations, and evaluation instructions are documented.

Do not expand scope or add voice, accounts, personal profiles, a public deployment, an LLM API, or real-time automatic policy updates without asking the user first.
