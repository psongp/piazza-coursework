from datetime import datetime, timedelta

from rules import is_expired, reaction_action, ranking_key


def test_expiry_boundaries():
    expiry = datetime(2030, 1, 1, 12, 0)

    assert not is_expired(
        expiry, expiry - timedelta(microseconds=1)
    )

    assert is_expired(expiry, expiry)

    assert is_expired(
        expiry, expiry + timedelta(microseconds=1)
    )


def test_reaction_transitions():
    assert reaction_action(None, "like") == "create"
    assert reaction_action("like", "like") == "unchanged"
    assert reaction_action("like", "dislike") == "replace"
    assert reaction_action("dislike", "like") == "replace"


def test_ranking_tie_breakers():
    older = datetime(2030, 1, 1, 12, 0)
    newer = older + timedelta(minutes=1)

    assert ranking_key(2, older, 1) > ranking_key(1, newer, 2)
    assert ranking_key(1, newer, 2) > ranking_key(1, older, 1)
    assert ranking_key(1, older, 1) > ranking_key(1, older, 2)