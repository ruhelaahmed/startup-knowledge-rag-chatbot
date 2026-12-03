# services/llm.py
import os
import json
import logging
import httpx
from typing import Optional

logger = logging.getLogger("services.llm")
logger.setLevel(logging.INFO)
if not logger.handlers:
    h = logging.StreamHandler()
    h.setFormatter(logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s"))
    logger.addHandler(h)

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "generic_http")
GEMINI_API_URL = os.getenv("GEMINI_API_URL")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

async def call_gemini(prompt: str, max_tokens: int = 512, temperature: float = 0.0) -> str:
    """
    Call Gemini 2.0 via HTTP with correct JSON payload.
    """
    if not GEMINI_API_URL:
        raise RuntimeError("GEMINI_API_URL not configured in env.")
    if not GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY not configured in env.")

    url = f"{GEMINI_API_URL}?key={GEMINI_API_KEY}"

    payload = {
        "contents": [
            {
                "parts": [
                    {
                        "text": prompt
                    }
                ]
            }
        ],
        "generationConfig": {
            "maxOutputTokens": max_tokens,
            "temperature": temperature
        }
    }

    headers = {
        "Content-Type": "application/json"
    }

    async with httpx.AsyncClient(timeout=180.0) as client:
        resp = await client.post(url, json=payload, headers=headers)
        try:
            resp.raise_for_status()
        except httpx.HTTPStatusError as e:
            logger.error("LLM HTTP request failed: %s - %s", resp.status_code, resp.text)
            raise

        data = resp.json()

        # Gemini response: candidates → content → parts → text
        if "candidates" in data and isinstance(data["candidates"], list) and len(data["candidates"]) > 0:
            candidate = data["candidates"][0]
            if "content" in candidate and "parts" in candidate["content"] and len(candidate["content"]["parts"]) > 0:
                return candidate["content"]["parts"][0].get("text", "")

        # fallback: raw response text
        return resp.text








































# # services/llm.py
# import os
# import json
# import logging
# import httpx
# from typing import Optional

# logger = logging.getLogger("services.llm")
# logger.setLevel(logging.INFO)
# if not logger.handlers:
#     h = logging.StreamHandler()
#     h.setFormatter(logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s"))
#     logger.addHandler(h)

# LLM_PROVIDER = os.getenv("LLM_PROVIDER", "generic_http")
# GEMINI_API_URL = os.getenv("GEMINI_API_URL")
# GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# # Generic HTTP call (async)
# async def call_gemini(prompt: str, max_tokens: int = 512, temperature: float = 0.0) -> str:
#     """
#     Generic async HTTP LLM caller.
#     - For 'generic_http' provider: sends {"prompt": prompt, "max_tokens":..., "temperature":...}
#       to GEMINI_API_URL with Authorization Bearer or header 'x-api-key' if GEMINI_API_KEY provided.
#     - You must ensure GEMINI_API_URL points to a service that accepts this shape; adapt as needed.
#     """
#     if not GEMINI_API_URL:
#         raise RuntimeError("GEMINI_API_URL not configured in env.")

#     payload = {
#         "prompt": prompt,
#         "max_tokens": max_tokens,
#         "temperature": temperature
#     }

#     headers = {"Content-Type": "application/json"}
#     if GEMINI_API_KEY:
#         # Support both bearer or x-api-key styles (adjust downstream provider if needed)
#         headers["Authorization"] = f"Bearer {GEMINI_API_KEY}"
#         headers["x-api-key"] = GEMINI_API_KEY

#     async with httpx.AsyncClient(timeout=60.0) as client:
#         resp = await client.post(GEMINI_API_URL, json=payload, headers=headers)
#         try:
#             resp.raise_for_status()
#         except Exception as e:
#             logger.error("LLM HTTP request failed: %s - %s", resp.status_code, resp.text)
#             raise

#         # Accept generic JSON response: prefer 'text' or 'output' keys
#         data = resp.json()
#         # Provider-specific handling (flexible)
#         if isinstance(data, dict):
#             if "text" in data:
#                 return data["text"]
#             if "output" in data:
#                 return data["output"]
#             # For Google GenAI style, often response: {"candidates":[{"content":"..."}]}
#             if "candidates" in data and isinstance(data["candidates"], list) and len(data["candidates"]) > 0:
#                 c = data["candidates"][0]
#                 if isinstance(c, dict) and "content" in c:
#                     return c["content"]
#             # Try nested strings
#             if data:
#                 return json.dumps(data)
#         # fallback: raw text body
#         return resp.text
