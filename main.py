# imports FastAPI class from fastapi package 
from fastapi import FastAPI

# ini' reference variable 'app' with a ref to FastAPI obj'
app = FastAPI()


# get meth' provided by FastAPI class
# FastAPI obj' has get(), post(), put(), delete(), patch()
@app.get("/health")
def health():
    return {"status": "ok"}
