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

You need Docker, [uv](https://docs.astral.sh/uv/) and a `.env` file (copy
`.env.example`). Tests use their own database, `repoguard_test`, so they never
touch your development data.

Create it once (and again after `docker compose down -v`):

```bash
docker compose up -d db --wait
docker compose exec db sh -c 'createdb -U "$POSTGRES_USER" repoguard_test'
```

Then run the tests:

```bash
cd backend
uv run --env-file ../.env python -m pytest
```
