from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

import models
import schemas
from database import get_db
from security import get_current_user
from routers.posts import build_post_response, reaction_counts

import rules

router = APIRouter()


@router.get("/{topic}/most-active", response_model=list[schemas.PostResponse])
def most_active(
    topic: schemas.Topic,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    now = rules.utc_now().replace(tzinfo=None)

    posts = db.query(models.Post).join(models.PostTopic).filter(
        models.PostTopic.topic == topic,
        models.Post.expires_at > now
    ).order_by(
        models.Post.created_at.desc(),
        models.Post.id.asc()
    ).all()

    most_active_post = None
    best_rank = None

    for post in posts:
        counts = reaction_counts(post.id, db)
        activity = counts["like_count"] + counts["dislike_count"]

        rank = rules.ranking_key(activity, post.created_at, post.id)

        if best_rank is None or rank > best_rank:
            best_rank = rank
            most_active_post = post

    if most_active_post is None:
        return []

    return [build_post_response(most_active_post, db, now)]