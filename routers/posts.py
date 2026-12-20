from typing import Literal
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

import models
import schemas
from database import get_db
from security import get_current_user

import rules

router = APIRouter()


@router.post("", response_model=schemas.PostResponse, status_code=201)
def create_post(
    post_data: schemas.PostCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    created_at = rules.utc_now()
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

    counts = reaction_counts(post.id, db)
    return {
        "id": post.id,
        "author": author.email,
        "title": post.title,
        "body": post.body,
        "topics": [item.topic for item in post_topics],
        "created_at": post.created_at.replace(tzinfo=timezone.utc),
        "expires_at": post.expires_at.replace(tzinfo=timezone.utc),
        "status": "Expired" if rules.is_expired(post.expires_at, now) else "Live",
        "like_count": counts["like_count"],
        "dislike_count": counts["dislike_count"],
        "comments": get_comments(post.id, db)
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

    now = rules.utc_now().replace(tzinfo=None)

    return build_post_response(post, db, now)

@router.get("", response_model=list[schemas.PostResponse])
def get_posts(
    topic: schemas.Topic | None = None,
    status: Literal["Live", "Expired"] | None = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    now = rules.utc_now().replace(tzinfo=None)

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

def reaction_counts(post_id, db):
    likes = db.query(models.Reaction).filter(
        models.Reaction.post_id == post_id,
        models.Reaction.value == "like"
    ).count()

    dislikes = db.query(models.Reaction).filter(
        models.Reaction.post_id == post_id,
        models.Reaction.value == "dislike"
    ).count()

    return {
        "like_count": likes,
        "dislike_count": dislikes
    }

@router.put("/{post_id}/reaction", response_model=schemas.ReactionResponse)
def set_reaction(
    post_id: int,
    reaction_data: schemas.ReactionCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    post = db.query(models.Post).filter(
        models.Post.id == post_id
    ).first()

    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")

    now = rules.utc_now().replace(tzinfo=None)

    if rules.is_expired(post.expires_at, now):
        raise HTTPException(status_code=409, detail="Post has expired")

    if post.author_id == current_user.id:
        raise HTTPException(status_code=403, detail="Cannot react to own post")

    reaction = db.query(models.Reaction).filter(
        models.Reaction.post_id == post_id,
        models.Reaction.user_id == current_user.id
    ).first()

    previous = None if reaction is None else reaction.value

    action = rules.reaction_action(previous, reaction_data.value)

    if action == "create":
        reaction = models.Reaction(
            post_id=post_id,
            user_id=current_user.id,
            value=reaction_data.value
        )

        db.add(reaction)

    elif action == "replace":
        reaction.value = reaction_data.value

    db.commit()

    return reaction_counts(post_id, db)

@router.post(
    "/{post_id}/comments",
    response_model=schemas.CommentResponse,
    status_code=201
)
def create_comment(
    post_id: int,
    comment_data: schemas.CommentCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    post = db.query(models.Post).filter(
        models.Post.id == post_id
    ).first()

    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")

    now = rules.utc_now().replace(tzinfo=None)

    if rules.is_expired(post.expires_at, now):
        raise HTTPException(status_code=409, detail="Post has expired")

    comment = models.Comment(
        post_id=post_id,
        author_id=current_user.id,
        body=comment_data.body,
        created_at=now
    )

    db.add(comment)
    db.commit()
    db.refresh(comment)

    return {
        "id": comment.id,
        "author": current_user.email,
        "body": comment.body,
        "created_at": comment.created_at.replace(tzinfo=timezone.utc)
    }

def get_comments(post_id, db):
    comments = db.query(models.Comment).filter(
        models.Comment.post_id == post_id
    ).order_by(models.Comment.id).all()

    results = []

    for comment in comments:
        author = db.query(models.User).filter(
            models.User.id == comment.author_id
        ).first()

        results.append({
            "id": comment.id,
            "author": author.email,
            "body": comment.body,
            "created_at": comment.created_at.replace(tzinfo=timezone.utc)
        })

    return results