# Vibing Chatbot

Multilingual Gemini-based chatbot with rolling JSON memory.

## Run locally

1. Python 3.10+
2. Install deps:
```bash
pip install -r requirements.txt
```
3. Create `.env` at repo root:
```bash
GEMINIAPI=your_api_key
```
4. Start API:
```bash
uvicorn utils.main:app --reload
```
5. Open UI:
```
http://127.0.0.1:8000/ui
```

## Endpoints
- `GET /health`
- `POST /chat` { prompt }
- `POST /memory/reset`

## Notes
- Memory stored in `data/memory.json` (ignored by git).
- UI supports Markdown, theme toggle, and loader.

