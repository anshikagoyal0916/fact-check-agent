import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("OPENROUTER_API_KEY")
MODEL_NAME = "mistralai/mistral-7b-instruct-v0.1"


def verify_claim(claim, web_results):
    if not API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY is not set. Please add it to your .env file.")

    evidence = ""

    for result in web_results:
        evidence += f"""
        Title: {result['title']}
        Content: {result['body']}
        URL: {result['href']}
        """

    prompt = f"""
    You are a professional fact-checking AI.

    Verify this claim using the evidence.
    If evidence is missing or insufficient, use reliable, commonly accepted public knowledge to classify the claim.

    CLAIM:
    {claim}

    EVIDENCE:
    {evidence}

    Classification Rules:
    VERIFIED = matches reliable evidence
    INACCURATE = outdated or partially wrong
    FALSE = fake or unsupported

    Return ONLY in this format:

    STATUS: VERIFIED/INACCURATE/FALSE
    EXPLANATION: short explanation
    CORRECT_FACT: corrected fact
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
            "max_tokens": 300
        }
    )

    if not response.ok:
        print("Verification API error:", response.status_code, response.text)
        return {
            "status": "ERROR",
            "explanation": "Could not verify claim",
            "correct_fact": ""
        }

    result = response.json()

    try:

        output = result["choices"][0]["message"]["content"]

        status = "UNKNOWN"
        explanation = ""
        correct_fact = ""

        lines = output.split("\n")

        for line in lines:
            line = line.strip()

            if line.startswith("STATUS:"):
                status = line.replace("STATUS:", "").strip()

            elif line.startswith("EXPLANATION:"):
                explanation = line.replace("EXPLANATION:", "").strip()

            elif line.startswith("CORRECT_FACT:"):
                correct_fact = line.replace("CORRECT_FACT:", "").strip()

        return {
            "status": status,
            "explanation": explanation,
            "correct_fact": correct_fact
        }

    except Exception as e:

        print("Verification Error:", e)
        print(result)

        return {
            "status": "ERROR",
            "explanation": "Could not verify claim",
            "correct_fact": ""
        }