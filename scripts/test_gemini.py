
import os
from dotenv import load_dotenv
from google import genai

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

api_key = os.getenv("GEMINI_API_KEY")
model = os.getenv("GEMINI_MODEL")

if not api_key:
    raise ValueError("GEMINI_API_KEY is missing from .env")

if not model:
    raise ValueError("GEMINI_MODEL is missing from .env")

print("Testing Gemini API connection...")
print(f"Selected model: {model}")

try:
    client = genai.Client(api_key=api_key)

    response = client.models.generate_content(
        model=model,
        contents="Reply with exactly: Gemini connection successful."
    )

    print("\nGemini response:")
    print(response.text)
    print("\nGemini API connection successful!")

except Exception as error:
    print("\nGemini API connection failed.")
    print(f"Error type: {type(error).__name__}")
    print(f"Error details: {error}")
