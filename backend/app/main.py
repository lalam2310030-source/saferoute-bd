from fastapi import FastAPI

app = FastAPI(title="SafeRoute BD API")


@app.get("/health")
def health():
    return {"status": "ok", "project": "SafeRoute BD"}