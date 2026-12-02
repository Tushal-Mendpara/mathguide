import json
import urllib.error
import urllib.request

from app.config import llm_settings


class TutorUnavailable(Exception):
    def __init__(self, detail: str):
        super().__init__(detail)
        self.detail = detail


def configured() -> bool:
    return llm_settings()["configured"]


def generate(system: str, user_text: str, timeout: int = 45, model: str | None = None) -> str:
    settings = llm_settings()
    if not settings["configured"]:
        raise TutorUnavailable(
            "The open-source model is not connected yet. An admin needs to add the API key. "
            "That key is used for the tutor, chapter notes, and practice questions."
        )
    chosen = model or settings["model"]
    try:
        if settings["provider"] in {"openai", "groq"}:
            return _chat(settings["provider"], system, user_text, chosen, settings["api_key"], timeout)
        return _gemini(system, user_text, chosen, settings["api_key"], timeout)
    except TutorUnavailable:
        raise
    except TimeoutError as exc:
        raise TutorUnavailable("The AI service took too long. Please try the question again.") from exc
    except Exception as exc:
        raise TutorUnavailable("The AI service could not answer just now. Please try again.") from exc


def clean_api_key(value: str) -> str:
    key = value.strip().strip('"').strip("'")
    if key.lower().startswith("bearer "):
        key = key[7:].strip()
    return key


def key_problem(provider: str, api_key: str) -> str | None:
    if provider == "groq" and api_key.startswith("AIza"):
        return (
            "That is a Gemini key. Groq needs a separate key from console.groq.com. "
            "A Groq key starts with gsk_."
        )
    if provider == "gemini" and api_key.startswith("gsk_"):
        return "That is a Groq key. Switch the provider to Groq, or paste a Gemini key that starts with AIza."
    if provider == "groq" and not api_key.startswith("gsk_"):
        return "Groq did not get a Groq key. Copy the full key from console.groq.com. It starts with gsk_."
    return None


def check_connection(provider: str, model: str, api_key: str) -> None:
    problem = key_problem(provider, api_key)
    if problem:
        raise TutorUnavailable(problem)
    if provider in {"openai", "groq"}:
        _chat(provider, "Reply with exactly one word.", "ready", model, api_key, timeout=20)
    else:
        _gemini("Reply with exactly one word.", "ready", model, api_key, timeout=20)


def _gemini(system: str, user_text: str, model: str, api_key: str, timeout: int) -> str:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    body = {
        "systemInstruction": {"parts": [{"text": system}]},
        "contents": [{"role": "user", "parts": [{"text": user_text}]}],
        "generationConfig": {
            "temperature": 0.2,
            "maxOutputTokens": 2048,
            "thinkingConfig": {"thinkingBudget": 0},
        },
    }
    status, data = _post(url, body, {"Content-Type": "application/json"}, timeout)
    if status == 400:
        body["generationConfig"].pop("thinkingConfig", None)
        status, data = _post(url, body, {"Content-Type": "application/json"}, timeout)
    if status >= 400:
        raise TutorUnavailable(_provider_message(status, data, api_key))
    return _gemini_text(data)


def _chat(provider: str, system: str, user_text: str, model: str, api_key: str, timeout: int) -> str:
    url = {
        "openai": "https://api.openai.com/v1/chat/completions",
        "groq": "https://api.groq.com/openai/v1/chat/completions",
    }[provider]
    body = {
        "model": model,
        "temperature": 0.2,
        "max_tokens": 2000,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user_text},
        ],
    }
    status, data = _post(
        url,
        body,
        {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
        timeout,
    )
    if status >= 400:
        raise TutorUnavailable(_provider_message(status, data, api_key))
    try:
        message = data["choices"][0]["message"]
        text = message.get("content") or message.get("reasoning") or ""
    except (KeyError, IndexError, TypeError) as exc:
        raise TutorUnavailable("The AI service returned an empty answer.") from exc
    text = text.strip()
    if not text:
        raise TutorUnavailable("The AI service returned an empty answer.")
    return text


def _gemini_text(data: dict) -> str:
    try:
        parts = data["candidates"][0]["content"]["parts"]
    except (KeyError, IndexError, TypeError) as exc:
        reason = ""
        feedback = data.get("promptFeedback") if isinstance(data, dict) else None
        if isinstance(feedback, dict):
            reason = str(feedback.get("blockReason") or "")
        if reason:
            raise TutorUnavailable("The AI service declined to answer that question.") from exc
        raise TutorUnavailable("The AI service returned an empty answer.") from exc
    text = "\n".join(part.get("text", "") for part in parts if isinstance(part, dict)).strip()
    if not text:
        raise TutorUnavailable("The AI service returned an empty answer.")
    return text


def _provider_message(status: int, data: dict, api_key: str) -> str:
    message = ""
    if isinstance(data, dict):
        error = data.get("error")
        if isinstance(error, dict):
            message = str(error.get("message") or "")
        elif isinstance(error, str):
            message = error
    if api_key:
        message = message.replace(api_key, "…")
    if "1010" in message:
        return "The AI service blocked this computer's request. Restart MathGuide and try the key again."
    if status in {401, 403}:
        if message and "invalid" in message.lower():
            return "The provider rejected this key. For Groq, copy a new key from console.groq.com. It starts with gsk_."
        return message[:240] if message else "The AI key was rejected. Check the key on the admin desk."
    if status == 404:
        detail = message[:180] or "That model name was not found."
        return f"The AI model was not found. {detail}"
    if status in {429, 503} or "high demand" in message.lower() or "busy" in message.lower():
        return "The AI model is busy right now. Wait a minute and try again."
    if message:
        return message[:240]
    return "The AI service could not answer just now. Please try again."


def _post(url: str, payload: dict, headers: dict, timeout: int) -> tuple[int, dict]:
    # Cloudflare in front of Groq answers 403 error 1010 to Python's default agent.
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode(),
        headers={
            "Accept": "application/json",
            "User-Agent": "MathGuide/1.0",
            **headers,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read().decode()
            return response.status, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode(errors="replace")
        try:
            data = json.loads(raw) if raw else {}
        except json.JSONDecodeError:
            data = {"error": {"message": raw[:300]}}
        return exc.code, data
    except TimeoutError as exc:
        raise TutorUnavailable("The AI service took too long. Please try the question again.") from exc
