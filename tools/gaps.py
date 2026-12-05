import os
import re
import sys
import time

os.environ["ANSWER_CACHE"] = "0"

from pathlib import Path

from src.generation.flow import run_flow

QUESTIONS = [
    "Is Fenet available for a full-time job or an internship, and from when?",
    "Does she work remotely, and what time zone is she in?",
    "What languages does she speak?",
    "What certifications does she hold?",
    "How does she test her code?",
    "Does she use Docker or CI/CD?",
    "Which cloud platforms has she deployed to?",
    "Which databases has she worked with?",
    "Has she contributed to open source?",
    "Has she led a team or a project?",
    "How does she work in a team?",
    "What was her biggest technical failure and what did she learn?",
    "What accuracy or results did her AI projects reach?",
    "Which datasets did she use in her machine learning projects?",
    "Why did she choose AI engineering?",
    "What are her career goals for the next five years?",
    "Why should we hire her?",
    "What are her weaknesses?",
    "What was her role in the hackathons?",
    "What did she build at the Ethiopian AI Institute?",
    "What are her strongest programming languages?",
    "Has she published any research or papers?",
    "When does she graduate?",
    "How can I contact her?",
    "What freelance services does she offer on Upwork?",
    "What is her final year project?",
    "How does she keep learning new technologies?",
    "What is her experience with REST APIs and authentication?",
    "What mobile or desktop apps has she built?",
    "How does she handle deadlines and pressure?",
    "Which tools does she use every day?",
    "Has she worked with real clients?",
    "What is she learning right now?",
    "What kind of role is she looking for?",
]

UNSURE = re.compile(
    r"(?:don't|do not|doesn't|does not|didn't) (?:have|see|mention|include|contain|cover|list|know)"
    r"|not (?:documented|mentioned|in her notes|specified|listed|available)"
    r"|no (?:information|details|record|data)|unable to find|can't find|cannot find"
    r"|isn't (?:documented|mentioned|specified)",
    re.I,
)


FAILED = ("something went wrong", "responding slowly", "daily limit", "couldn't put an answer", "can't reach")


def check(question, key):
    for attempt in range(3):
        text = run_flow(question, "professional", f"gap-{key}-{attempt}")["response"]
        if not any(mark in text.lower() for mark in FAILED):
            return text
        time.sleep(8 * (attempt + 1))
    return None


def main():
    missing = []
    answered = []
    unchecked = []
    streak = 0
    questions = [q for q in QUESTIONS if not sys.argv[1:] or any(word.lower() in q.lower() for word in sys.argv[1:])]
    for index, question in enumerate(questions):
        text = check(question, index)
        if text is None:
            unchecked.append(question)
            streak += 1
            print("FAILED    " + question)
            if streak >= 3:
                unchecked.extend(questions[index + 1:])
                print("\nThree failures in a row: the connection or the quota is the problem. Fix that and run again.")
                break
            continue
        streak = 0
        gap = UNSURE.search(text) is not None
        if gap:
            again = check(question, f"{index}-confirm")
            if again is not None:
                text = again
                gap = UNSURE.search(again) is not None
        (missing if gap else answered).append((question, text))
        print(("MISSING   " if gap else "answered  ") + question)
        time.sleep(3)

    lines = ["# Knowledge gaps", "", f"## Missing ({len(missing)})", ""]
    for question, text in missing:
        lines.append(f"- **{question}**  \n  {' '.join(text.split())[:240]}")
    lines += ["", f"## Answered ({len(answered)})", ""]
    lines += [f"- {question}" for question, _ in answered]
    lines += ["", f"## Not checked because of errors ({len(unchecked)})", ""]
    lines += [f"- {question}" for question in unchecked]
    Path("data/knowledge_gaps.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"\n{len(missing)} missing, {len(answered)} answered, {len(unchecked)} not checked -> data/knowledge_gaps.md")


if __name__ == "__main__":
    main()
