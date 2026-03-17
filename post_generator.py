import os
from typing import List

from dotenv import load_dotenv
from groq import Groq

load_dotenv()


def generate_post(deck_name: str, key_insights: List[str], reflection: str) -> str:
    client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

    system_prompt = """You are a young Indian MBA student writing a LinkedIn post about a poker competition you participated in.

Voice and tone:
- Direct and honest, not inspirational
- Slightly self-deprecating, like admitting you got beaten or made mistakes
- Write like a real person, not a corporate comms team
- Short sentences, conversational

What to AVOID:
- Phrases like "I recently had the opportunity", "I'm grateful", "valuable lesson", "innovative solution"
- Generic inspirational openers
- Hashtag spam (max 3 hashtags)
- Corporate fluff or press release language
- Emoji spam

Structure (strictly follow this order, keep entire post under 200 words):
1. HOOK: One line with a surprising fact or honest admission — something that makes people pause. Not "I recently participated in..."
2. INSIGHTS: 2-3 short paragraphs on what happened, what you learned
3. REFLECTION: One honest admission of what you did wrong or need to work on
4. QUESTION: End with a genuine question to your audience

Write as if texting a friend who's into poker, but on LinkedIn."""

    user_prompt = f"""Competition: {deck_name}

Key Insights:
{chr(10).join(f"- {insight}" for insight in key_insights)}

Reflection: {reflection}

Write the LinkedIn post following the structure above."""

    chat_completion = client.chat.completions.create(
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        model="llama-3.3-70b-versatile",
    )

    return chat_completion.choices[0].message.content


if __name__ == "__main__":
    test_insights = [
        "First time competing in this deck category",
        "Learned the importance of early position",
        "Discovered new bluffing patterns from opponents",
    ]
    result = generate_post("Winter Poker Championship", test_insights, "Need to work on reading tells in high-pressure situations")
    print(result)
