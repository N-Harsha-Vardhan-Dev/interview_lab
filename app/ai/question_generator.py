# import google.generativeai as genai
import os, json, re
from dotenv import load_dotenv
from groq import Groq
load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))




# genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# model = genai.GenerativeModel("gemini-2.5-flash")

async def generate_question(role, experience, difficulty, previous_questions, previous_topics):
    # print("hurray we are using groq now")
    model_name = "llama-3.1-8b-instant"
    prompt = f"""
    Generate 1 interview question.

    Role: {role}
    Experience: {experience} years
    Difficulty: {difficulty}

    Avoid repeating these questions:
    {previous_questions}

    Avoid these topics:
    {previous_topics}
    
    Rules:
    - Ask a NEW question
    - Do NOT repeat or rephrase existing ones
    - Keep it concise (2-3 lines)
    - Expected answer should be short but sematicatlly strong    (in a single string, no lists or paragraphs)
    - Also return a topic (1-2 words)
    - Do NOT generate long paragraphs

    Return ONLY JSON:
    {{
    "question": "...",
    "type": "theory or coding",
    "topic": "...",
    "expected_answer": "..."
    }}
    """

    response = client.chat.completions.create(
        model = model_name,
        messages=[
            {"role": "system", "content": "You are an expert interviewer."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.7,
        response_format={"type": "json_object"} 
    )

    json_match = re.search(r"\{.*\}", response.choices[0].message.content, re.DOTALL)
    return json.loads(json_match.group())