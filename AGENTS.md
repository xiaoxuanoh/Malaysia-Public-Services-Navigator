# Working rules for the Malaysian Benefits and Public-Service Navigator

These instructions apply to work on the coursework prototype documented in this folder.

## Approval gate

- The user has authorized preparation of project documentation only. They have **not** authorized implementation of the prototype.
- Do not create application code, install packages, scrape/download datasets, run the prototype, or begin implementation until the user gives a clear, explicit approval to build.
- At the first step, inspect the existing project files and report a concise implementation plan, proposed files/dependencies, data-source approach, and any blockers. Then stop and ask for approval.
- A request to plan, prompt, review, or explain is not approval to build. Approval must clearly say to proceed with implementation/building.
- After approval, follow `CODEX_BUILD_PROMPT.md` and `PROJECT_SPEC.md`. If approval is limited to a phase, do only that phase.

## Project boundaries

- This is a local coursework prototype for evidence-backed information retrieval, not an official government service.
- No LLM API, no public deployment, no payment processing, no application submission, no collection of personal information, and no automated official eligibility decisions.
- Support Malay, Chinese, and English in the MVP. Treat Chinese script as a configurable assumption; use Simplified Chinese initially unless the user says otherwise.
- Keep source attribution visible and abstain when reliable official evidence is unavailable.
- The prototype's evaluation must measure retrieval performance. Do not describe it as validating generated-answer quality or real-world social impact.
