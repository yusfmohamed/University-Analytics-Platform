from fastapi import FastAPI

app = FastAPI(title="University API")


@app.get("/")
def home():
    return {"message": "University API is running"}