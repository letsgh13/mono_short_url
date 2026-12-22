import secrets
import sqlite3
import string
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Response
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl

from config import Settings, get_settings
from db import get_db, init_db

ALPHABET = string.ascii_lowercase + string.digits
MAX_CODE_ATTEMPTS = 10


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db(get_settings().db_path)
    yield


app = FastAPI(title="Skracacz linków", lifespan=lifespan)


class LinkIn(BaseModel):
    url: HttpUrl


class LinkOut(BaseModel):
    code: str
    short_url: str
    url: str


class LinkStats(BaseModel):
    code: str
    url: str
    clicks: int


def generate_code(length: int) -> str:
    return "".join(secrets.choice(ALPHABET) for _ in range(length))


@app.post("/links", response_model=LinkOut, status_code=201)
def create_link(
    payload: LinkIn,
    db: sqlite3.Connection = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> LinkOut:
    url = str(payload.url)
    for _ in range(MAX_CODE_ATTEMPTS):
        code = generate_code(settings.code_length)
        try:
            db.execute("INSERT INTO links (code, url) VALUES (?, ?)", (code, url))
            db.commit()
        except sqlite3.IntegrityError:  # kolizja kodu - losujemy ponownie
            continue
        return LinkOut(code=code, short_url=f"/r/{code}", url=url)
    raise HTTPException(status_code=503, detail="Nie udało się wygenerować kodu")


@app.get("/r/{code}")
def redirect(
    code: str,
    db: sqlite3.Connection = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> RedirectResponse:
    row = db.execute(
        "UPDATE links SET clicks = clicks + 1 WHERE code = ? RETURNING url", (code,)
    ).fetchone()
    db.commit()
    if row is None:
        raise HTTPException(status_code=404, detail="Nie ma takiego kodu")
    return RedirectResponse(row["url"], status_code=settings.redirect_status)


@app.get("/links/{code}/stats", response_model=LinkStats)
def stats(code: str, db: sqlite3.Connection = Depends(get_db)) -> LinkStats:
    row = db.execute("SELECT code, url, clicks FROM links WHERE code = ?", (code,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Nie ma takiego kodu")
    return LinkStats(**dict(row))


@app.delete("/links/{code}", status_code=204, response_class=Response)
def delete_link(code: str, db: sqlite3.Connection = Depends(get_db)) -> None:
    cursor = db.execute("DELETE FROM links WHERE code = ?", (code,))
    db.commit()
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Nie ma takiego kodu")
