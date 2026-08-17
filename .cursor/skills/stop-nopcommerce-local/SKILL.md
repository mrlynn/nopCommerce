---
name: stop-nopcommerce-local
description: Use when the user asks to stop, shut down, kill, quit, or tear down a locally running nopCommerce / Nop.Web site, free ports 5000/5001/80, or go back and forth with a local start.
---

# Stop nopCommerce locally

Do the work. Do not only print instructions unless the user asks for a guide.

To start the site, use **run-nopcommerce-local**.

## Run this first

```bash
python3 .cursor/skills/stop-nopcommerce-local/scripts/stop.py
```

The script is idempotent. `not running` and exit 0 means there was nothing to stop. Pass `--dry-run` to print the plan without signaling.

It only stops:

- Processes whose command line is Nop.Web / `dotnet` + this project (typically Kestrel on `http://localhost:5000` and `https://localhost:5001`)
- This repo’s Postgres compose stack (`postgresql-docker-compose.yml`, containers `nopcommerce` and `nopcommerce_postgres_server` on port 80)

It does **not** stop Homebrew/system PostgreSQL, Docker Desktop, Cursor, or an unrelated process that happens to bind 5000 (on macOS that is often AirPlay/Control Center).

## After it returns

Tell the user the site is down (or was already down). They can start again with **run-nopcommerce-local** — `detect.py` will reuse the existing database and `appsettings.json`.

## Do not

- `kill -9` by port alone
- `brew services stop postgresql@16` unless the user asked to stop the database
- `docker compose down -v` (that deletes the compose database)
- Stop `docker-compose.yml` (SQL Server) unless that is how this machine was started
