from pydantic import BaseModel

class AnswerRequest(BaseModel):
    question_id: str
    question: str
    expected_answer: str
    user_answer: str