"""
Clientes de los modelos por REST (httpx, sin SDK):
- OpenAI (principal si hay OPENAI_API_KEY): Chat Completions con JSON con esquema (`response_format: json_schema`),
  PDF adjunto (`type: file`) y streaming; embeddings `text-embedding-3-small` con 768 dimensiones.
- Gemini (principal sin clave de OpenAI; si no, respaldo): respuestas en JSON con esquema y embeddings (`gemini-embedding-001`). Con `on_delta`, la respuesta
  llega por streaming (`streamGenerateContent`, SSE) y se va entregando el texto del campo `answer`.
- Respaldo cuando el principal responde 429 o 503 (alta demanda): los modelos de Gemini (si hay clave) y después Groq
  (Llama 3.3), si hay GROQ_API_KEY. Los embeddings no tienen respaldo: vectores de otro modelo no se pueden comparar.

Las claves viajan en cabeceras (`x-goog-api-key`, `Authorization`), nunca en la URL.
"""

import base64
import json
import logging
import re
import time
from collections.abc import Callable
from dataclasses import dataclass

import httpx
import numpy as np

from app.config import Settings

log = logging.getLogger(__name__)

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta"
OPENAI_URL = "https://api.openai.com/v1"
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
EMBED_DIM = 768
EMBED_BATCH = 100
TIMEOUT_S = 60
# Un 503 (alta demanda) suele pasar en segundos: se reintenta una vez el mismo modelo
BUSY_RETRY_WAIT_S = 1.5
# Sin streaming (trabajos en segundo plano, importar): dos reintentos más, a 1,5 s y 6 s; con streaming (el chat, alguien
# esperando) se queda en uno
BUSY_RETRY_FACTORS = (1, 4)

GROQ_LABEL = "Groq · Llama 3.3"


def model_label(model: str) -> str:
    """"gemini-3.8-flash" → "Gemini 3.8 Flash", "gpt-6-luna" → "GPT-6 Luna" (lo que muestra el frontend)."""
    parts = model.split("-")
    if parts[0].lower() == "gpt" and len(parts) > 1:
        return " ".join([f"GPT-{parts[1]}", *(p.capitalize() for p in parts[2:])])
    return " ".join(part.capitalize() for part in parts)


def chain(s: Settings) -> list[tuple[str, str]]:
    """Modelos configurados en orden de preferencia: (proveedor, modelo). También lo usa el aviso de privacidad."""
    models = [("openai", s.openai_model)] if s.openai_api_key else []
    if s.gemini_api_key:
        gemini = [s.gemini_model] + [m.strip() for m in s.gemini_fallback_models.split(",") if m.strip()]
        models += [("gemini", m) for m in dict.fromkeys(gemini)]
    if s.groq_api_key:
        models.append(("groq", s.groq_model))
    return models


def model_labels(settings: Settings) -> tuple[str, str | None]:
    """(modelo principal, primer respaldo o None), como los muestra el frontend."""
    labels = [GROQ_LABEL if provider == "groq" else model_label(model) for provider, model in chain(settings)]
    return (labels[0] if labels else model_label(settings.openai_model)), (labels[1] if len(labels) > 1 else None)


def to_openai_schema(schema: dict) -> dict:
    """
    Esquema al estilo de Gemini (tipos en mayúsculas, `nullable`, `propertyOrdering`) → JSON Schema para OpenAI: tipos en
    minúsculas, `nullable` como `["tipo", "null"]` y las propiedades en el orden de `propertyOrdering`.
    """
    out: dict = {}
    order = schema.get("propertyOrdering", [])
    for key, value in schema.items():
        if key in ("propertyOrdering", "nullable"):
            continue
        if key == "type" and isinstance(value, str):
            out["type"] = [value.lower(), "null"] if schema.get("nullable") else value.lower()
        elif key == "properties":
            keys = [k for k in order if k in value] + [k for k in value if k not in order]
            out["properties"] = {k: to_openai_schema(value[k]) for k in keys}
        elif key == "items":
            out["items"] = to_openai_schema(value)
        else:
            out[key] = value
    return out


class LlmError(Exception):
    """Fallo del proveedor. `kind`: "quota" (429) o "busy" (503); en ambos vale la pena usar el respaldo."""

    def __init__(self, message: str, kind: str | None = None):
        super().__init__(message)
        self.kind = kind

    @property
    def rate_limited(self) -> bool:
        return self.kind in ("quota", "busy")


@dataclass
class Attachment:
    """Archivo que acompaña al texto de un turno (p. ej. un PDF): Gemini lo lee directamente."""

    mime_type: str
    data: bytes


@dataclass
class Turn:
    role: str  # "user" | "model"
    text: str
    files: tuple[Attachment, ...] = ()


@dataclass
class Answer:
    data: dict
    model: str  # etiqueta para mostrar ("Gemini 3.8 Flash")


ANSWER_START = re.compile(r'"answer"\s*:\s*"')
ESCAPES = {"n": "\n", "t": "\t", "r": "\r", "b": "\b", "f": "\f", "/": "/", "\\": "\\", '"': '"'}


def partial_answer(text: str) -> str:
    """Texto (ya decodificado) del campo "answer" de un JSON que todavía está llegando."""
    m = ANSWER_START.search(text)
    if not m:
        return ""
    out: list[str] = []
    i, n = m.end(), len(text)
    while i < n:
        c = text[i]
        if c == '"':
            break
        if c != "\\":
            out.append(c)
            i += 1
            continue
        if i + 1 >= n:
            break  # escape incompleto: se espera al siguiente fragmento
        esc = text[i + 1]
        if esc != "u":
            out.append(ESCAPES.get(esc, esc))
            i += 2
            continue
        if i + 6 > n:
            break
        code = int(text[i + 2 : i + 6], 16)
        if 0xD800 <= code < 0xDC00:  # par sustituto (emoji): necesita la segunda mitad
            if i + 12 > n:
                break
            low = int(text[i + 8 : i + 12], 16)
            out.append(chr(0x10000 + ((code - 0xD800) << 10) + (low - 0xDC00)))
            i += 12
            continue
        out.append(chr(code))
        i += 6
    return "".join(out)


def _check(res: httpx.Response, provider: str) -> None:
    if res.status_code == 429:
        raise LlmError(f"{provider} alcanzó su límite de solicitudes", kind="quota")
    if res.status_code == 503:
        raise LlmError(f"{provider} tiene demasiada demanda en este momento", kind="busy")
    if res.status_code in (401, 403):
        raise LlmError(f"La clave de {provider} no es válida o no tiene permiso")
    if res.status_code >= 400:
        try:
            detail = res.json().get("error", {}).get("message", "")
        except ValueError:
            detail = res.text[:200]
        raise LlmError(f"{provider} respondió {res.status_code}: {detail}")


class LLM:
    def __init__(self, settings: Settings, http: httpx.Client | None = None):
        self.settings = settings
        self.http = http or httpx.Client(timeout=TIMEOUT_S)

    def chain(self) -> list[tuple[str, str]]:
        """Modelos en orden de preferencia: (proveedor, modelo)."""
        return chain(self.settings)

    def _post(self, url: str, headers: dict, body: dict, provider: str) -> httpx.Response:
        """
        POST con dos reintentos si el modelo está saturado (503), esperando cada vez más. Con el modelo principal saturado
        a ratos (3.8 Flash, nov 2026), un solo reintento de 1,5 s pasaba casi siempre al respaldo, que es más débil.
        """
        waits = [BUSY_RETRY_WAIT_S * f for f in BUSY_RETRY_FACTORS]
        for attempt in range(len(waits) + 1):
            try:
                res = self.http.post(url, headers=headers, json=body)
            except httpx.TimeoutException as exc:
                raise LlmError(f"{provider} tardó demasiado en responder") from exc
            except httpx.HTTPError as exc:
                raise LlmError(f"No se pudo contactar a {provider} (falla de red)") from exc
            if res.status_code == 503 and attempt < len(waits):
                time.sleep(waits[attempt])
                continue
            _check(res, provider)
            return res
        raise AssertionError("inalcanzable")

    # ─── Embeddings ───

    def embed(self, texts: list[str], task: str = "RETRIEVAL_DOCUMENT") -> np.ndarray:
        """
        Matriz (n, 768) float32 con filas normalizadas (con dimensión < 3072 Gemini no las normaliza). Con clave de OpenAI
        los da OpenAI (`task` no aplica); si no, Gemini. Ver `Settings.embedding_model`.
        """
        rows: list[list[float]] = []
        s = self.settings
        for i in range(0, len(texts), EMBED_BATCH):
            batch = texts[i : i + EMBED_BATCH]
            if s.openai_api_key:
                body = {"model": s.openai_embedding_model, "input": batch, "dimensions": EMBED_DIM}
                res = self._post(f"{OPENAI_URL}/embeddings", {"Authorization": f"Bearer {s.openai_api_key}"}, body, "OpenAI")
                rows += [e["embedding"] for e in sorted(res.json()["data"], key=lambda e: e["index"])]
                continue
            model = f"models/{s.gemini_embedding_model}"
            body = {"requests": [{"model": model, "content": {"parts": [{"text": t}]}, "taskType": task, "outputDimensionality": EMBED_DIM} for t in batch]}
            res = self._post(f"{GEMINI_URL}/{model}:batchEmbedContents", {"x-goog-api-key": s.gemini_api_key}, body, "Gemini")
            rows += [e["values"] for e in res.json()["embeddings"]]
        if not rows:
            return np.zeros((0, EMBED_DIM), dtype=np.float32)
        m = np.asarray(rows, dtype=np.float32)
        norms = np.linalg.norm(m, axis=1, keepdims=True)
        return m / np.where(norms == 0, 1, norms)

    # ─── Respuestas ───

    def answer(self, system: str, turns: list[Turn], schema: dict, on_delta: Callable[[str], None] | None = None) -> Answer:
        """
        Respuesta JSON del primer modelo de `chain()` que responda; solo se pasa al siguiente ante 429/503.
        Con `on_delta`, OpenAI y Gemini responden por streaming y cada trozo nuevo del campo "answer" se entrega al llegar
        (Groq no: entrega la respuesta completa de una vez).
        """
        chain = self.chain()
        sent = [0]  # caracteres de "answer" ya entregados

        def emit(answer: str) -> None:
            if on_delta and len(answer) > sent[0]:
                on_delta(answer[sent[0] :])
                sent[0] = len(answer)

        for i, (provider, model) in enumerate(chain):
            try:
                if provider == "groq":
                    data = self._groq(system, turns, schema)
                    emit(str(data.get("answer") or ""))
                    return Answer(data, GROQ_LABEL)
                if provider == "openai":
                    if on_delta:
                        return Answer(self._openai_stream(model, system, turns, schema, emit), model_label(model))
                    return Answer(self._openai(model, system, turns, schema), model_label(model))
                if on_delta:
                    return Answer(self._gemini_stream(model, system, turns, schema, emit), model_label(model))
                return Answer(self._gemini(model, system, turns, schema), model_label(model))
            except LlmError as exc:
                # Si ya se mostró parte de una respuesta, cambiar de modelo la mezclaría con otra
                if not exc.rate_limited or i == len(chain) - 1 or sent[0]:
                    raise
                log.warning("%s no disponible (%s); se usa el respaldo", model, exc)
        raise LlmError("No hay modelos configurados")

    def _gemini_body(self, system: str, turns: list[Turn], schema: dict) -> dict:
        return {
            "systemInstruction": {"parts": [{"text": system}]},
            "contents": [{"role": t.role, "parts": _parts(t)} for t in turns],
            "generationConfig": {
                "temperature": 0.2,
                "responseMimeType": "application/json",
                "responseSchema": schema,
            },
        }

    def _gemini(self, model: str, system: str, turns: list[Turn], schema: dict) -> dict:
        body = self._gemini_body(system, turns, schema)
        data = self._post(f"{GEMINI_URL}/models/{model}:generateContent", {"x-goog-api-key": self.settings.gemini_api_key}, body, "Gemini").json()
        candidates = data.get("candidates") or []
        if not candidates:
            reason = data.get("promptFeedback", {}).get("blockReason", "sin respuesta")
            raise LlmError(f"Gemini no respondió ({reason})")
        text = "".join(p.get("text", "") for p in candidates[0].get("content", {}).get("parts", []) if not p.get("thought"))
        return _parse(text, "Gemini")

    def _gemini_stream(self, model: str, system: str, turns: list[Turn], schema: dict, emit: Callable[[str], None]) -> dict:
        url = f"{GEMINI_URL}/models/{model}:streamGenerateContent?alt=sse"
        headers = {"x-goog-api-key": self.settings.gemini_api_key}
        body = self._gemini_body(system, turns, schema)
        for attempt in (1, 2):
            text, blocked = "", None
            try:
                with self.http.stream("POST", url, headers=headers, json=body) as res:
                    if res.status_code == 503 and attempt == 1:
                        time.sleep(BUSY_RETRY_WAIT_S)
                        continue
                    if res.status_code >= 400:
                        res.read()
                        _check(res, "Gemini")
                    for line in res.iter_lines():
                        if not line.startswith("data:"):
                            continue
                        try:
                            chunk = json.loads(line[5:])
                        except json.JSONDecodeError:
                            continue
                        candidates = chunk.get("candidates") or []
                        if not candidates:
                            blocked = chunk.get("promptFeedback", {}).get("blockReason") or blocked
                            continue
                        text += "".join(p.get("text", "") for p in candidates[0].get("content", {}).get("parts", []) if not p.get("thought"))
                        emit(partial_answer(text))
            except httpx.TimeoutException as exc:
                raise LlmError("Gemini tardó demasiado en responder") from exc
            except httpx.HTTPError as exc:
                raise LlmError("No se pudo contactar a Gemini (falla de red)") from exc
            if not text:
                raise LlmError(f"Gemini no respondió ({blocked or 'sin respuesta'})")
            return _parse(text, "Gemini")
        raise AssertionError("inalcanzable")

    # ─── OpenAI ───

    def _openai_body(self, model: str, system: str, turns: list[Turn], schema: dict) -> dict:
        # Sin `temperature`: gpt-6-luna solo acepta la de por omisión. `strict: False` porque los esquemas tienen campos
        # opcionales (en modo estricto todos serían obligatorios)
        messages: list[dict] = [{"role": "system", "content": system}]
        messages += [{"role": "assistant" if t.role == "model" else "user", "content": _openai_content(t)} for t in turns]
        return {
            "model": model,
            "messages": messages,
            "response_format": {"type": "json_schema", "json_schema": {"name": "respuesta", "schema": to_openai_schema(schema), "strict": False}},
        }

    def _openai(self, model: str, system: str, turns: list[Turn], schema: dict) -> dict:
        body = self._openai_body(model, system, turns, schema)
        data = self._post(f"{OPENAI_URL}/chat/completions", {"Authorization": f"Bearer {self.settings.openai_api_key}"}, body, "OpenAI").json()
        choices = data.get("choices") or []
        message = choices[0].get("message", {}) if choices else {}
        if not message.get("content"):
            raise LlmError(f"OpenAI no respondió ({message.get('refusal') or 'sin respuesta'})")
        return _parse(message["content"], "OpenAI")

    def _openai_stream(self, model: str, system: str, turns: list[Turn], schema: dict, emit: Callable[[str], None]) -> dict:
        url = f"{OPENAI_URL}/chat/completions"
        headers = {"Authorization": f"Bearer {self.settings.openai_api_key}"}
        body = {**self._openai_body(model, system, turns, schema), "stream": True}
        for attempt in (1, 2):
            text, refusal = "", None
            try:
                with self.http.stream("POST", url, headers=headers, json=body) as res:
                    if res.status_code == 503 and attempt == 1:
                        time.sleep(BUSY_RETRY_WAIT_S)
                        continue
                    if res.status_code >= 400:
                        res.read()
                        _check(res, "OpenAI")
                    for line in res.iter_lines():
                        if not line.startswith("data:") or line[5:].strip() == "[DONE]":
                            continue
                        try:
                            chunk = json.loads(line[5:])
                        except json.JSONDecodeError:
                            continue
                        for choice in chunk.get("choices") or []:
                            delta = choice.get("delta") or {}
                            refusal = delta.get("refusal") or refusal
                            if delta.get("content"):
                                text += delta["content"]
                                emit(partial_answer(text))
            except httpx.TimeoutException as exc:
                raise LlmError("OpenAI tardó demasiado en responder") from exc
            except httpx.HTTPError as exc:
                raise LlmError("No se pudo contactar a OpenAI (falla de red)") from exc
            if not text:
                raise LlmError(f"OpenAI no respondió ({refusal or 'sin respuesta'})")
            return _parse(text, "OpenAI")
        raise AssertionError("inalcanzable")

    def _groq(self, system: str, turns: list[Turn], schema: dict) -> dict:
        # Groq no acepta esquema: el modo JSON + la descripción del esquema en el sistema
        messages = [{"role": "system", "content": f"{system}\n\nResponde SOLO con un objeto JSON con este esquema:\n{json.dumps(schema)}"}]
        messages += [{"role": "assistant" if t.role == "model" else "user", "content": t.text} for t in turns]
        body = {"model": self.settings.groq_model, "messages": messages, "temperature": 0.2, "response_format": {"type": "json_object"}}
        res = self._post(GROQ_URL, {"Authorization": f"Bearer {self.settings.groq_api_key}"}, body, "Groq")
        return _parse(res.json()["choices"][0]["message"]["content"], "Groq")


def _openai_content(turn: Turn) -> str | list[dict]:
    """Texto solo, o el texto con sus archivos: PDF como `file` y lo demás (imágenes) como `image_url`, en base64."""
    if not turn.files:
        return turn.text
    parts: list[dict] = []
    for n, f in enumerate(turn.files, start=1):
        url = f"data:{f.mime_type};base64,{base64.b64encode(f.data).decode('ascii')}"
        if f.mime_type == "application/pdf":
            parts.append({"type": "file", "file": {"filename": f"documento-{n}.pdf", "file_data": url}})
        else:
            parts.append({"type": "image_url", "image_url": {"url": url}})
    return [*parts, {"type": "text", "text": turn.text}]


def _parts(turn: Turn) -> list[dict]:
    files = [{"inlineData": {"mimeType": f.mime_type, "data": base64.b64encode(f.data).decode("ascii")}} for f in turn.files]
    return [*files, {"text": turn.text}]


def _parse(text: str, provider: str) -> dict:
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise LlmError(f"{provider} devolvió una respuesta que no es JSON") from exc
    if not isinstance(data, dict):
        raise LlmError(f"{provider} devolvió una respuesta inesperada")
    return data
