from fastapi import APIRouter
from app.api.v1 import auth, users, courses, enrollments, sessions, attendance, payments

api_router = APIRouter()

api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(courses.router)
api_router.include_router(enrollments.router)
api_router.include_router(sessions.router)
api_router.include_router(attendance.router)
api_router.include_router(payments.router)

