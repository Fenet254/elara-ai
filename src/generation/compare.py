import sys
import time

from src.generation import chat

QUESTION = "Which of her projects would impress a backend recruiter, and why?"
NAMES = sys.argv[1:] or ["gemini-3.1-flash-lite", "gemini-3.5-flash-lite", "gemini-3.6-flash"]

started = time.time()
prepared = chat.prepare(QUESTION)
mode = "full brain" if len(prepared) > 3 else "search"
print(f"prepare: {time.time() - started:.1f}s in {mode} mode, about {len(prepared[0]) // 4} prompt tokens\n")

for name in NAMES:
    chat.MODELS = [name]
    chat.COOLDOWN.clear()
    started = time.time()
    first = None
    pieces = []
    fresh = (prepared[0], [], prepared[2], *prepared[3:])
    try:
        for piece in chat.answer_stream(QUESTION, "professional", [], fresh):
            if first is None:
                first = time.time() - started
            pieces.append(piece)
    except chat.AnswerError as error:
        print(f"{name} | FAILED | {error}\n")
        continue
    text = "".join(pieces)
    print(f"{name} | first token {first:.1f}s | total {time.time() - started:.1f}s | {len(text)} chars\n")
