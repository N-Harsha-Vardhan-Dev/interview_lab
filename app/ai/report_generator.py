import re
import json
import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

async def generate_report(answers):

    prompt = f"""
    Analyze the interview performance.

    Answers Data:
    {answers}

    Generate a professional report.

    Rules:
    - Give overall score (0-10)
    - Identify strengths (3 points)
    - Identify weaknesses (3 points)
    - Give improvement suggestions (3 points)
    - Keep it concise
    - Also include a brief summary of the candidate's performance (2-3 lines)
    Return ONLY JSON:

    {{
      "overall_score": 0-10 (in float),
      "strengths": [],
      "weaknesses": [],
      "suggestions": [],
      "summary": "..."
    }}
    """

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": "You are an expert technical interviewer."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.3
    )

    text = response.choices[0].message.content.strip()

    json_match = re.search(r"\{.*\}", text, re.DOTALL)

    return json.loads(json_match.group())