from fastapi import APIRouter

router = APIRouter()

@router.post("/")
def create_course():
    return {"message": "Create course (to be implemented)"}
