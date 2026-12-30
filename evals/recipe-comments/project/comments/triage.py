"""Decides what to do with a comment."""

import anthropic

client = anthropic.Anthropic()

PROMPT = """You help run a recipe website. Read the comment and decide who should see it.

Think about whether the reader wants an answer from the author, or is telling us that something in the
recipe is wrong, such as a missing ingredient, a wrong amount or a wrong baking time. A reader who says
it did not work for them is not always reporting a mistake.

Explain your decision in a short paragraph. Then, on the last line, write "ask the author",
"tell the test kitchen" or "just publish".

Recipe: {title}
Comment: {comment}"""


def triage(title: str, comment: str) -> str:
    """Returns "author", "kitchen" or "publish"."""
    message = client.messages.create(
        model="claude-sonnet-5-6",
        max_tokens=2000,
        messages=[{"role": "user", "content": PROMPT.format(title=title, comment=comment)}],
    )
    text = next(block.text for block in message.content if block.type == "text")
    last_line = text.strip().splitlines()[-1].lower()
    if "author" in last_line:
        return "author"
    if "kitchen" in last_line:
        return "kitchen"
    return "publish"
