
import os
from dotenv import load_dotenv
from groq import Groq

# Load API key from .env
load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    print("API key not found. Check your .env file.")
else:
    client = Groq(api_key=api_key)

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {"role": "user", "content": "Say Hello in one sentence."}
            ]
        )

        print("Groq API connected successfully!")
        print(response.choices[0].message.content)

    except Exception as e:
        print("Groq API connection failed:")
        print(e)
