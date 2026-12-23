"""Run: python -m tests.evaluate path/to/Sound.pdf

The FastAPI app must be running at http://127.0.0.1:8000 and Ollama must be available.
This script reports measured answer-gating and image-selection accuracy; it does not
manufacture expected scores.
"""
import json
import sys
from pathlib import Path

import httpx

BASE_URL = "http://127.0.0.1:8000"
GOLDEN_PATH = Path(__file__).with_name("golden.json")
REFUSAL = "i couldn't find this information in your uploaded study material."


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python -m tests.evaluate path/to/Sound.pdf")

    pdf_path = Path(sys.argv[1])
    if not pdf_path.is_file():
        raise SystemExit(f"PDF not found: {pdf_path}")

    cases = json.loads(GOLDEN_PATH.read_text(encoding="utf-8"))
    answer_ok = 0
    image_ok = 0

    with httpx.Client(timeout=240) as client:
        with pdf_path.open("rb") as pdf:
            upload = client.post(
                f"{BASE_URL}/upload",
                files={"file": (pdf_path.name, pdf, "application/pdf")},
            )
        upload.raise_for_status()
        topic_id = upload.json()["topic_id"]
        print(f"Uploaded {pdf_path.name}: {upload.json()['chunks']} chunks")
        print(f"{'QUESTION':58} {'ANSWER':8} {'IMAGE':8}")

        for case in cases:
            response = client.post(
                f"{BASE_URL}/chat",
                data={"topic_id": topic_id, "question": case["q"]},
            )
            response.raise_for_status()
            result = response.json()
            answer = result.get("answer", "").lower()
            images = result.get("images") or []
            image_name = images[0]["filename"] if images else None

            if case.get("expect_refusal"):
                answer_pass = (
                    REFUSAL in answer
                    or not result.get("grounded", True)
                )
            else:
                expected = case.get("expect_words", [])
                answer_pass = bool(expected) and any(word.lower() in answer for word in expected)

            image_pass = image_name == case.get("expect_image")
            answer_ok += int(answer_pass)
            image_ok += int(image_pass)
            print(
                f"{case['q'][:57]:58} "
                f"{'PASS' if answer_pass else 'FAIL':8} "
                f"{'PASS' if image_pass else 'FAIL':8}"
            )

    total = len(cases)
    print(f"Answer checks: {answer_ok}/{total} ({answer_ok / total:.1%})")
    print(f"Image checks:  {image_ok}/{total} ({image_ok / total:.1%})")
    print("Review every FAIL against the source PDF; lexical checks are a screening metric, not proof of factual correctness.")


if __name__ == "__main__":
    main()
