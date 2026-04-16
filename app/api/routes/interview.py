from fastapi import APIRouter, Depends
from app.core.deps import get_user_id
from app.schemas.interview import CreateInterview
from fastapi.responses import FileResponse
from app.services.interview_service import create_session, start_session, end_session
from app.services.interview_service import start_interview_service
from app.services.interview_service import submit_answer
from app.services.interview_service import generate_interview_report
from app.services.interview_service import submit_answer_loop
from app.schemas.answer import AnswerRequest
router = APIRouter()

# TEMP: hardcoded user_id (we’ll fix JWT later)
FAKE_USER_ID = "user123"

# @router.post("/create")
# async def create_interview(data: CreateInterview):
#     return await create_session(FAKE_USER_ID, data)

@router.post("/create")
async def create_interview(
    data: CreateInterview,
    user_id=Depends(get_user_id)
):
    return await create_session(user_id, data)

@router.post("/end/{session_id}")
async def end_interview(session_id: str):
    return await end_session(session_id)


@router.post("/start/{session_id}")
async def start_interview(session_id: str):
    return await start_interview_service(session_id)


@router.post("/answer/{session_id}")
async def answer(session_id: str, data: AnswerRequest):
    return await submit_answer(session_id, data)


@router.get("/report/{session_id}")
async def get_report(session_id: str):
    return await generate_interview_report(session_id)



# @router.get("/download/{session_id}")
# async def download_report(session_id: str):

    session = await interviews_collection.find_one(
        {"_id": ObjectId(session_id)}
    )

    file_path = session.get("pdf_path")

    return FileResponse(path=file_path, filename="Interview_Report.pdf")

@router.post("/full_start_interview_loop/{session_id}")
async def start_interview_loop(session_id: str, data: AnswerRequest):
    return await submit_answer_loop(session_id, data)