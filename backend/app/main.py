from fastapi import FastAPI

app = FastAPI(title="RepoGuard")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
