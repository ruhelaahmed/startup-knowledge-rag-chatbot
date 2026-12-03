# Startup Knowledge RAG Chatbot

FastAPI RAG chatbot over scraped startup/blog knowledge using Qdrant, Hugging Face embeddings, and Gemini.

## Features
- Clean, modular project structure ready for local development
- Environment-based configuration (secrets kept out of source control)
- Practical reference implementation you can extend for production use

## Tech Stack
Python, FastAPI, Qdrant, Hugging Face, Gemini

## Getting Started
### Python
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## Configuration
Create a local `.env` for API keys and connection strings as required by the application. Do not commit secrets.

## Repository Hygiene
- No CI/CD pipelines are included in this repository
- Runtime artifacts (`node_modules`, `venv`, caches, sessions) are gitignored
- Replace placeholder credentials before running integrations

## License
This project is provided as source code for portfolio and development use. Add an explicit license file if you plan to redistribute.
