"""Fetches recent AI papers from Arxiv using the arxiv Python client."""

import arxiv


async def fetch_arxiv_papers(topic: str, max_results: int = 10) -> list[dict]:
    client = arxiv.Client()
    search = arxiv.Search(
        query=f"ti:{topic} OR abs:{topic}",
        max_results=max_results,
        sort_by=arxiv.SortCriterion.SubmittedDate,
        sort_order=arxiv.SortOrder.Descending,
    )

    papers = []
    for result in client.results(search):
        papers.append(
            {
                "title": result.title,
                "authors": [a.name for a in result.authors[:3]],
                "abstract": result.summary[:500],
                "url": result.entry_id,
                "published": result.published.isoformat() if result.published else None,
            }
        )

    return papers
