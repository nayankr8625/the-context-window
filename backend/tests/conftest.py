from __future__ import annotations

import os
import tempfile
from pathlib import Path

TEST_DATA = Path(tempfile.mkdtemp(prefix="cw-test-"))
os.environ["DATA_DIR"] = str(TEST_DATA)
os.environ["SEED_ON_EMPTY"] = "false"
os.environ["ALLOW_DEMO_MODE"] = "true"
os.environ["ANTHROPIC_API_KEY"] = ""
os.environ["AZURE_TTS_KEY"] = ""
os.environ["OPENAI_API_KEY"] = ""
os.environ["SUPABASE_URL"] = ""
os.environ["SUPABASE_SERVICE_KEY"] = ""
os.environ["RESEND_API_KEY"] = ""
os.environ["ADMIN_TOKEN"] = ""

from app.config import get_settings  # noqa: E402

get_settings.cache_clear()
settings = get_settings()
settings.data_dir = str(TEST_DATA)
settings.seed_on_empty = False

from app.store.repository import reset_store  # noqa: E402


def pytest_sessionstart() -> None:
    reset_store()
