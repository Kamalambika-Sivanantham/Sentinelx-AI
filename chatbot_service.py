from openai import OpenAI

# Replace with your OpenAI API key
client = OpenAI(
    api_key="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"
)

def ask_ai(question: str):

    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {
                "role": "system",
                "content": """
You are SentinelX AI.

You are an expert cybercrime investigation assistant helping police officers.

Answer professionally.

Give concise investigation advice.

If you don't know something, clearly say so.
"""
            },
            {
                "role": "user",
                "content": question
            }
        ]
    )

    return response.choices[0].message.content