import os
import time

os.environ["ANSWER_CACHE"] = "1"

from src.generation import cache
from src.generation.flow import run_flow
from src.generation.intel import COMMON_QUESTIONS


def main():
    added = 0
    missed = []
    for index, question in enumerate(COMMON_QUESTIONS):
        if cache.get(question, "professional"):
            continue
        result = run_flow(question, "professional", f"warm-{index}")
        if "daily limit" in result["response"]:
            print("stopped, quota used up at:", question)
            break
        if cache.get(question, "professional"):
            added += 1
            print("cached:", question)
        else:
            missed.append(question)
            print("not cached:", question)
        time.sleep(4)
    print(added, "new answers cached,", len(missed), "not cached")
    if missed:
        print("Run it again later to retry.")


if __name__ == "__main__":
    main()
