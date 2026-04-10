from fastapi import FastAPI

app = FastAPI(title="my-app")


@app.get("/")
def root():
    return {"message": "Welcome to my-app!"}


@app.get("/health")
def health():
    return {"status": "ok"}
