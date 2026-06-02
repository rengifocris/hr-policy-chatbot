# HR Policy Chatbot Task Plan

Source spec: `docs/spec.md`

## Planning Rules

- Work on one task at a time.
- Each task should produce one reviewable outcome and one commit.
- Acceptance criteria describe observable results, not exact implementation steps.
- Keep V1 within the spec: no embeddings, vector database, document upload, auth, dashboards, or conversation memory.
- Verify each task before moving to the next one.
- Suggested branch: `feat/hr-policy-chatbot-mvp`.

## Tooling Assumptions

- Backend: Python, FastAPI, `pytest`, and a local `.venv` created with `python3 -m venv`.
- Frontend: Next.js, TypeScript, npm scripts, linting, and a lightweight component test setup when needed.
- Backend setup command after cloning or when dependencies change: `cd backend && python3 -m venv .venv && . .venv/bin/activate && python -m pip install -e ".[dev]"`.

## Phase 1: Backend Foundation

Milestone: a minimal backend exists, can be tested, and has the policy corpus available to code.

### Task 1: Backend App Foundation

**Context**

Create the initial FastAPI backend under `backend/`. This task establishes the backend project structure and a minimal app that can be imported and tested. It does not implement policy loading or LLM behavior yet.

**Acceptance Criteria**

- The backend exposes a health check that confirms the app is running.
- Backend tests can run from a clean checkout.
- Backend dependency/config files are present and do not contain secrets.

**Verify**

```bash
cd backend && . .venv/bin/activate && python -m pytest -q
```

**Suggested Commit**

```text
chore(backend): add FastAPI test foundation
```

### Task 2: Policy Corpus And Loader

**Context**

Add the approved markdown policy corpus under `policies/` and implement backend loading for those files. This task satisfies the spec's fixed policy filenames and creates the first real domain behavior.

**Acceptance Criteria**

- `policies/` contains the five required policy markdown files from the spec.
- The backend can load policy names and content from disk.
- Loader tests prove all required filenames are discovered and readable.

**Verify**

```bash
cd backend && . .venv/bin/activate && python -m pytest tests/test_policy_loader.py -v
```

**Suggested Commit**

```text
feat(backend): load checked-in HR policy documents
```

### Task 3: Answer Service Contract

**Context**

Create the backend service boundary that receives a question, uses loaded policy content, calls an LLM adapter, and returns the structured response contract from the spec. The LLM must be mocked in tests.

**Acceptance Criteria**

- Supported answers return `status: "answered"` with one or more valid source filenames.
- Not-found answers return `status: "not_found"` with `sources: []`.
- Off-topic answers return `status: "off_topic"` with `sources: []`.
- Unknown or hallucinated source filenames are not returned to the caller.
- Tests do not require a real model API key or network call.

**Verify**

```bash
cd backend && . .venv/bin/activate && python -m pytest tests/test_answer_service.py -v
```

**Suggested Commit**

```text
feat(backend): add structured policy answer service
```

### Task 4: Ask API Endpoint

**Context**

Expose the answer service through the FastAPI JSON endpoint defined in the spec: `POST /api/ask`.

**Acceptance Criteria**

- Valid answered, not-found, and off-topic requests return `200 OK` with `answer`, `sources`, and `status`.
- Missing or empty `question` returns `422 Unprocessable Entity`.
- LLM unavailable or not configured returns `503 Service Unavailable`.
- API tests use mocked service/model behavior and do not call a live model.

**Verify**

```bash
cd backend && . .venv/bin/activate && python -m pytest tests/test_ask_api.py -v
```

**Suggested Commit**

```text
feat(backend): expose policy question endpoint
```

## Phase 2: Frontend Experience

Milestone: employees can use a professional internal-support UI and see policy answers with sources.

### Task 5: Frontend App Foundation

**Context**

Create the Next.js frontend under `frontend/`. This task establishes the UI project and renders the initial internal support page shell without wiring the backend yet.

**Acceptance Criteria**

- The app renders a clean HR policy support page.
- The page includes a question input area, example prompt area, answer area, and source area.
- Frontend lint/build checks can run from a clean checkout.

**Verify**

```bash
cd frontend && npm run lint
```

**Suggested Commit**

```text
chore(frontend): add HR support app foundation
```

### Task 6: Frontend Question States

**Context**

Implement the client-side interaction states for asking a question. Use mocked responses or component-level tests; do not depend on the live backend yet.

**Acceptance Criteria**

- Empty state, loading state, answered state, not-found state, off-topic state, and error state are visible and distinct.
- Example prompts populate or submit useful policy questions.
- Sources are rendered clearly when present and hidden or empty when `sources: []`.

**Verify**

```bash
cd frontend && npm test -- --run
```

**Suggested Commit**

```text
feat(frontend): add policy question interaction states
```

### Task 7: Frontend Backend Integration

**Context**

Connect the frontend to the FastAPI backend using `NEXT_PUBLIC_API_BASE_URL`. This task turns the UI from a mocked experience into a real API client.

**Acceptance Criteria**

- The frontend sends `POST /api/ask` requests to the configured backend base URL.
- Successful `answered`, `not_found`, and `off_topic` responses render according to the spec.
- Backend/network errors render a user-friendly error state without exposing secrets.
- Browser code does not contain model API keys or provider credentials.

**Verify**

```bash
cd frontend && npm run lint && npm test -- --run
```

**Suggested Commit**

```text
feat(frontend): connect question flow to backend API
```

## Phase 3: Full-Stack Verification

Milestone: the local full-stack app works end-to-end against the checked-in policy corpus.

### Task 8: Local Full-Stack Smoke

**Context**

Run the backend and frontend together locally and verify the acceptance examples from `docs/spec.md`. This task should catch integration issues between the UI, API contract, policy corpus, and source attribution.

**Acceptance Criteria**

- Annual leave and sickness questions return `answered` with the expected policy source filenames.
- Holiday-destination question returns `off_topic` with `sources: []`.
- Pension question returns `not_found` with `sources: []` when no pension policy exists.
- The UI displays loading, answer, source, not-found, off-topic, and error behavior correctly in a browser.

**Verify**

```bash
cd backend && . .venv/bin/activate && python -m pytest -q
cd frontend && npm run lint && npm test -- --run
```

Manual browser smoke check:

```text
Start backend and frontend locally, open the frontend, and run the acceptance examples from docs/spec.md.
```

**Suggested Commit**

```text
test: verify full-stack HR policy question flow
```

### Task 9: Local Setup And Deployment Notes

**Context**

Document how to run, configure, test, and smoke-check the app. This task supports the spec's deployment-path requirement without adding deployment automation.

**Acceptance Criteria**

- README or docs explain backend setup, frontend setup, required environment variables, and local run commands.
- Example env files document required variables without secrets.
- Documentation includes the smoke-check questions from the spec.
- Deployment notes describe the minimal environment assumptions for running frontend and backend.

**Verify**

```bash
rg "NEXT_PUBLIC_API_BASE_URL|API key|smoke|backend|frontend" README.md docs backend frontend
```

**Suggested Commit**

```text
docs: add local setup and smoke-check guide
```

## Review Checklist Before Each Commit

- Does the diff match the current task only?
- Are acceptance criteria satisfied?
- Did the verify command run successfully?
- Did the task introduce anything listed as out of scope in `docs/spec.md`?
- Are secrets absent from code, docs, logs, and tests?
- Is the commit message specific to the task outcome?
