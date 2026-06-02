# HR Policy Chatbot Spec

## What

Build a small internal HR policy Q&A application for employees at a mid-sized company. Employees ask plain-English policy questions in a web UI and receive concise answers grounded only in approved markdown policy documents checked into the repository. The first version is intentionally simple so the project can focus on professional agentic delivery: spec, tasks, implementation, tests, review, and deployment.

## V1 Decisions

- The first implementation uses FastAPI for the backend and Next.js with TypeScript for the frontend.
- Policy documents live in `policies/` as markdown files.
- The backend calls one server-side LLM provider using an environment variable for the API key.
- Retrieval is direct loading of the small local markdown corpus. The backend may include the full corpus in the prompt for V1; it must not add embeddings, vector search, chunking, reranking, or a document index.
- The app answers one question at a time and does not preserve conversation memory.
- The frontend calls the FastAPI backend through a configurable `NEXT_PUBLIC_API_BASE_URL`. Do not add a Next.js API proxy for V1.

## Requirements

### Functional Requirements

- FR-01: The repository must contain a small approved HR policy corpus with these files: `annual-leave-policy.md`, `sickness-absence-policy.md`, `parental-leave-policy.md`, `remote-working-policy.md`, and `expenses-travel-policy.md`.
- FR-02: The backend must load approved markdown policy documents from `policies/` at request time or application startup.
- FR-03: The backend must expose a JSON API endpoint that accepts a policy question as plain text in a `question` field.
- FR-04: The backend must validate question input and reject empty, missing, or invalid requests with a predictable error response.
- FR-05: The backend must answer supported HR policy questions using only the loaded policy content.
- FR-06: Every supported answer must include one or more source policy document names used to produce the answer.
- FR-07: If the loaded documents do not contain enough information to answer, the system must return `status: "not_found"`, say it does not know based on the available policy documents, and return `sources: []`.
- FR-08: If the user asks an off-topic question, the system must return `status: "off_topic"`, politely refuse, explain that it only answers questions about available HR policies, and return `sources: []`.
- FR-09: The frontend must provide a clean internal support-style page with a question input, example prompts, answer display, and visible source attribution.
- FR-10: The frontend must show clear empty, loading, success, unsupported-question, off-topic, and error states.
- FR-11: Browser code must not expose model API keys or provider credentials.
- FR-12: The backend response must always include `answer`, `sources`, and `status` fields for valid requests.
- FR-13: The backend must validate returned source names against the loaded policy filenames before returning a response. Unknown or hallucinated source names must not be returned to the frontend.

### Non-Functional Requirements

- NFR-01: The first version must remain small enough to run locally as a full-stack development app.
- NFR-02: Secrets must be provided through server-side environment variables and must not be committed to the repository.
- NFR-03: The UI should feel like a useful internal tool, with clear layout, readable answers, and source names that are easy to scan.
- NFR-04: Backend behavior should be deterministic enough to test by mocking the LLM boundary.
- NFR-05: The implementation should prefer simple, explicit code over premature RAG infrastructure.

## Design

### Application Shape

- Frontend: Next.js with TypeScript in `frontend/`. Provides the employee-facing question form, example prompts, loading/error states, answer rendering, and source display.
- Backend: FastAPI in `backend/`. Owns request validation, policy document loading, LLM prompting, response shaping, and error handling.
- Policy corpus: Markdown files checked into `policies/`.
- LLM integration: Server-side only. The backend sends the employee question and the loaded policy corpus to the model and asks it to answer only from that content.
- Frontend/backend connection: The frontend reads `NEXT_PUBLIC_API_BASE_URL` and calls the FastAPI `/api/ask` endpoint directly.

### API Contract

Initial endpoint:

```text
POST /api/ask
```

Request:

```json
{
  "question": "How many days of annual leave do I get?"
}
```

Response for a supported answer:

```json
{
  "answer": "Full-time employees receive 25 days of annual leave per year, plus public holidays.",
  "sources": ["annual-leave-policy.md"],
  "status": "answered"
}
```

Response when the answer is not found:

```json
{
  "answer": "I do not know based on the HR policy documents available to me.",
  "sources": [],
  "status": "not_found"
}
```

Response for off-topic questions:

```json
{
  "answer": "I can only answer questions about the HR policy documents available to me. Please ask a question about company policy.",
  "sources": [],
  "status": "off_topic"
}
```

HTTP behavior:

- `200 OK` for valid requests that return `status: "answered"`, `status: "not_found"`, or `status: "off_topic"`.
- `422 Unprocessable Entity` for invalid request payloads, including missing or empty `question`.
- `500 Internal Server Error` for unexpected backend failures.
- `503 Service Unavailable` when the LLM provider is unavailable or not configured.

### Acceptance Examples

| Question | Expected Status | Expected Sources |
| --- | --- | --- |
| How many days of annual leave do I get? | `answered` | `annual-leave-policy.md` |
| What happens if I am off sick for more than a week? | `answered` | `sickness-absence-policy.md` |
| Can I work remotely from another country? | `answered` or `not_found`, depending on policy text | `remote-working-policy.md` or `[]` |
| Can you help me pick a holiday destination? | `off_topic` | `[]` |
| What is the company pension contribution? | `not_found` if no checked-in policy covers pensions | `[]` |

### Data Flow

1. Employee enters a question in the frontend.
2. Frontend sends the question to the backend API.
3. Backend validates the request.
4. Backend loads the approved markdown policy documents.
5. Backend includes the small approved policy corpus in the model prompt for V1.
6. Backend calls the LLM with instructions to answer only from the provided policy content.
7. Backend returns a structured response with `answer`, `sources`, and `status`.
8. Frontend renders the answer and source attribution.

### Technical Decisions

- Use markdown files on disk for policy content because the brief explicitly excludes upload flows, embeddings, vector databases, and complex RAG infrastructure.
- Use a structured backend response so the frontend can render unsupported and off-topic states without parsing free-form model output.
- Keep the LLM provider behind a backend boundary so secrets never reach browser code.
- Mock the LLM boundary in backend tests so core behavior can be verified without network calls or model nondeterminism.
- Include the full small policy corpus in the prompt for V1 to avoid inventing retrieval infrastructure before the project needs it.
- Validate model-returned source filenames against the loaded corpus to prevent source hallucination from reaching users.

## Testing Strategy

- Unit test policy document loading: discovers expected markdown files, reads content, and returns document names with text.
- Unit test request validation: empty, missing, and invalid questions produce predictable errors.
- Backend API tests with FastAPI test client: supported question, unknown-in-documents question, and off-topic question return the expected `status`, `answer`, and `sources` shape.
- LLM integration tests should mock the model call and verify the prompt receives policy content plus the employee question.
- Source validation tests should verify hallucinated or unknown source filenames are removed or rejected before the response is returned.
- Frontend verification should cover the main user flow: enter a question, submit, see loading state, see answer, and see source attribution.
- Manual browser smoke check should verify example prompts, error handling, and off-topic behavior once the UI exists.

## Out Of Scope

- Embeddings, vector search, chunking pipelines, rerankers, pgvector, or any separate vector database.
- Document upload or admin document management UI.
- Authentication, authorization, roles, or employee-specific policy entitlements.
- Conversation history, follow-up question memory, or per-user sessions.
- Analytics dashboards, evaluation dashboards, or production-grade observability.
- Slack, Teams, HRIS, or other external integrations.
- Multi-company or multi-tenant support.
- Editing, generating, or approving HR policies inside the application.
- Answering questions outside the checked-in HR policy corpus.
- Deployment automation beyond a documented path and basic smoke checks.
