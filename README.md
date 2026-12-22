# Coffee Rating App

Vote for your favourite coffee. Built with Flask, SQLite and plain JavaScript.

![Screenshot of the voting page](docs/screenshot.png)



**Live demo:** https://agent-6b2a842f76372c93e86b--stellular-elf-10c3a4.netlify.app/



## Setup and run

Needs Python 3.10 or newer.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open http://localhost:8000. The database is created at `data/coffee.db` on first run.

## API

| Method | Path | Result |
|---|---|---|
| GET | `/items` | All coffees, most votes first |
| POST | `/items/<id>/vote` | Adds one vote and returns the item; `404` if the id is unknown |

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

The tests cover the listing, persistence across restarts, 404s and 200 concurrent votes.

## Check persistence by hand

```bash
curl -X POST http://localhost:8000/items/1/vote
# stop the server (Ctrl+C), start it again, then:
curl http://localhost:8000/items
curl -i -X POST http://localhost:8000/items/999/vote   # 404
```

## Deploy

Production server (Linux/macOS): `gunicorn --bind 0.0.0.0:8000 --workers 2 --threads 4 app:app`

Windows: `waitress-serve --port=8000 app:app`

Docker, with votes kept in a volume:

```bash
docker build -t coffee-vote .
docker run -p 8000:8000 -v coffee-data:/data coffee-vote
```

On a hosting service, attach a **persistent disk** and set `DATABASE_PATH` to a file on it (for example `/data/coffee.db`). Without one, votes are lost on every redeploy. The disk must be writable by the app (the Docker image runs as a non-root user). Run a single instance, since SQLite is a local file.

## Limits

There are no accounts or rate limits, so anyone can vote any number of times. Add these before using it for a vote that matters.
