from app.db.database import users_collection
from app.core.security import hash_password, verify_password, create_access_token

async def register_user(user):
    existing = await users_collection.find_one({"email": user.email})
    if existing:
        raise Exception("User already exists")

    hashed = hash_password(user.password)

    user_dict = {
        "name": user.name,
        "email": user.email,
        "password": hashed
    }

    await users_collection.insert_one(user_dict)

    return {"message": "User created successfully"}

async def login_user(user):
    db_user = await users_collection.find_one({"email": user.email})
    if not db_user:
        raise Exception("Invalid credentials")

    if not verify_password(user.password, db_user["password"]):
        raise Exception("Invalid credentials")

    token = token = create_access_token({"sub": str(db_user["_id"])}) # modified from email to _id for better security
    return {"access_token": token, "status": "success"}