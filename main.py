from fastapi import FastAPI
from app.api.routes import auth
from app.api.routes import interview

app = FastAPI()

app.router.redirect_slashes = False  # 🔥 IMPORTANT FIX
app.include_router(interview.router, prefix="/interviews", tags=["Interviews"])
app.include_router(auth.router, prefix="/auth", tags=["Auth"])

@app.get("/")
def root():
    return {"message": "Interview Lab Backend Running"}