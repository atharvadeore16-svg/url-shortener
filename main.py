import secrets
import string
from datetime import datetime

from fastapi import Depends, FastAPI, HTTPException, Response
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl
from sqlalchemy import DateTime, Integer, String, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

# ---------- Database setup (SQLite) ----------
engine = create_engine("sqlite:///./links.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    pass


class Link(Base):
    __tablename__ = "links"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String(10), unique=True, index=True)
    original_url: Mapped[str] = mapped_column(String(2048), unique=True)
    clicks: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


Base.metadata.create_all(engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ---------- Schemas (Pydantic) ----------
class LinkCreate(BaseModel):
    url: HttpUrl  # invalid URL par FastAPI khud 422 error dega


class LinkOut(BaseModel):
    code: str
    short_url: str
    original_url: str


class LinkStats(BaseModel):
    code: str
    original_url: str
    clicks: int
    created_at: datetime


# ---------- Helpers ----------
ALPHABET = string.ascii_letters + string.digits


def generate_code(db: Session, length: int = 6) -> str:
    while True:
        code = "".join(secrets.choice(ALPHABET) for _ in range(length))
        if not db.scalar(select(Link).where(Link.code == code)):
            return code


# ---------- API ----------
app = FastAPI(title="URL Shortener API")


@app.post("/shorten", response_model=LinkOut, status_code=201)
def shorten(data: LinkCreate, response: Response, db: Session = Depends(get_db)):
    original = str(data.url)

    # Duplicate URL: naya code nahi banega, purana wapas milega (200)
    existing = db.scalar(select(Link).where(Link.original_url == original))
    if existing:
        response.status_code = 200
        link = existing
    else:
        link = Link(code=generate_code(db), original_url=original)
        db.add(link)
        db.commit()
        db.refresh(link)

    return LinkOut(
        code=link.code,
        short_url=f"http://127.0.0.1:8000/{link.code}",
        original_url=link.original_url,
    )


@app.get("/stats/{code}", response_model=LinkStats)
def stats(code: str, db: Session = Depends(get_db)):
    link = db.scalar(select(Link).where(Link.code == code))
    if not link:
        raise HTTPException(status_code=404, detail="Short code not found")
    return LinkStats(
        code=link.code,
        original_url=link.original_url,
        clicks=link.clicks,
        created_at=link.created_at,
    )


@app.get("/{code}")
def redirect(code: str, db: Session = Depends(get_db)):
    link = db.scalar(select(Link).where(Link.code == code))
    if not link:
        raise HTTPException(status_code=404, detail="Short code not found")
    link.clicks += 1
    db.commit()
    return RedirectResponse(link.original_url, status_code=307)