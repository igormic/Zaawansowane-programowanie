import csv
from database import Base, SessionLocal, engine
from models import Link, Movie, Rating, Tag


def seed_database():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        if db.query(Movie).first() is None:
            print("Ładowanie movies.csv...")
            with open("data/movies.csv", mode="r", encoding="utf-8") as f:
                movies_data = [
                    {
                        "movieId": int(row["movieId"]),
                        "title": row["title"],
                        "genres": row["genres"],
                    }
                    for row in csv.DictReader(f)
                ]
            db.bulk_insert_mappings(Movie, movies_data)
            db.commit()

        if db.query(Link).first() is None:
            print("Ładowanie links.csv...")
            with open("data/links.csv", mode="r", encoding="utf-8") as f:
                links_data = [
                    {
                        "movieId": int(row["movieId"]),
                        "imdbId": row["imdbId"],
                        "tmdbId": int(row["tmdbId"]) if row["tmdbId"] else None,
                    }
                    for row in csv.DictReader(f)
                ]
            db.bulk_insert_mappings(Link, links_data)
            db.commit()

        if db.query(Rating).first() is None:
            print("Ładowanie ratings.csv...")
            with open("data/ratings.csv", mode="r", encoding="utf-8") as f:
                ratings_data = [
                    {
                        "userId": int(row["userId"]),
                        "movieId": int(row["movieId"]),
                        "rating": float(row["rating"]),
                        "timestamp": int(row["timestamp"]),
                    }
                    for row in csv.DictReader(f)
                ]
            db.bulk_insert_mappings(Rating, ratings_data)
            db.commit()

        if db.query(Tag).first() is None:
            print("Ładowanie tags.csv...")
            with open("data/tags.csv", mode="r", encoding="utf-8") as f:
                tags_data = [
                    {
                        "userId": int(row["userId"]),
                        "movieId": int(row["movieId"]),
                        "tag": row["tag"],
                        "timestamp": int(row["timestamp"]),
                    }
                    for row in csv.DictReader(f)
                ]
            db.bulk_insert_mappings(Tag, tags_data)
            db.commit()

        print("Baza SQLite została zasilona danymi.")
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()