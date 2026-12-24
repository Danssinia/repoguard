# RepoGuard

Scans public GitHub repositories for leaked secrets and vulnerable
dependencies, and shows what is new, fixed or still open since the last
scan.

> **Status:** in development. The API currently validates repository URLs.

## Run it locally

You need Docker.

```bash
docker compose up -d --build
```

Then open http://localhost:8000/docs.

## Run the tests

You need [uv](https://docs.astral.sh/uv/).

```bash
cd backend
uv run python -m pytest
```