import os
import re
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"), http_options=types.HttpOptions(timeout=30000))
CANDIDATES = [
    "gemini-3.8-flash",
    "gemini-3.7-flash",
    "gemini-3.6-flash",
    "gemini-3.5-flash",
    "gemini-3.1-flash-lite",
    "gemini-3.5-flash-lite",
]

for name in CANDIDATES:
    started = time.time()
    try:
        response = client.models.generate_content(
            model=name,
            contents="Reply with the single word ok",
            config=types.GenerateContentConfig(max_output_tokens=50, thinking_config=types.ThinkingConfig(thinking_level="MINIMAL")),
        )
        print(f"OK       {name:24} {round(time.time() - started, 1)}s")
    except Exception as error:
        text = str(error)
        quota_id = re.search(r"'quotaId': '([^']+)'", text)
        limit = re.search(r"'quotaValue': '(\d+)'", text)
        if "429" in text:
            kind = "QUOTA"
        elif "404" in text:
            kind = "MISSING"
        elif "503" in text:
            kind = "BUSY"
        else:
            kind = "ERROR"
        extra = f" {quota_id.group(1)} limit {limit.group(1)}" if quota_id and limit else ""
        detail = text[:100] if kind == "ERROR" else ""
        print(f"{kind:8} {name:24}{extra} {detail}")
    time.sleep(1.5)
