# Educational AI Assistant API

FastAPI service for an educational AI assistant backed by Ollama.

## Features

- Health endpoint for API and Ollama readiness.
- Blocking chat endpoint for JSON responses.
- Streaming chat endpoint for CLI or frontend streaming.
- Environment-based configuration for hosting.
- CLI smoke-test client in `test.py`.

## Project Files

- `app.py` - FastAPI application and HTTP routes.
- `client.py` - Ollama client wrapper.
- `service.py` - AI assistant service logic.
- `config.py` - system prompt and environment configuration.
- `test.py` - real CLI client for calling the running API.
- `requirements.txt` - Python dependencies.

## Requirements

- Python 3.10+
- Ollama running and reachable from the API server
- The configured Ollama model pulled locally or available on the Ollama host

Pull the default model:

```powershell
ollama pull qwen2.5:7b
```

## Local Setup

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\activate
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Copy environment variables:

```powershell
copy .env.example .env
```

Start the API:

```powershell
uvicorn app:app --reload
```

Open the docs:

```text
http://127.0.0.1:8000/docs
```

## API Endpoints

### `GET /`

Returns basic API status.

### `GET /health`

Checks whether the API can reach Ollama.

Example:

```powershell
curl http://127.0.0.1:8000/health
```

### `POST /chat`

Returns a full JSON response after generation completes.

Example:

```powershell
curl -X POST http://127.0.0.1:8000/chat `
  -H "Content-Type: application/json" `
  -d "{\"query\":\"Explain photosynthesis\"}"
```

### `POST /chat/stream`

Streams generated text as plain text.

Example:

```powershell
curl -N -X POST http://127.0.0.1:8000/chat/stream `
  -H "Content-Type: application/json" `
  -d "{\"query\":\"Create a quiz about gravity\"}"
```

## CLI Usage

Start the API first, then run:

```powershell
python test.py --health
python test.py Explain photosynthesis
python test.py --no-stream Explain gravity
python test.py
```

Running `python test.py` with no query opens interactive chat mode.

## Environment Variables

| Name | Default | Description |
| --- | --- | --- |
| `OLLAMA_HOST` | `http://localhost:11434` | Ollama server URL. |
| `OLLAMA_MODEL` | `qwen2.5:7b` | Model used for chat completions. |
| `OLLAMA_TEMPERATURE` | `1.0` | Generation temperature. |
| `ALLOWED_ORIGINS` | `*` | Comma-separated CORS origins. |

## Hosting

Run the production server with:

```bash
uvicorn app:app --host 0.0.0.0 --port ${PORT:-8000}
```

For platforms that support a `Procfile`, this repository includes:

```text
web: uvicorn app:app --host 0.0.0.0 --port $PORT
```

Set `OLLAMA_HOST` to the reachable Ollama server URL in your hosting provider. If Ollama is running on a different machine, ensure the network and firewall allow access.

## Notes

The API is stateless per request. If you need persistent multi-turn chat sessions across HTTP requests, add a session ID and store conversation history in a database or cache.
