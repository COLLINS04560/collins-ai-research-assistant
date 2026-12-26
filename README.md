# Collins AI Research Assistant

A portfolio project demonstrating a research-assistant workflow with a responsive browser UI, FastAPI backend, and optional OpenAI-compatible LLM integration.

## Features

- Turn a research topic into a structured brief.
- Generate an overview, key themes, research questions, suggested next steps, and search phrases.
- Transparent demo mode works without an API key; it does not pretend demo output is live research or verified citations.
- Optional LLM mode through an OpenAI-compatible chat-completions API.
- Health endpoint, input validation, CORS configuration, and clear error states.

## Architecture

- `frontend/`: static HTML, CSS, and JavaScript. Deploy this folder to Netlify.
- `backend/`: Python FastAPI API. Deploy this folder to Render.

The repository root `.python-version` pins the Render backend to Python 3.12.11 for reproducible builds.

## Run locally

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

The API runs at `http://localhost:8000`; interactive API docs are at `/docs`.

### Frontend

Serve `frontend/` with any static file server, for example:

```bash
cd frontend
python -m http.server 5500
```

Open `http://localhost:5500` and set the API URL in the interface to `http://localhost:8000`.

## Configure a real LLM

Set these environment variables on Render:

- `OPENAI_API_KEY`: secret API key for your chosen compatible provider.
- `OPENAI_MODEL`: model identifier supported by that provider.
- `OPENAI_BASE_URL`: optional API base URL; defaults to `https://api.openai.com/v1`.
- `ALLOWED_ORIGINS`: comma-separated allowed frontend origins, e.g. your Netlify URL. Defaults to `*` for easy initial demo setup; restrict this in production.

Without `OPENAI_API_KEY`, the backend uses clearly labelled demo mode. Never commit API keys to GitHub or put them in frontend JavaScript.

## Deploy

### Render backend

Create a new Web Service from this repository, set the root directory to `backend`, runtime to Python, build command to `pip install -r requirements.txt`, and start command to `uvicorn main:app --host 0.0.0.0 --port $PORT`. Add the environment variables above as needed. The health endpoint is `/health`.

### Netlify frontend

Import the GitHub repository into the Netlify site created for this project. The root `netlify.toml` sets the build base to `frontend` and publishes `.` with no build command. The frontend is preconfigured to use `https://collins-ai-research-assistant-api.onrender.com`; users can override the API URL in the interface.

## API

- `GET /health` — service status and whether LLM mode is configured.
- `POST /api/research` — accepts `{ "topic": "..." }` and returns a structured research brief.

## Responsible-use note

AI-generated research briefs are starting points, not verified scholarship. Check original publications and sources before relying on claims or citations. Demo mode uses deterministic illustrative content and does not browse the web.

## License

MIT
