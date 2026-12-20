# imports FastAPI class from fastapi package 
from fastapi import FastAPI

import models
from database import engine
from routers import auth, posts, topics

models.Base.metadata.create_all(bind=engine)

# ini' reference variable 'app' with a ref to FastAPI obj'
app = FastAPI(swagger_ui_parameters={"persistAuthorization": True})

app.include_router(auth.router, prefix="/auth")
app.include_router(posts.router, prefix="/posts")
app.include_router(topics.router, prefix="/topics")


# get meth' provided by FastAPI class
# FastAPI obj' has get(), post(), put(), delete(), patch()
@app.get("/health")
def health():
    return {"status": "ok"}
