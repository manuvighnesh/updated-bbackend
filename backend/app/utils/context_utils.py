from app.config import MAX_CONTEXT_CHARS

def get_context_slice(text: str):
    if not text:
        return "", False

    if len(text) <= MAX_CONTEXT_CHARS:
        return text, False

    return text[:MAX_CONTEXT_CHARS], True