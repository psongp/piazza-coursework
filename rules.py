from datetime import datetime, timezone


def utc_now():
    return datetime.now(timezone.utc)


def is_expired(expires_at, now):
    return now >= expires_at

def reaction_action(previous, requested):
    if previous is None:
        return "create"

    if previous == requested:
        return "unchanged"

    return "replace"


def ranking_key(activity, created_at, post_id):
    return (activity, created_at, -post_id)