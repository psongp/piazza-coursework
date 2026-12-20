from fastapi import FastAPI

import models
from database import engine
from routers import auth, posts, topics


def create_app(database_engine=engine):
    models.Base.metadata.create_all(bind=database_engine)

    app = FastAPI()

    app.include_router(auth.router, prefix="/auth")
    app.include_router(posts.router, prefix="/posts")
    app.include_router(topics.router, prefix="/topics")

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return app


app = create_app()