from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, CheckConstraint

from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)


class Post(Base):
    __tablename__ = "posts"
    __table_args__ = (
    CheckConstraint("expires_at > created_at"),
)

    id = Column(Integer, primary_key=True, index=True)
    author_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String, nullable=False)
    body = Column(String, nullable=False)
    created_at = Column(DateTime, nullable=False)
    expires_at = Column(DateTime, nullable=False)


class PostTopic(Base):
    __tablename__ = "post_topics"
    __table_args__ = (
    CheckConstraint("topic IN ('Politics', 'Health', 'Sport', 'Tech')"),
)

    post_id = Column(Integer, ForeignKey("posts.id"), primary_key=True)
    topic = Column(String, primary_key=True)

class Reaction(Base):
    __tablename__ = "reactions"
    __table_args__ = (
    CheckConstraint("value IN ('like', 'dislike')"),
)

    post_id = Column(Integer, ForeignKey("posts.id"), primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), primary_key=True)
    value = Column(String, nullable=False)

class Comment(Base):
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("posts.id"), nullable=False)
    author_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    body = Column(String, nullable=False)
    created_at = Column(DateTime, nullable=False)