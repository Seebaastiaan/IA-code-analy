"""
Aviso de privacidad que se acepta antes de iniciar sesión (docs/guia-usuario.md, «Antes de entrar»).

IA voy manda fragmentos del código, los documentos de requisitos y las preguntas al asistente a APIs de IA de otras
empresas (app.assistant.llm: OpenAI, con Gemini y Groq de respaldo). Por eso nadie entra sin aceptar el aviso:

- `POST /api/auth/github/authorize` exige la versión vigente (`PRIVACY_VERSION`) y la guarda con el `state` de OAuth;
- el callback solo crea la sesión si ese `state` traía la versión vigente, y anota en `users` la versión y la fecha;
- el token de sesión lleva la versión (`pv`): si el aviso cambia, las sesiones anteriores vencen y hay que volver a
  aceptarlo al entrar.

El frontend guarda la aceptación en el navegador para no preguntar en cada visita; el backend es el que no deja
saltárselo. Al cambiar el texto del aviso en un sentido que importe, sube la versión aquí (y en
frontend/src/features/auth/utils/privacy.ts, que la usa si el backend no responde).
"""

from typing import Literal

from pydantic import BaseModel

from app.assistant import llm
from app.config import Settings

PRIVACY_VERSION = "aviso-privacidad-v1"

COMPANY = {"openai": "OpenAI", "gemini": "Google (Gemini)", "groq": "Groq"}


class PrivacyProvider(BaseModel):
    company: str
    # Modelos tal como los muestra la app («GPT-6 Luna»)
    models: list[str]
    role: Literal["principal", "respaldo"]


class PrivacyNotice(BaseModel):
    version: str
    providers: list[PrivacyProvider]


def _defaults(s: Settings) -> list[tuple[str, str]]:
    """La cadena completa con los modelos de la configuración, para cuando todavía no hay ninguna clave puesta."""
    gemini = [s.gemini_model] + [m.strip() for m in s.gemini_fallback_models.split(",") if m.strip()]
    return [("openai", s.openai_model), *(("gemini", m) for m in dict.fromkeys(gemini)), ("groq", s.groq_model)]


def notice(settings: Settings) -> PrivacyNotice:
    """Las empresas a las que se mandan datos, en el orden en que se usan (la primera es la principal)."""
    providers: dict[str, list[str]] = {}
    for provider, model in llm.chain(settings) or _defaults(settings):
        label = llm.GROQ_LABEL if provider == "groq" else llm.model_label(model)
        providers.setdefault(provider, []).append(label)
    return PrivacyNotice(
        version=PRIVACY_VERSION,
        providers=[
            PrivacyProvider(company=COMPANY.get(p, p), models=models, role="principal" if i == 0 else "respaldo")
            for i, (p, models) in enumerate(providers.items())
        ],
    )
