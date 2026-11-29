import json
import secrets
from functools import lru_cache
from pathlib import Path
from typing import Literal

from cryptography.fernet import Fernet
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuración desde variables de entorno o `backend/.env` (ver `.env.example`)."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    frontend_url: str = "http://localhost:5173"
    secret_key: str = ""
    token_encryption_key: str = ""
    github_client_id: str = ""
    github_client_secret: str = ""
    database_path: str = "data/ia_voy.db"
    # Carpeta de los repos clonados. Vacía = fuera del proyecto (ver app.analysis.clone.clones_root):
    # dentro de OneDrive/Dropbox la sincronización bloquea los archivos recién clonados.
    clones_path: str = ""
    # Segundos de la animación por paso del análisis simulado (12 pasos)
    job_step_seconds: float = 0.9
    # Dónde corren pytest, coverage y pip-audit (app.analysis.sandbox): off = simulados, wsl o docker
    sandbox: Literal["off", "wsl", "docker"] = "off"
    sandbox_wsl_distro: str = "Ubuntu-24.04"
    sandbox_docker_image: str = "ghcr.io/astral-sh/uv:python3.12-bookworm-slim"
    # Límite de todo el sandbox (instalar dependencias + pruebas) por análisis
    sandbox_timeout_s: int = 1200
    # Asistente IA. Con OPENAI_API_KEY, OpenAI es el principal (respuestas y embeddings); Gemini y Groq quedan de respaldo
    # cuando el anterior responde 429/503. Sin ella, Gemini es el principal (como antes)
    openai_api_key: str = ""
    # El más barato de OpenAI para mucho volumen; acepta JSON con esquema, PDF y streaming (no acepta `temperature`)
    openai_model: str = "gpt-6-luna"
    # Se pide con 768 dimensiones (EMBED_DIM), igual que los de Gemini
    openai_embedding_model: str = "text-embedding-3-small"
    gemini_api_key: str = ""
    # gemini-2.5-flash ya no está disponible para claves nuevas
    gemini_model: str = "gemini-3.8-flash"
    # Separados por coma; se prueban en orden si el principal responde 429 o 503 (alta demanda), antes que Groq
    gemini_fallback_models: str = "gemini-3.5-flash,gemini-3.1-flash-lite"
    gemini_embedding_model: str = "gemini-embedding-001"
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"

    @property
    def llm_enabled(self) -> bool:
        """Hay un proveedor con embeddings (OpenAI o Gemini): el asistente y las funciones con IA están disponibles."""
        return bool(self.openai_api_key or self.gemini_api_key)

    @property
    def embedding_model(self) -> str:
        """Proveedor/modelo de los embeddings. Vectores de modelos distintos no se pueden comparar entre sí."""
        return f"openai/{self.openai_embedding_model}" if self.openai_api_key else f"gemini/{self.gemini_embedding_model}"

    @property
    def github_redirect_uri(self) -> str:
        return f"{self.frontend_url.rstrip('/')}/github/callback"


def with_generated_secrets(settings: Settings) -> Settings:
    """
    Completa SECRET_KEY y TOKEN_ENCRYPTION_KEY si no vienen en el entorno: la primera vez las genera y
    las guarda junto a la base de datos (`data/secrets.json`) para que sobrevivan a los reinicios.
    Si ese archivo se pierde, las sesiones vencen y hay que volver a conectar GitHub.
    """
    if settings.secret_key and settings.token_encryption_key:
        return settings
    path = Path(settings.database_path).parent / "secrets.json"
    try:
        stored = json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        stored = {}
    generated = {
        "secret_key": stored.get("secret_key") or secrets.token_urlsafe(48),
        "token_encryption_key": stored.get("token_encryption_key") or Fernet.generate_key().decode(),
    }
    if generated != stored:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(generated, indent=2), encoding="utf-8")
    return settings.model_copy(
        update={
            "secret_key": settings.secret_key or generated["secret_key"],
            "token_encryption_key": settings.token_encryption_key or generated["token_encryption_key"],
        }
    )


@lru_cache
def get_settings() -> Settings:
    return with_generated_secrets(Settings())
