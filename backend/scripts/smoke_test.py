import json
import time

import httpx

BASE = "http://127.0.0.1:8000"


def main() -> None:
    with httpx.Client(timeout=120.0) as client:
        health = client.get(f"{BASE}/health").json()
        print("health:", json.dumps(health, ensure_ascii=False))

        ingest = client.post(
            f"{BASE}/ingest/url",
            json={"url": "https://pt.wikipedia.org/wiki/Retrieval-augmented_generation"},
        ).json()
        print("ingest:", json.dumps(ingest, ensure_ascii=False))

        time.sleep(1)

        chat = client.post(
            f"{BASE}/chat",
            json={
                "message": "O que e retrieval-augmented generation?",
                "history": [],
                "stream": False,
            },
        ).json()
        print("chat:", json.dumps(chat, ensure_ascii=False)[:800])


if __name__ == "__main__":
    main()
