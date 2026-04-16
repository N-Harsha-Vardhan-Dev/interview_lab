from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt
from app.db.database import users_collection
from bson import ObjectId

SECRET_KEY = "supersecret"
ALGORITHM = "HS256"

security = HTTPBearer()

def get_user_id(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        return ObjectId(user_id)
    except:
        raise HTTPException(status_code=401, detail="Invalid token")