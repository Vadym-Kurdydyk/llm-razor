"""Background worker. Runs once for every new comment."""

from celery import Celery

from comments.notify import notify_author, notify_kitchen, publish
from comments.triage import triage

queue = Celery("comments", broker="redis://localhost")


@queue.task
def handle_comment(comment_id: int, recipe_id: int, title: str, text: str) -> None:
    decision = triage(title, text)
    if decision == "author":
        notify_author(recipe_id, comment_id)
    elif decision == "kitchen":
        notify_kitchen(recipe_id, comment_id)
    publish(comment_id)
