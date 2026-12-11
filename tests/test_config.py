from pathlib import Path

import pytest

from app.config import Settings

ENV_KEYS = ["APP_NAME", "APP_ENV", "DEBUG", "HOST", "PORT", "LOG_LEVEL"]


@pytest.fixture(autouse=True)
def clean_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for key in ENV_KEYS:
        monkeypatch.delenv(key, raising=False)


def test_defaults_without_env_file() -> None:
    settings = Settings(_env_file=None)

    assert settings.app_name == "teste-backend"
    assert settings.app_env == "local"
    assert settings.debug is False
    assert settings.port == 8000


def test_reads_env_file(tmp_path: Path) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text("APP_NAME=do-arquivo\nAPP_ENV=production\nDEBUG=true\nPORT=9000\n")

    settings = Settings(_env_file=env_file)

    assert settings.app_name == "do-arquivo"
    assert settings.app_env == "production"
    assert settings.debug is True
    assert settings.port == 9000


def test_process_env_overrides_env_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text("APP_NAME=do-arquivo\n")
    monkeypatch.setenv("APP_NAME", "do-processo")

    assert Settings(_env_file=env_file).app_name == "do-processo"


def test_env_example_matches_settings_fields() -> None:
    example = Path(__file__).resolve().parent.parent / ".env.example"
    keys = {
        line.split("=", 1)[0].strip().lower()
        for line in example.read_text().splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    }

    assert keys == set(Settings.model_fields)
