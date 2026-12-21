import csv
import json
import os
import sys
import time
from typing import Literal

from dotenv import load_dotenv
from openai import OpenAI, InternalServerError, RateLimitError, APIConnectionError
from pydantic import BaseModel, Field, ValidationError

load_dotenv()
client = OpenAI(
    base_url="https://generativelanguage.googleapis.com/v1beta/openai",
    api_key=os.environ["GEMINI_API_KEY"],
)
MODEL = os.environ["GEMINI_MODEL"]


class Customer(BaseModel):
    name: str = Field(min_length=2, max_length=60)
    age: int = Field(ge=18, le=90)
    phone: str = Field(pattern=r"^[6-9]\d{9}$")
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[a-z]{2,}$")
    city: str = Field(min_length=2)
    status: Literal["Pending", "In Progress", "Ready"]


SYSTEM = """You are a test data generator.
Return ONLY a JSON array of objects. No explanation, no code fences.
Each object has: name, age (integer 18-90), phone (10-digit Indian mobile
starting with 6-9), email, city (an Indian city),
status (one of: Pending, In Progress, Ready)."""


def clean(text):
    return text.replace("```json", "").replace("```", "").strip()


def call_llm(messages, retries=4):
    for attempt in range(retries):
        try:
            reply = client.chat.completions.create(
                model=MODEL, temperature=0.7, messages=messages
            )
            return reply.choices[0].message.content or ""
        except (InternalServerError, RateLimitError, APIConnectionError) as e:
            wait = 2 ** (attempt + 1)
            print(f"  API error ({type(e).__name__}), retrying in {wait}s...")
            time.sleep(wait)
    raise RuntimeError("The API kept failing. Try again in a minute.")


def check(text):
    """Return (valid_records, error_messages)."""
    try:
        rows = json.loads(clean(text))
        if not isinstance(rows, list):
            return [], ["Output must be a JSON array"]
    except json.JSONDecodeError as e:
        return [], [f"Invalid JSON: {e}"]
    valid, errors = [], []
    for i, row in enumerate(rows):
        try:
            valid.append(Customer.model_validate(row).model_dump())
        except ValidationError as e:
            err = e.errors()[0]
            errors.append(f"Record {i}: {err['loc']} {err['msg']}")
    return valid, errors


def generate(n, max_tries=3):
    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": f"Generate {n} customer records."},
    ]
    valid = []
    for attempt in range(1, max_tries + 1):
        text = call_llm(messages)
        valid, errors = check(text)
        print(f"Attempt {attempt}: {len(valid)} valid, {len(errors)} problems")
        if not errors and len(valid) == n:
            return valid
        problems = errors or [f"Expected {n} records, got {len(valid)}"]
        messages.append({"role": "assistant", "content": text})
        messages.append({
            "role": "user",
            "content": "Fix these problems and return the full corrected JSON array:\n"
            + "\n".join(problems),
        })
    return valid


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    data = generate(n)
    with open("customers.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(Customer.model_fields.keys()))
        writer.writeheader()
        writer.writerows(data)
    print(f"Saved {len(data)} records to customers.csv")
