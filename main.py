from fastapi import Depends, FastAPI
from sqlalchemy import select
from sqlalchemy.orm import Session
from database import Base, engine, get_db
from models import Link, Movie, Rating, Tag

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Movies REST API (SQLite + SQLAlchemy)")


@app.get("/")
def root():
    return {"hello": "world"}


@app.get("/movies")
def get_movies(db: Session = Depends(get_db)):
    return db.scalars(select(Movie)).all()


@app.get("/links")
def get_links(db: Session = Depends(get_db)):
    return db.scalars(select(Link)).all()


@app.get("/ratings")
def get_ratings(db: Session = Depends(get_db)):
    return db.scalars(select(Rating)).all()


@app.get("/tags")
def get_tags(db: Session = Depends(get_db)):
    return db.scalars(select(Tag)).all()