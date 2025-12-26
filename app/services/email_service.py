"""
Email service for sending notifications.
In production, integrate with SendGrid, AWS SES, or similar service.
"""
from app.core.config import settings
from typing import Optional

def send_email(to_email: str, subject: str, body: str, html_body: Optional[str] = None):
    """
    Send email using configured email service.
    For MVP, this is a placeholder. Integrate with actual email service.
    """
    # TODO: Integrate with SendGrid, AWS SES, or similar
    # For now, just log the email
    print(f"[EMAIL] To: {to_email}")
    print(f"[EMAIL] Subject: {subject}")
    print(f"[EMAIL] Body: {body}")
    if html_body:
        print(f"[EMAIL] HTML: {html_body}")
    return True

def send_activation_email(email: str, name: Optional[str] = None):
    subject = "Account Created - Awaiting Activation"
    body = f"""
Hello {name or 'User'},

Your account has been created successfully. 
An administrator will activate your account shortly.

Once activated, you can log in and start using the system.

Thank you!
"""
    send_email(email, subject, body)

def send_password_reset_email(email: str, name: Optional[str], reset_token: str):
    reset_link = f"{settings.FRONTEND_URL}/reset-password?token={reset_token}"
    subject = "Password Reset Request"
    body = f"""
Hello {name or 'User'},

You requested to reset your password. Click the link below to reset it:

{reset_link}

This link will expire in 24 hours.

If you didn't request this, please ignore this email.

Thank you!
"""
    send_email(email, subject, body)

def send_account_status_email(email: str, name: Optional[str], status: str):
    subject = f"Account {status.capitalize()}"
    body = f"""
Hello {name or 'User'},

Your account has been {status}.

{"You can now log in and use the system." if status == "activated" else "You will not be able to log in until your account is reactivated."}

Thank you!
"""
    send_email(email, subject, body)

def send_enrollment_confirmation_email(
    email: str,
    name: Optional[str],
    course_title: str,
    price: float,
    payment_model: str,
    due_date
):
    subject = f"Enrollment Confirmation - {course_title}"
    body = f"""
Hello {name or 'User'},

You have successfully enrolled in: {course_title}

Payment Details:
- Amount: ${price:.2f}
- Payment Model: {payment_model.replace('_', ' ').title()}
- Due Date: {due_date}

Please complete your payment to continue accessing the course.

Thank you!
"""
    send_email(email, subject, body)

def send_schedule_change_email(
    email: str,
    name: Optional[str],
    course_title: str,
    old_schedule: list,
    new_schedule: list
):
    subject = f"Schedule Change - {course_title}"
    body = f"""
Hello {name or 'User'},

The schedule for {course_title} has been updated.

Old Schedule:
{format_schedule(old_schedule)}

New Schedule:
{format_schedule(new_schedule)}

Please update your calendar accordingly.

Thank you!
"""
    send_email(email, subject, body)

def send_session_notification_email(
    email: str,
    name: Optional[str],
    course_title: str,
    session_title: str,
    scheduled_at,
    meet_link: Optional[str]
):
    subject = f"New Session Scheduled - {course_title}"
    body = f"""
Hello {name or 'User'},

A new session has been scheduled for {course_title}:

Session: {session_title}
Date & Time: {scheduled_at}
"""
    if meet_link:
        body += f"\nGoogle Meet Link: {meet_link}\n"
    
    body += "\nSee you there!\n"
    send_email(email, subject, body)

def send_attendance_update_email(
    email: str,
    name: Optional[str],
    session_title: str,
    status: str,
    reason: Optional[str]
):
    subject = f"Attendance Update - {session_title}"
    body = f"""
Hello {name or 'User'},

Your attendance for {session_title} has been updated.

Status: {status.title()}
"""
    if reason:
        body += f"Reason: {reason}\n"
    
    body += "\nThank you!\n"
    send_email(email, subject, body)

def format_schedule(schedule: list) -> str:
    if not schedule:
        return "Not set"
    
    formatted = []
    for item in schedule:
        if isinstance(item, dict):
            formatted.append(f"- {item.get('day', '')} at {item.get('time', '')} ({item.get('duration', 0)} minutes)")
        else:
            formatted.append(f"- {item}")
    
    return "\n".join(formatted)

