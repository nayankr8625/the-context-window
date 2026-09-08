from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from app.agents.graph import empty_state, pipeline
from app.main import app


@pytest.mark.asyncio
async def test_demo_pipeline_files_an_edition():
    with (
        patch("app.agents.researcher.fetch_arxiv_papers", return_value=[]),
        patch("app.agents.researcher.fetch_github_trending", return_value=[]),
        patch("app.agents.researcher.fetch_twitter_ai", return_value=[]),
        patch("app.agents.researcher.fetch_web_stories", return_value=[
            {"title": "Evals ate the week", "url": "https://example.com", "summary": "Taste over tokens."}
        ]),
        patch("app.agents.researcher.fetch_producthunt", return_value=[]),
    ):
        final_state = await pipeline.ainvoke(
            empty_state(
                week_focus="Agent evals that survive Monday",
                dry_run=True,
                skip_distribution=True,
            )
        )

    assert "## Big Story" in final_state["master_markdown"]
    assert "[JENNY]:" in final_state["podcast_script"]
    assert final_state["edition_number"] >= 1
    assert final_state["pdf_file_url"]
    assert final_state["audio_file_url"]
    assert final_state["html_email_content"]
    assert final_state["distribution_status"].startswith("skipped")


def test_pipeline_run_endpoint_queues():
    client = TestClient(app)
    response = client.post(
        "/api/v1/pipeline/run",
        json={"week_focus": "Open weights", "dry_run": True, "skip_distribution": True},
    )
    assert response.status_code == 200
    run_id = response.json()["run_id"]
    status = client.get(f"/api/v1/pipeline/status/{run_id}")
    assert status.status_code == 200
    assert status.json()["status"] in {"queued", "running", "completed", "failed"}
