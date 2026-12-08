"""The Actions briefing config must stay loadable without committed secrets."""

from pathlib import Path

from src.orchestrator import HorizonOrchestrator
from src.storage.manager import StorageManager


ROOT = Path(__file__).resolve().parents[1]


def test_github_actions_config_loads_without_secrets(monkeypatch):
    monkeypatch.delenv("LWN_KEY", raising=False)
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)
    monkeypatch.delenv("HORIZON_WEBHOOK_URL", raising=False)

    config_path = ROOT / "data" / "config.github.json"
    storage = StorageManager(data_dir=str(ROOT / "data"), config_path=str(config_path))
    config = storage.load_config()

    assert config.ai.provider.value == "deepseek"
    assert config.ai.api_key_env == "DEEPSEEK_API_KEY"
    assert config.ai.languages == ["zh", "en"]
    for profile_id in ("tech-news", "tech-blog", "ai-creator", "finance-news"):
        assert profile_id in config.processing.profile_settings
        assert profile_id in config.digest.profile_order
    assert config.webhook.url_env == "HORIZON_WEBHOOK_URL"
    lwn = next(source for source in config.sources.rss if source.name == "LWN.net")
    assert "${LWN_KEY}" in str(lwn.url)

    text = config_path.read_text(encoding="utf-8")
    assert "sk-" not in text
    assert "ghp_" not in text
    assert "https://api.deepseek.com" in text

    # Rejects unknown profile ids the same way `horizon` does at startup.
    HorizonOrchestrator(config, storage)


def test_daily_summary_workflow_is_enabled():
    workflow = (ROOT / ".github" / "workflows" / "daily-summary.yml").read_text(
        encoding="utf-8"
    )
    assert not (ROOT / ".github" / "workflows" / "daily-summary.yml.disabled").exists()
    assert "workflow_dispatch:" in workflow
    assert "cron: '0 1 * * *'" in workflow
    assert "cp data/config.github.json data/config.json" in workflow
    assert "uv run horizon --hours 24" in workflow
    assert "keep_files: true" in workflow
    assert "publish_branch: gh-pages" in workflow
    assert "DEEPSEEK_API_KEY: ${{ secrets.DEEPSEEK_API_KEY }}" in workflow
    assert "LWN_KEY: ${{ secrets.LWN_KEY }}" in workflow
    assert "HORIZON_WEBHOOK_URL: ${{ secrets.HORIZON_WEBHOOK_URL }}" in workflow
