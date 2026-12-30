"""Puts comments in the inboxes of authors and the test kitchen."""

from sqlalchemy import create_engine, text

engine = create_engine("postgresql:///cookalong")


def _insert(inbox: str, recipe_id: int, comment_id: int) -> None:
    with engine.begin() as db:
        db.execute(
            text("INSERT INTO inbox (name, recipe_id, comment_id) VALUES (:n, :r, :c)"),
            {"n": inbox, "r": recipe_id, "c": comment_id},
        )


def notify_author(recipe_id: int, comment_id: int) -> None:
    _insert("author", recipe_id, comment_id)


def notify_kitchen(recipe_id: int, comment_id: int) -> None:
    _insert("kitchen", recipe_id, comment_id)


def publish(comment_id: int) -> None:
    with engine.begin() as db:
        db.execute(text("UPDATE comments SET published = true WHERE id = :c"), {"c": comment_id})
