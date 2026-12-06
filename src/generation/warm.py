import os
import time

os.environ["ANSWER_CACHE"] = "1"

from src.generation import cache
from src.generation.flow import run_flow
from src.generation.intel import COMMON_QUESTIONS


def main():
    added = 0
    missed = []
    streak = 0
    for index, question in enumerate(COMMON_QUESTIONS):
        if cache.get(question, "professional"):
            continue
        result = run_flow(question, "professional", f"warm-{index}")
        if "daily limit" in result["response"]:
            print("stopped, quota used up at:", question)
            break
        if cache.get(question, "professional"):
            added += 1
            streak = 0
            print("cached:", question)
        else:
            missed.append(question)
            streak += 1
            print("not cached:", question)
            if streak >= 3:
                print("Three failures in a row: check the connection, then run it again.")
                break
        time.sleep(4)
    print(added, "new answers cached,", len(missed), "not cached")


if __name__ == "__main__":
    main()
