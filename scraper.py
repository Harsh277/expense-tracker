import sqlite3
import requests
from datetime import datetime

DATABASE_FILE = "digest.db"


def get_db_connection():
    conn = sqlite3.connect(DATABASE_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            score INTEGER NOT NULL,
            url TEXT NOT NULL UNIQUE,
            comments INTEGER NOT NULL,
            scraped_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def is_duplicate(url):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT 1 FROM posts WHERE url = ?", (url,))
    result = cursor.fetchone()
    conn.close()
    return result is not None


def insert_post(title, score, url, comments, scraped_at):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO posts (title, score, url, comments, scraped_at) VALUES (?, ?, ?, ?, ?)",
        (title, score, url, comments, scraped_at)
    )
    conn.commit()
    conn.close()


def fetch_top_stories():
    response = requests.get("https://hacker-news.firebaseio.com/v0/topstories.json")
    story_ids = response.json()[:50]

    stories = []
    for story_id in story_ids:
        response = requests.get(f"https://hacker-news.firebaseio.com/v0/item/{story_id}.json")
        story = response.json()
        if story and story.get("title"):
            stories.append(story)

    return stories


def get_all_posts():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT title, score, url, comments, scraped_at FROM posts ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    return [{"title": r[0], "score": r[1], "url": r[2], "comments": r[3], "scraped_at": r[4]} for r in rows]


def main():
    init_db()

    print("Fetching top 50 stories from Hacker News...")
    stories = fetch_top_stories()

    new_posts = 0
    scraped_at = datetime.now().isoformat()

    for story in stories:
        title = story["title"]

        score = story.get("score", 0)
        url = story.get("url", f"https://news.ycombinator.com/item?id={story['id']}")
        comments = story.get("descendants", 0)

        if not is_duplicate(url):
            insert_post(title, score, url, comments, scraped_at)
            new_posts += 1

    print(f"Scraping complete. Added {new_posts} new posts.")


if __name__ == "__main__":
    main()
