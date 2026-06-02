# HR Policy Chatbot Agent Instructions

## Backend Tooling

- Use `python3 -m venv` with `backend/.venv` for backend work.
- Install backend dependencies with `cd backend && . .venv/bin/activate && python -m pip install -e ".[dev]"`.
- Run backend tests with `cd backend && . .venv/bin/activate && python -m pytest -q`.
- Do not assume `uv` is installed for this repository.

## Scope

- Follow `docs/spec.md` and `docs/plan.md`.
- Keep V1 simple: no embeddings, vector database, document upload, authentication, dashboards, or conversation memory.
