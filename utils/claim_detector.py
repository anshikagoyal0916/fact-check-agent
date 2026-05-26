import os
import re
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("OPENROUTER_API_KEY")
MODEL_NAME = "mistralai/mistral-7b-instruct-v0.1"


def extract_claims(text):
    if not API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY is not set. Please add it to your .env file.")

    prompt = f"""
    Extract all factual claims from the document.

    Focus on:
    - statistics
    - percentages
    - dates
    - financial claims
    - technical claims
    - market figures

    Preserve the claim text as written in the document. Do not rewrite or paraphrase claims.

    Return ONLY claims.
    One claim per line.
    No numbering.
    No explanation.

    DOCUMENT:
    {text[:8000]}
    """

    response = requests.post(
        url="https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": MODEL_NAME,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.2,
            "max_tokens": 400
        }
    )

    if not response.ok:
        print("Claim Extraction API error:", response.status_code, response.text)
        return []

    result = response.json()

    try:

        output = result["choices"][0]["message"]["content"]

        print("RAW CLAIM OUTPUT:")
        print(output)

        lines = output.split("\n")

        claims = []

        for line in lines:

            line = line.strip()

            # Remove numbering
            line = re.sub(r"^\d+\.\s*", "", line).strip()

            if len(line) > 15:
                claims.append(line)

        return claims

    except Exception as e:

        print("Claim Extraction Error:", e)
        print(result)

        return []