from app.store.repository import LocalJsonStore


def test_local_store_round_trip(tmp_path):
    store = LocalJsonStore(tmp_path)
    created = store.create_archive(
        {
            "edition_number": 1,
            "title": "Aperture week",
            "content_markdown": "## Big Story\nSomething mattered.",
            "week_focus": "evals",
            "signal_score": 61,
        }
    )
    assert created["id"]
    assert store.next_edition_number() == 2
    assert store.get_archive(1)["title"] == "Aperture week"
    assert store.search_archives("mattered")[0]["edition_number"] == 1

    sub = store.upsert_subscriber("Reader@example.com")
    assert sub["email"] == "reader@example.com"
    assert store.active_subscriber_count() == 1
    gone = store.unsubscribe(sub["unsubscribe_token"])
    assert gone["status"] == "unsubscribed"
    assert store.active_subscriber_count() == 0
