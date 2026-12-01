from sqlalchemy import Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column
from database import Base


class Movie(Base):
    __tablename__ = "movies"

    movieId: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String, nullable=False)
    genres: Mapped[str] = mapped_column(String, nullable=False)


class Link(Base):
    __tablename__ = "links"

    movieId: Mapped[int] = mapped_column(
        Integer, ForeignKey("movies.movieId"), primary_key=True
    )
    imdbId: Mapped[str] = mapped_column(String, nullable=False)
    tmdbId: Mapped[int | None] = mapped_column(Integer, nullable=True)


class Rating(Base):
    __tablename__ = "ratings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    userId: Mapped[int] = mapped_column(Integer, index=True, nullable=False)
    movieId: Mapped[int] = mapped_column(
        Integer, ForeignKey("movies.movieId"), index=True, nullable=False
    )
    rating: Mapped[float] = mapped_column(Float, nullable=False)
    timestamp: Mapped[int] = mapped_column(Integer, nullable=False)


class Tag(Base):
    __tablename__ = "tags"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    userId: Mapped[int] = mapped_column(Integer, index=True, nullable=False)
    movieId: Mapped[int] = mapped_column(
        Integer, ForeignKey("movies.movieId"), index=True, nullable=False
    )
    tag: Mapped[str] = mapped_column(String, nullable=False)
    timestamp: Mapped[int] = mapped_column(Integer, nullable=False)