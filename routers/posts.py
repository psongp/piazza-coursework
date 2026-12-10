from typing import Literal
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

import models
import schemas
from database import get_db
from security import get_current_user

router = APIRouter()


@router.post("", response_model=schemas.PostResponse, status_code=201)
def create_post(
    post_data: schemas.PostCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    created_at = datetime.now(timezone.utc)
    expires_at = post_data.expires_at.astimezone(timezone.utc)

    if expires_at <= created_at:
        raise HTTPException(status_code=422, detail="Invalid expiry time")

    post = models.Post(
        author_id=current_user.id,
        title=post_data.title,
        body=post_data.body,
        created_at=created_at.replace(tzinfo=None),
        expires_at=expires_at.replace(tzinfo=None)
    )

    db.add(post)
    db.flush()

    topics = list(dict.fromkeys(post_data.topics))

    for topic in topics:
        post_topic = models.PostTopic(
            post_id=post.id,
            topic=topic
        )
        db.add(post_topic)

    db.commit()
    db.refresh(post)

    return {
        "id": post.id,
        "author": current_user.email,
        "title": post.title,
        "body": post.body,
        "topics": topics,
        "created_at": created_at,
        "expires_at": expires_at,
        "status": "Live",
        "like_count": 0,
        "dislike_count": 0,
        "comments": []
    }

def build_post_response(post, db, now):
    author = db.query(models.User).filter(
        models.User.id == post.author_id
    ).first()

    post_topics = db.query(models.PostTopic).filter(
        models.PostTopic.post_id == post.id
    ).all()

    return {
        "id": post.id,
        "author": author.email,
        "title": post.title,
        "body": post.body,
        "topics": [item.topic for item in post_topics],
        "created_at": post.created_at.replace(tzinfo=timezone.utc),
        "expires_at": post.expires_at.replace(tzinfo=timezone.utc),
        "status": "Expired" if now >= post.expires_at else "Live",
        "like_count": 0,
        "dislike_count": 0,
        "comments": []
    }

@router.get("/{post_id}", response_model=schemas.PostResponse)
def get_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    post = db.query(models.Post).filter(
        models.Post.id == post_id
    ).first()

    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")

    now = datetime.now(timezone.utc).replace(tzinfo=None)

    return build_post_response(post, db, now)

@router.get("", response_model=list[schemas.PostResponse])
def get_posts(
    topic: schemas.Topic | None = None,
    status: Literal["Live", "Expired"] | None = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    now = datetime.now(timezone.utc).replace(tzinfo=None)

    query = db.query(models.Post)

    if topic is not None:
        query = query.join(models.PostTopic).filter(
            models.PostTopic.topic == topic
        )

    if status == "Live":
        query = query.filter(models.Post.expires_at > now)

    if status == "Expired":
        query = query.filter(models.Post.expires_at <= now)

    posts = query.all()

    return [build_post_response(post, db, now) for post in posts]