import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(
    base_url="https://generativelanguage.googleapis.com/v1beta/openai",
    api_key=os.environ["GEMINI_API_KEY"],
)

reply = client.chat.completions.create(
    model=os.environ["GEMINI_MODEL"],
    temperature=0.2,
    messages=[
        {"role": "system", "content": "You are a helpful assistant for an Epson printer service centre."},
        {"role": "user", "content": "A customer asks if their printer repair is done. Draft a polite reply."},
    ],
)

print(reply.choices[0].message.content)
print(reply.usage)
