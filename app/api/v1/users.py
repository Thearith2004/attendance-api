from fastapi import APIRouter

router = APIRouter()

@router.get("/")
def list_users():
    return {"message": "Admin list users (to be implemented)"}
