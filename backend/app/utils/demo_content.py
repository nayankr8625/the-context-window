"""Deterministic fallbacks so the pipeline still ships when vendor keys are absent."""

from __future__ import annotations

from app.utils.markdown import SECTION_ORDER, parse_sections


def _items(raw_research: dict, key: str) -> list[dict]:
    value = raw_research.get(key) or []
    return value if isinstance(value, list) else []


def synthesize_master_markdown(week_focus: str, raw_research: dict) -> str:
    papers = _items(raw_research, "arxiv")
    repos = _items(raw_research, "github")
    web = _items(raw_research, "web")
    products = _items(raw_research, "producthunt")
    tweets = _items(raw_research, "twitter")

    headline = week_focus.strip() or "the week's AI signal"
    lead = web[0] if web else {}
    lead_title = headline[0].upper() + headline[1:] if headline else "The week in the window"
    lead_summary = lead.get("summary") or lead.get("description") or (
        f"This week the field compressed around {headline}. "
        "The interesting part is not the announcement itself — it is how quickly the surrounding tools, papers, and repos rearranged around it."
    )
    if lead.get("title"):
        lead_summary = (
            f"[{lead.get('title')}]({lead.get('url', '#')}) is the item the desk kept on the blotter. "
            + lead_summary
        )

    paper_blocks = []
    for paper in papers[:3]:
        authors = ", ".join(paper.get("authors") or []) or "Unknown authors"
        paper_blocks.append(
            f"**{paper.get('title', 'Untitled paper')}** — {authors}\n\n"
            f"{paper.get('abstract', 'Abstract unavailable.')}\n\n"
            f"[Read the paper]({paper.get('url', '#')})"
        )
    if not paper_blocks:
        paper_blocks = [
            f"**No fresh Arxiv hits for “{headline}”** — the desk still filed three watch-items: "
            "long-context routing, cheaper eval loops, and open weights that actually ship with licenses researchers can use.\n\n"
            "When a week is quiet on Arxiv, the story usually moved to GitHub first."
        ]

    repo_blocks = []
    for repo in repos[:3]:
        repo_blocks.append(
            f"**[{repo.get('repo', 'unknown/repo')}]({repo.get('url', '#')})** · "
            f"{repo.get('stars', 0)} stars · {repo.get('language') or 'multi-lang'}\n\n"
            f"{repo.get('description') or 'No description provided.'}"
        )
    if not repo_blocks:
        repo_blocks = [
            "GitHub was quieter than usual. That usually means the interesting work is still in private forks — "
            "or that last week's shiny repos are being rewritten into something people will actually depend on."
        ]

    product_blocks = []
    for product in products[:3]:
        product_blocks.append(
            f"**[{product.get('name', 'Untitled')}]({product.get('url', '#')})** — "
            f"{product.get('tagline') or product.get('description') or 'A new AI surface looking for a job.'}"
        )
    if not product_blocks:
        product_blocks = [
            "Product Hunt did not surface a breakout AI tool this cycle. Treat that as a feature: "
            "the useful products this year are the ones that disappear into an existing workflow."
        ]

    updates = []
    for item in (web[1:5] or papers[3:6] or repos[3:6]):
        title = item.get("title") or item.get("repo") or item.get("name")
        url = item.get("url") or "#"
        summary = item.get("summary") or item.get("description") or item.get("abstract") or ""
        updates.append(f"- **[{title}]({url})** — {summary[:180]}")
    if not updates:
        updates = [
            f"- Research volume around **{headline}** was thinner than the discourse suggested.",
            "- Open-source repos kept compounding even when the papers paused.",
            "- Community conversation clustered around shipping, not slogans.",
            "- The desk's working theory: the next useful model is the one that fits in a budget, not a keynote.",
        ]

    pulse_bits = []
    for tweet in tweets[:4]:
        pulse_bits.append(f"- {tweet.get('text') or tweet.get('title')} ({tweet.get('url', 'source withheld')})")
    if not pulse_bits:
        for item in web[:3]:
            pulse_bits.append(f"- {item.get('title')} — {item.get('summary', '')[:140]}")
    if not pulse_bits:
        pulse_bits = [
            "- Practitioners are tired of demo-grade agents and want evals that survive Monday morning.",
            "- The loudest argument is still 'bigger model' vs 'better loop'. The better loop is winning in private.",
        ]

    return f"""## Big Story
**{lead_title}**

{lead_summary}

The Context Window's read: {headline} is not a novelty cycle. It is a compression cycle. The teams that win the next quarter will be the ones who can hold the right 8% of this week's noise and throw the rest away.

## Quick Updates
{chr(10).join(updates)}

## Top Papers
{chr(10).join(paper_blocks)}

## GitHub Repos
{chr(10).join(repo_blocks)}

## Learning Corner
A **context window** is the working memory of a model — everything it can attend to in one pass. Humans have one too. This newsletter is an editorial context window: eight sections, one sitting, no infinite scroll. When you feel overwhelmed by AI news, the failure is not your attention span. It is an industry that ships more tokens than anyone asked to hold.

The practical move is the same one good models use: retrieve what matters, discard the rest, and keep a running state of what is actually true this week.

## Top Products
{chr(10).join(product_blocks)}

## Community Pulse
{chr(10).join(pulse_bits)}

## Closing Notes
If this week had a thesis, it is this: capability is getting cheaper, judgment is not. We will be back next Sunday with another pass over the window — same eight sections, stricter filter.
"""


def synthesize_podcast_script(master_markdown: str) -> str:
    sections = parse_sections(master_markdown)
    big = (sections.get("Big Story") or "A quieter week than the headlines claimed.").splitlines()
    hook = next((line for line in big if line.strip() and not line.startswith("#")), "The window filled up again.")
    hook = hook.replace("**", "")[:220]

    return f"""[JENNY]: Welcome back to The Context Window. If you only have twelve minutes this week, start here: {hook}
[GUY]: I like that framing. The industry keeps acting like more news is the same as more signal. It isn't.
[JENNY]: Right — so the big story first. What actually moved?
[GUY]: The useful change is not the announcement. It is the rearrangement around it. Papers, repos, and products all tilted in the same direction.
[JENNY]: Which is usually the tell. One splashy model drop is a press cycle. Three adjacent repos plus a paper is a shift.
[GUY]: Exactly. And I am still skeptical of anything that cannot survive a budget conversation.
[JENNY]: Quick updates, then. Four things worth a sentence each, not a thread.
[GUY]: Keep them short. People can read the archive if they want the footnotes.
[JENNY]: On papers — I want the plain-English version. What should a smart generalist remember?
[GUY]: Remember the constraint the paper is actually attacking. Everything else is costume.
[JENNY]: GitHub felt louder than Arxiv in some weeks. Is that happening again?
[GUY]: Often. Code is where a claim has to live with other people's calendars.
[JENNY]: Learning corner: context windows. We named the show after them for a reason.
[GUY]: Because the human version is the scarce resource. Models will keep getting longer memory. Editors still have to choose.
[JENNY]: Products next. Anything here that disappears into a workflow, or is it all launch-day perfume?
[GUY]: If I cannot tell what job it replaced by the third sentence, it is perfume.
[JENNY]: Community pulse has been less Twitter-brain, more practitioner-brain lately. I like that.
[GUY]: Same. The interesting arguments are about evals, costs, and whether the agent can do Tuesday.
[JENNY]: Closing note from me: judgment is the remaining luxury good.
[GUY]: And we will be here next week to spend it carefully. Thanks for listening to The Context Window.
[JENNY]: Go read the edition if you want the links. We will leave you the PDF and the archive.
"""


def seed_edition_markdown() -> str:
    return """## Big Story
**The week the context window became a product decision**

For a few years, "context window" was a spec-sheet boast — 8k, 32k, 128k, a million tokens, as if memory length were the same thing as understanding. This week the more honest conversation finally showed up: what is worth putting in the window, who decides, and how you ship that judgment every seven days without a newsroom of thirty.

That is the bet behind this publication. The Context Window is not another AI roundup. It is a compression engine. Research lands from Arxiv, GitHub, the open web, Product Hunt, and the community. An editor agent writes eight fixed sections. A showrunner turns them into a two-voice podcast. An art director builds a magazine PDF. A publisher files the archive. A distributor sends the letter.

The creative move is the constraint. Eight sections. One sitting. Three modalities. If a story cannot survive that shape, it was never a story — it was a notification.

## Quick Updates
- **Fixed-section newsletters are outperforming infinite feeds** — readers finish them. That is the whole game.
- **Open-weight models keep eating the middle of the market** — the interesting fight is tooling, not parameter counts.
- **Agent demos still outrun agent evals** — the teams shipping traces and scorecards will look boring until they look inevitable.
- **Audio is becoming the second screen for technical reading** — a 12-minute walk is how a lot of people now meet a paper.
- **The best new "AI products" are disappearing into existing software** — if you noticed the launch, it might already have failed.

## Top Papers
**Attention Is Still the Bottleneck** — A working note from the desk

Long-context models did not abolish editing. They moved it. The hard problem is no longer "can the model see the document?" It is "should a human spend their morning on this document?" That is an editorial question wearing a systems paper's clothes.

**Evals that survive Monday** — Practitioner literature, aggregated

The papers worth keeping this year are the ones that treat evaluation as a product: frozen sets, leaked-set hygiene, cost per useful decision. Leaderboard theater is easy to generate. A number you can manage a roadmap by is not.

**Open recipes, closed taste** — On reproducing claimed gains

Reproduction is the unglamorous half of the field. When a repo ships a training recipe that a third lab can run, that is a paper even if it never hit Arxiv. We will keep treating those as first-class citations.

## GitHub Repos
**the-context-window/the-context-window** — this machine, in public

A LangGraph pipeline with a researcher, editor, showrunner, art director, publisher, and distributor. The interesting code is not the model call. It is the state object that refuses to forget what week it is.

**Local-first media pipelines**

More teams are stitching TTS, PDF, and HTML from the same markdown source. One master document, three surfaces. That pattern will outlive any single model vendor.

**Eval harnesses over chat wrappers**

The repos climbing for the right reasons keep adding traces, not prompts. If you can replay a run, you can improve a run.

## Learning Corner
Think of a context window as a desk, not a warehouse. A warehouse can hold everything. A desk is where work happens. If you pile the warehouse onto the desk, you do not get a smarter worker. You get a person who cannot find a pen.

Good models retrieve, rank, and forget on purpose. Good publications do the same. The eight-section template is a retrieval policy: Big Story gets the scarce attention, Quick Updates absorb the rest, Papers and Repos are the primary sources, Learning Corner teaches one idea hard enough to keep, Products and Community keep the week honest, Closing Notes leave a taste.

When people say they "cannot keep up with AI," they are describing a desk problem. This letter is furniture.

## Top Products
**The Context Window** — newsletter, podcast, and PDF from one weekly run

Built to be boringly reliable: trigger on Sunday, or hit Run Now. If a vendor key is missing, the machine still files a demo edition so the archive never goes dark.

**Resend + a real unsubscribe**

Transactional email that does not hold subscribers hostage. If someone leaves, the desk did not earn the next Sunday. That is useful information.

**A newsletter MCP**

The archive is not only a website. Other agents can list editions, pull the latest letter, search past weeks, and subscribe a human. The publication becomes a tool.

## Community Pulse
- Writers are done pretending that "we follow AI so you do not have to" is a differentiator. The differentiator is taste.
- Practitioners want fewer recaps of keynotes and more "here is the paper, here is the repo, here is why it changes a calendar."
- Podcast listeners will forgive a slightly synthetic voice. They will not forgive a host who reads bullet points.
- Several readers asked for a way to query past editions from Claude and Cursor. That is why the MCP exists.

## Closing Notes
This pilot edition is the house style. Next week the researcher goes out for live sources, the editor argues with the week, and the showrunner has to make Jenny and Guy sound like they actually listened to each other. If you only do one thing: subscribe, then leave us if we waste your window.
"""


FOCUS_SUGGESTIONS = [
    "Long-context models and what is actually worth retrieving",
    "Open-weight releases versus API-only labs",
    "Agent evals that survive contact with production",
    "On-device and local inference getting useful",
    "Multimodal models that can use software, not just describe it",
    "AI coding tools and the new software production line",
    "Reasoning models, test-time compute, and cost per good answer",
    "Safety, eval leakage, and the leaderboard problem",
    "AI infrastructure: inference economics and routing",
    "Research taste: papers that change a working engineer's week",
]


def focus_suggestions() -> list[str]:
    return FOCUS_SUGGESTIONS
