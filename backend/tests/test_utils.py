from app.utils.demo_content import synthesize_master_markdown, synthesize_podcast_script
from app.utils.email_renderer import render_email_html
from app.utils.markdown import compute_signal_score, extract_title, parse_sections


def test_parse_and_title():
    markdown = "## Big Story\n**The aperture narrowed**\n\nBody.\n\n## Closing Notes\nBye."
    sections = parse_sections(markdown)
    assert "Big Story" in sections
    assert extract_title(markdown, 3).startswith("The aperture narrowed")


def test_signal_score_bounds():
    score = compute_signal_score(
        {
            "arxiv": [{}] * 4,
            "github": [{}] * 3,
            "web": [{}] * 2,
            "producthunt": [],
            "twitter": [],
        }
    )
    assert 12 <= score <= 99


def test_demo_letter_has_eight_headers():
    letter = synthesize_master_markdown("local models", {"web": [], "arxiv": [], "github": [], "twitter": [], "producthunt": []})
    for header in (
        "## Big Story",
        "## Quick Updates",
        "## Top Papers",
        "## GitHub Repos",
        "## Learning Corner",
        "## Top Products",
        "## Community Pulse",
        "## Closing Notes",
    ):
        assert header in letter
    script = synthesize_podcast_script(letter)
    assert "[JENNY]:" in script and "[GUY]:" in script


def test_email_renders_html_not_raw_hashes():
    html = render_email_html(
        "## Big Story\nA **real** week.\n",
        audio_url="http://localhost/audio.mp3",
        pdf_url="http://localhost/edition.pdf",
        edition_number=4,
        title="A real week",
    )
    assert "<strong>real</strong>" in html or "<strong>real</strong>" in html.replace("\n", "")
    assert "## Big Story" not in html
    assert "Listen to the walk" in html
