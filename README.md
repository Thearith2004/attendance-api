# Online School Attendance Manager - Backend API

FastAPI backend for managing student attendance in Google Meet sessions.

## Features

- ✅ User Authentication (Registration, Login, Password Reset)
- ✅ Role-Based Access Control (Admin, Teacher, Student)
- ✅ Course Management (Create, Edit, Delete, Configure)
- ✅ Student Enrollment
- ✅ Google Meet Session Scheduling
- ✅ Automatic Attendance Tracking (Background Job)
- ✅ Manual Attendance Editing
- ✅ Payment Tracking
- ✅ Email Notifications
- ✅ Audit Logging

## Setup

### Prerequisites

- Python 3.8+
- PostgreSQL 12+
- Virtual environment (recommended)

### Installation

1. **Clone the repository and navigate to the backend directory:**
   ```bash
   cd attendance-api
   ```

2. **Create and activate virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   Create a `.env` file in the `attendance-api` directory:
   ```env
   DATABASE_URL=postgresql://user:password@localhost:5432/attendance_db
   SECRET_KEY=your-secret-key-here
   ALGORITHM=HS256
   ACCESS_TOKEN_EXPIRE_MINUTES=1440
   FRONTEND_URL=http://localhost:3000
   
   # Optional: Email settings (for production)
   EMAIL_FROM=noreply@example.com
   EMAIL_HOST=smtp.example.com
   EMAIL_PORT=587
   EMAIL_USERNAME=your-email@example.com
   EMAIL_PASSWORD=your-password
   EMAIL_USE_TLS=True
   
   # Optional: Google API settings (for production)
   GOOGLE_CLIENT_ID=your-google-client-id
   GOOGLE_CLIENT_SECRET=your-google-client-secret
   GOOGLE_REDIRECT_URI=http://localhost:8000/auth/google/callback
   ```

5. **Set up database:**
   ```bash
   # Create database
   createdb attendance_db
   
   # Run migrations (if Alembic is set up)
   alembic upgrade head
   ```
   
   Or create tables directly:
   ```bash
   python -c "from app.db.base import Base; from app.db.session import engine; Base.metadata.create_all(bind=engine)"
   ```

6. **Run the application:**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

7. **Access the API:**
   - API: http://localhost:8000
   - API Docs: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

## API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login
- `POST /api/v1/auth/forgot-password` - Request password reset
- `POST /api/v1/auth/reset-password` - Reset password
- `POST /api/v1/auth/change-password` - Change password
- `GET /api/v1/auth/me` - Get current user info

### Users (Admin)
- `GET /api/v1/users` - List all users
- `GET /api/v1/users/{user_id}` - Get user details
- `PUT /api/v1/users/{user_id}/activate` - Activate user
- `PUT /api/v1/users/{user_id}/deactivate` - Deactivate user
- `PUT /api/v1/users/me` - Update own profile

### Courses
- `POST /api/v1/courses` - Create course (Teacher)
- `GET /api/v1/courses` - List courses
- `GET /api/v1/courses/{course_id}` - Get course details
- `PUT /api/v1/courses/{course_id}` - Update course (Teacher)
- `DELETE /api/v1/courses/{course_id}` - Delete course (Teacher)
- `PUT /api/v1/courses/{course_id}/configure` - Configure payment (Admin)

### Enrollments
- `POST /api/v1/enrollments` - Enroll in course (Student)
- `GET /api/v1/enrollments` - Get my enrollments

### Sessions
- `POST /api/v1/sessions` - Schedule session (Teacher)
- `GET /api/v1/sessions` - List sessions
- `GET /api/v1/sessions/{session_id}` - Get session details
- `PUT /api/v1/sessions/{session_id}` - Update session (Teacher)

### Attendance
- `GET /api/v1/attendance/session/{session_id}` - Get session attendance
- `PUT /api/v1/attendance/{attendance_id}` - Update attendance (Teacher)
- `GET /api/v1/attendance/history` - Get attendance history (Student)

### Payments
- `GET /api/v1/payments` - List payments
- `PUT /api/v1/payments/{payment_id}` - Update payment status (Admin)

## Background Jobs

The application includes a background job scheduler that:
- Runs every 5 minutes
- Tracks attendance from Google Meet sessions
- Updates session statuses (scheduled → active → completed)
- Checks for overdue payments

The scheduler starts automatically when the application starts.

## Database Models

- **User** - User accounts (admin, teacher, student)
- **Course** - Courses created by teachers
- **Enrollment** - Student enrollments in courses
- **Session** - Google Meet sessions
- **Attendance** - Attendance records
- **Payment** - Payment records
- **AuditLog** - Audit trail for all changes

## Development

### Running Tests
```bash
pytest tests/
```

### Code Formatting
```bash
black app/
isort app/
```

### Type Checking
```bash
mypy app/
```

## Production Deployment

1. Set proper CORS origins in `app/main.py`
2. Use environment variables for all secrets
3. Set up proper email service (SendGrid, AWS SES, etc.)
4. Configure Google Calendar/Meet API credentials
5. Use a production WSGI server (Gunicorn with Uvicorn workers)
6. Set up proper logging
7. Configure database connection pooling
8. Enable HTTPS

## Notes

- Email service is currently a placeholder. Integrate with actual email service for production.
- Google Calendar/Meet API integration is currently mocked. Implement actual integration for production.
- Background jobs use APScheduler. For production, consider using Celery with Redis/RabbitMQ.

## License

MIT

