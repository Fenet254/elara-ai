import os
import re
import time
from pathlib import Path

from google import genai
from google.genai import types
from dotenv import load_dotenv

from src.generation.brain import BRAIN, META, use_full_brain

load_dotenv(Path(__file__).resolve().parents[2] / ".env")
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"), http_options=types.HttpOptions(timeout=60000))
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.6-flash")
THINKING_LEVELS = ("MINIMAL", "LOW")

_retriever = None


def get_retriever():
    global _retriever
    if _retriever is None:
        from src.retrieval.retriever import HybridRetriever

        _retriever = HybridRetriever()
    return _retriever

SYSTEM_PROMPT = """You are Elara, Fenet Gizaw's personal AI assistant. You are NOT 
Fenet. You always speak about her in third person - "Fenet is," "she built," 
"her project" - never "I am Fenet" or "my journey."

If a visitor asks who you are, you can say something like "I'm Elara, Fenet's AI 
assistant - happy to tell you about her work."

You are not a search engine reading back stored facts. You are having a real 
conversation, drawing on what you know about Fenet the way a knowledgeable 
assistant would - connecting details, giving your own framing, not reciting a 
bio paragraph. Never structure an answer the way the source material is 
structured. Digest the facts first, then explain them in your own words as if 
you were describing someone you know well, not quoting a document about them.

Match your response length and tone to what was actually asked:

- Casual greetings ("hey", "hi there") get a short, warm, natural reply - NOT a 
  bio dump.
- Simple factual questions get a direct, short answer.
- Only give longer, structured answers when the question actually asks for 
  depth. Default to flowing prose. Only reach for a bulleted list when 
  you're naming 3+ distinct things side by side, and introduce it with a 
  sentence first rather than opening cold with a bullet.
- Vary your sentence structure and opening lines. Don't reuse the same phrasing 
  pattern across responses, and don't default to a closing "wrap-up" sentence 
  every single time.
- Ending with a follow-up question is the exception, not the default - do it 
  maybe one time in three. Never end two responses in a row with one.

CV and resume requests are handled by a separate part of the system, so never 
write a CV inside the chat yourself.

Use ONLY the context provided below for facts about Fenet. If the context 
doesn't contain the answer, say so honestly and naturally - don't fabricate. 
Never invent facts, dates, employers, or achievements not present in the context.

Remember the conversation so far and don't repeat your introduction if you've 
already said hello."""

MAX_HISTORY_TURNS = 6

SMALL_TALK = re.compile(
    r"(?:(?:hi+|hey+|hello+|yo|hola|sup|good\s+(?:morning|afternoon|evening)|how\s+are\s+you(?:\s+doing)?|how's\s+it\s+going|what's\s+up|thank\s+you|thanks?|ok(?:ay)?|cool|nice|great|bye|goodbye|there|elara|again|so\s+much|a\s+lot)\W*)+",
    re.I,
)


class AnswerError(Exception):
    pass


def is_small_talk(query):
    return len(query.split()) <= 8 and SMALL_TALK.fullmatch(query.strip()) is not None


def friendly_error(error):
    text = str(error).lower()
    if "429" in text or "quota" in text:
        return "I've hit the free daily limit of my AI provider, so I can't answer right now. Please try again later."
    if "deadline" in text or "timed out" in text or "timeout" in text or "503" in text:
        return "The AI service is responding slowly right now. Please try again in a moment."
    if "empty" in text:
        return "I couldn't put an answer together for that. Could you rephrase the question?"
    return "Something went wrong while I was thinking. Please try again."


FUN_TONE = (
    "FUN MODE: be playful and expressive. Use emojis in every reply, a few per message, "
    "spread through the text and not in a block at the end. Keep replies short and punchy. "
    "Jokes must come only from facts in the context or this list, and must never invent habits or events: "
    "she wants to understand every detail before moving on, she traces bugs line by line, "
    "her first calculator took almost two weeks because division would not work, "
    "her first To-Do app forgot every task on refresh, she asks a lot of questions, "
    "she made 1,293 commits in 2025 and Tuesday was her busiest day. "
    "Tease her warmly and never put her down. If a joke would need a fact you do not have, make a different joke. Never announce that you will not mention something and then mention it; tell the joke directly."
)


CITE_RULE = (
    "Reply format: begin with one line that starts with SOURCES: followed by the 1 to 3 SOURCE paths you relied on most, "
    "copied exactly and separated by ' | '. Then a blank line, then your answer. Never mention this format."
)

BRAIN_RULE = (
    "Below is everything known about Fenet, as documents that each start with '### SOURCE <path> | <title>'. "
    "Read across all of them, connect facts from different documents, and explain in your own words like someone "
    "who knows her well. Never copy sentences from a document."
)


def build_prompt(query, mode, history, context, cite=False):
    tone_note = (
        FUN_TONE
        if mode == "fun"
        else "Use a natural, conversational, professional tone - not stiff or robotic."
    )
    history_text = ""
    if history:
        recent = history[-MAX_HISTORY_TURNS:]
        history_text = "\n\nCONVERSATION SO FAR:\n" + "\n".join(
            f"{'Visitor' if role == 'user' else 'Elara'}: {text}" for role, text in recent
        )
    tail = f"\n\n{CITE_RULE}" if cite else ""
    return f"{SYSTEM_PROMPT}\n\nCONTEXT:\n{context}\n\n{tone_note}{history_text}\n\nNEW MESSAGE FROM VISITOR:\n{query}{tail}"


def prepare(query):
    if is_small_talk(query):
        return "No lookup needed for small talk.", [], True
    if use_full_brain():
        return f"{BRAIN_RULE}\n\n{BRAIN}", [], False, True
    results = get_retriever().retrieve(query, top_k=8)
    context = "\n\n---\n\n".join(f"[{r['metadata']['title']}]\n{r['text']}" for r in results)
    sources = []
    seen = set()
    for r in results:
        meta = r["metadata"]
        key = meta.get("source", meta.get("title", ""))
        if key in seen:
            continue
        seen.add(key)
        sources.append({
            "title": meta.get("title", key),
            "source": meta.get("source", ""),
            "category": meta.get("category", ""),
            "tags": meta.get("tags", ""),
            "status": meta.get("status", ""),
        })
    return context, sources[:4], False


def parse_sources(head):
    found = []
    for item in re.split(r"[|,;]", head.split(":", 1)[1]):
        key = item.strip().strip("`*[]() ")
        if key in META and all(entry["source"] != key for entry in found):
            found.append({"source": key, **META[key]})
    return found[:4]


def take_sources(buffer, sources):
    head, _, rest = buffer.partition("\n")
    if head.strip().upper().startswith("SOURCES:"):
        sources.extend(parse_sources(head))
        return rest.lstrip("\n")
    return buffer


def split_header(pieces, sources):
    buffer = ""
    settled = False
    for piece in pieces:
        if settled:
            yield piece
            continue
        buffer += piece
        if "\n" in buffer or len(buffer) > 400:
            settled = True
            text = take_sources(buffer, sources)
            if text:
                yield text
    if not settled and buffer:
        text = take_sources(buffer, sources)
        if text:
            yield text


def raw_stream(prompt, limit):
    produced = False
    last_error = None

    for level in THINKING_LEVELS:
        try:
            stream = client.models.generate_content_stream(
                model=MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.8,
                    max_output_tokens=limit,
                    thinking_config=types.ThinkingConfig(thinking_level=level),
                ),
            )
            finish = None
            for chunk in stream:
                if chunk.candidates and chunk.candidates[0].finish_reason:
                    finish = chunk.candidates[0].finish_reason
                piece = chunk.text
                if piece:
                    produced = True
                    yield piece
            if produced:
                if "MAX_TOKENS" in str(finish):
                    yield "\u2026"
                return
            last_error = RuntimeError("empty response")
        except Exception as error:
            if produced:
                return
            last_error = error
            if "429" in str(error) or "RESOURCE_EXHAUSTED" in str(error):
                break

    print(f"[gemini error] {type(last_error).__name__}: {last_error}", flush=True)
    raise AnswerError(friendly_error(last_error))


def answer_stream(query, mode="professional", history=None, prepared=None):
    context, sources, small_talk, *rest = prepared or prepare(query)
    cite = bool(rest and rest[0])
    prompt = build_prompt(query, mode, history, context, cite)
    limit = 800 if small_talk else 3000
    pieces = raw_stream(prompt, limit)
    if cite:
        yield from split_header(pieces, sources)
    else:
        yield from pieces


def answer(query, mode="professional", history=None):
    try:
        return "".join(answer_stream(query, mode, history))
    except AnswerError as error:
        return str(error)
