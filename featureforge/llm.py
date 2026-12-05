"""Minimal Gemini client (free tier). Declared model use: see docs/TECHNICAL.md."""
import json
import os
import time
import urllib.error
import urllib.request

MODELS = [m for m in os.environ.get("FF_MODELS", "gemini-3.5-flash-lite,gemini-3.5-flash,gemini-3.8-flash,gemini-flash-latest").split(",") if m]
URL = "https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent"


class LLMError(RuntimeError):
    pass


def _key() -> str:
    k = os.environ.get("GEMINI_API_KEY")
    if not k:
        p = os.environ.get("GEMINI_API_KEY_FILE")
        if p and os.path.exists(p):
            k = open(p).read().strip()
    if not k:
        raise LLMError("set GEMINI_API_KEY (free tier is enough)")
    return k


def generate(prompt: str, system: str = "", json_mode: bool = True, temperature: float = 0.4,
             seed: int | None = None, log=None) -> str:
    body = {"contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": temperature}}
    if system:
        body["systemInstruction"] = {"parts": [{"text": system}]}
    if json_mode:
        body["generationConfig"]["responseMimeType"] = "application/json"
    if seed is not None:
        body["generationConfig"]["seed"] = seed
    last = None
    for attempt in range(8):
        for m in MODELS:
            req = urllib.request.Request(URL.format(m=m), data=json.dumps(body).encode(), method="POST",
                                         headers={"Content-Type": "application/json", "x-goog-api-key": _key()})
            try:
                with urllib.request.urlopen(req, timeout=120) as r:
                    d = json.load(r)
                parts = d["candidates"][0]["content"]["parts"]
                text = "".join(p.get("text", "") for p in parts)
                if log:
                    log(f"llm ok model={m} chars={len(text)}")
                return text
            except urllib.error.HTTPError as e:
                last = f"{m}: HTTP {e.code}"
                if log:
                    log(f"llm {last}")
                if e.code in (404, 400):
                    continue
            except Exception as e:  # network, bad shape
                last = f"{m}: {type(e).__name__}"
                if log:
                    log(f"llm {last}")
        time.sleep(min(60, 5 * (attempt + 1)))
    raise LLMError(f"all models failed: {last}")


def generate_json(prompt: str, **kw) -> dict:
    for _ in range(3):
        t = generate(prompt, json_mode=True, **kw)
        t = t.strip()
        if t.startswith("```"):
            t = t.strip("`")
            t = t[t.find("\n") + 1:]
        try:
            return json.loads(t)
        except json.JSONDecodeError:
            continue
    raise LLMError("model did not return valid JSON")
