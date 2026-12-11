import os
from pathlib import Path
import streamlit as st
from supabase import Client, create_client

_PLACEHOLDER_VALUES = {
    "https://your-project-ref.supabase.co",
    "your-supabase-publishable-or-anon-key",
}


def _load_dotenv_file(dotenv_path: Path) -> dict[str, str]:
    """Parse key=value pairs from a .env file using only the standard library."""
    values: dict[str, str] = {}
    if not dotenv_path.is_file():
        return values

    try:
        content = dotenv_path.read_text(encoding="utf-8")
    except OSError:
        return values

    for raw_line in content.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        if line.startswith("export "):
            line = line[len("export "):].strip()
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ('"', "'"):
            value = value[1:-1]
        if key:
            values[key] = value
    return values


def _get_dotenv_values() -> dict[str, str]:
    """Load .env values from the app root and its parent workspace directory."""
    app_root = Path(__file__).resolve().parents[2]
    merged: dict[str, str] = {}
    # Parent workspace .env first, then app-local .env so app-local overrides parent.
    for candidate in (app_root.parent / ".env", app_root / ".env"):
        merged.update(_load_dotenv_file(candidate))
    return merged


def _get_config_value(key: str) -> str | None:
    env_val = os.environ.get(key)
    if env_val and env_val.strip():
        return env_val.strip()

    dotenv_val = _get_dotenv_values().get(key)
    if dotenv_val and dotenv_val.strip():
        return dotenv_val.strip()

    try:
        secret_val = st.secrets[key]
        if isinstance(secret_val, str) and secret_val.strip():
            return secret_val.strip()
    except Exception:
        return None

    return None


def is_supabase_configured() -> bool:
    """Return True when non-placeholder SUPABASE_URL and SUPABASE_KEY are set."""
    url = _get_config_value("SUPABASE_URL")
    key = _get_config_value("SUPABASE_KEY")
    if not url or not key:
        return False
    if url in _PLACEHOLDER_VALUES or key in _PLACEHOLDER_VALUES:
        return False
    return True


class _LazySupabaseClient:
    """Defer Supabase client creation until first DB call so missing secrets show a clean UI message."""

    def __init__(self):
        self._client: Client | None = None
        self._creds: tuple[str, str] | None = None

    def _get_client(self) -> Client:
        url = _get_config_value("SUPABASE_URL")
        key = _get_config_value("SUPABASE_KEY")
        if not url or not key:
            raise RuntimeError(
                "Supabase credentials are missing. Configure SUPABASE_URL and SUPABASE_KEY "
                "in .streamlit/secrets.toml, .env, or environment variables."
            )
        if self._client is None or self._creds != (url, key):
            self._client = create_client(url, key)
            self._creds = (url, key)
        return self._client

    def __getattr__(self, name: str):
        return getattr(self._get_client(), name)


supabase: Client = _LazySupabaseClient()  # type: ignore[assignment]
