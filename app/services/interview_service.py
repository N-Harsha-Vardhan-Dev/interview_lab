from datetime import datetime, timedelta
from fastapi import HTTPException
from app.db.database import interviews_collection
from datetime import datetime
from bson import ObjectId
from app.ai.question_generator import generate_question
from app.ai.answer_evaluator import evaluate_answer
from app.ai.report_generator import generate_report
from app.ai.pdf_generator import generate_pdf
import uuid


def is_duplicate(new_q, old_questions):
    new_q = new_q.lower()
    for q in old_questions:
        if new_q in q.lower() or q.lower() in new_q:
            return True
    return False


async def create_session(user_id, data):
    interview = {
        "user_id": user_id,
        "role": data.role,
        "experience": data.experience,
        "difficulty": data.difficulty,
        "duration": data.duration,
        "status": "created",
        "questions": [],
        "answers": [],
        "created_at": datetime.utcnow(),
        "started_at": None,
        "ended_at": None
    }

    result = await interviews_collection.insert_one(interview)
    return {"session_id": str(result.inserted_id)}


# async def start_session(session_id):
#     await interviews_collection.update_one(
#         {"_id": ObjectId(session_id)},
#         {"$set": {
#             "status": "active",
#             "started_at": datetime.utcnow()
#         }}
#     )
#     return {"message": "Interview started"}


async def end_session(session_id):
    await interviews_collection.update_one(
        {"_id": ObjectId(session_id)},
        {"$set": {
            "status": "completed",
            "ended_at": datetime.utcnow()
        }}
    )
    return {"message": "Interview ended"}

# interview
async def start_interview_service(session_id):

    session = await interviews_collection.find_one(
        {"_id": ObjectId(session_id)}
    )
    if session["status"] == "completed":
        raise HTTPException(status_code=400, detail="Interview already completed")  
    

    previous_questions = [q["question"] for q in session.get("questions", [])]
    previous_topics = [q.get("topic", "") for q in session.get("questions", [])]
    
    MAX_RETRIES = 3
    question = None
    for _ in range(MAX_RETRIES):

        candidate  = await generate_question(
            session["role"],
            session["experience"],
            session["difficulty"],
            previous_questions,
            previous_topics
        )
        print(_, candidate["question"], candidate.get("topic", ""))
        if not is_duplicate(candidate["question"], previous_questions) and candidate.get("topic") not in previous_topics:
            
            question = candidate
            break

    # ⚠️ fallback if still duplicate
    if question is None:
        question = candidate
        question["question"] += " (slightly different)"
    
    question["question_id"] = str(uuid.uuid4())  # Unique ID for the question

    update_query = {
        "$push": {
            "questions": question
        }
    }

    # only set start once
    if session["status"] == "created":
        update_query["$set"] = {
            "status": "active",
            "started_at": datetime.utcnow()
        }

    await interviews_collection.update_one(
        {"_id": ObjectId(session_id)},
        update_query
    )

    return question

async def submit_answer(session_id, data):


    evaluation = await evaluate_answer(
        data.question,
        data.expected_answer,
        data.user_answer
    )

    answer_doc = {
        "question_id": data.question_id,
        "question": data.question,
        "expected_answer": data.expected_answer,
        "user_answer": data.user_answer,
        "score": int(evaluation["score"]),
        "feedback": evaluation["feedback"],
        "timestamp": datetime.utcnow()  
    }

    await interviews_collection.update_one(
        {"_id": ObjectId(session_id)},
        {
            "$push": {
                "answers": answer_doc
            }
        }
    )

    return evaluation


async def submit_answer_loop(session_id, data):
    # condition checks 
    session = await interviews_collection.find_one(
        {"_id": ObjectId(session_id)}
    )

    #  prevent reuse
    if session["status"] == "completed":
        raise HTTPException(
            status_code=409,
            detail="Interview already completed"
        )

    # enforce timer
    started_at = session.get("started_at")
    duration = session.get("duration")

    is_last = False
    if started_at and duration:
        if datetime.utcnow() > started_at + timedelta(minutes=duration):
            is_last = True
            await interviews_collection.update_one(
                {"_id": ObjectId(session_id)},
                {"$set": {"status": "completed"}}
            )

            # raise HTTPException(
            #     status_code=403,
            #     detail="Interview time completed"
            # )
        
    # 1. evaluate + store (existing function)
    evaluation = await submit_answer(session_id, data)

    # 2. generate next question (reuse existing logic)
    next_question = None if is_last else await start_interview_service(session_id) 

    # 3. return combined response
    return {
        "score": evaluation["score"],
        "feedback": evaluation["feedback"],
        "next_question": next_question
    }



async def generate_interview_report(session_id):

    session = await interviews_collection.find_one(
        {"_id": ObjectId(session_id)}
    )

    answers = session.get("answers", [])

    report = await generate_report(answers)

    await interviews_collection.update_one(
        {"_id": ObjectId(session_id)},
        {
            "$set": {
                "report": report
            }
        }
    )

    return report

# async def generate_interview_report(session_id):

    session = await interviews_collection.find_one(
        {"_id": ObjectId(session_id)}
    )

    answers = session.get("answers", [])

    report = await generate_report(answers)

    # generate PDF
    filename = f"report_{session_id}.pdf"
    generate_pdf(report, filename)

    await interviews_collection.update_one(
        {"_id": ObjectId(session_id)},
        {
            "$set": {
                "report": report,
                "pdf_path": filename
            }
        }
    )

    return {
        "report": report,
        "pdf": filename
    }

