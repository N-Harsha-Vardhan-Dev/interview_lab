import os, json
from pyexpat import model
from dotenv import load_dotenv
from groq import Groq
load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# model = genai.GenerativeModel("gemini-2.5-flash")

async def evaluate_answer(question, expected_answer, user_answer):
  model_name = "llama-3.3-70b-versatile"
  prompt = f"""
  Evaluate the user's answer.

  Question: {question}
  Expected Answer: {expected_answer}
  User Answer: {user_answer}

  Rules:
  - Give score from 0 to 10
  - Be strict but fair
  - Feedback should be short (2-3 lines)

  Return ONLY JSON:
  {{
    "score": 0-10,
    "feedback": "..."
  }}
  """

  response = client.chat.completions.create(
      model=model_name,  # 🧠 STRONG MODEL
      messages=[
          {"role": "system", "content": "You are a strict technical interviewer."},
          {"role": "user", "content": prompt}
      ],
      temperature=0.3
  )

  text = response.choices[0].message.content.strip()

  start = text.find("{")
  end = text.rfind("}") + 1
  return json.loads(text[start:end])