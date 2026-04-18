from fastapi_mail import FastMail, MessageSchema, ConnectionConfig, MessageType
from celery import shared_task
import asyncio

from app.core.config import settings
from app.core.redis_setup import redis_server
from app.core.security import create_verification_token
from app.utils.function_logging import log_function


conf = ConnectionConfig(
    MAIL_USERNAME=settings.MAIL_USERNAME,
    MAIL_PASSWORD=settings.MAIL_PASSWORD,
    MAIL_FROM=settings.MAIL_FROM,
    MAIL_PORT=settings.MAIL_PORT,
    MAIL_SERVER=settings.MAIL_SERVER,
    MAIL_STARTTLS=settings.MAIL_SSL,
    MAIL_SSL_TLS=settings.MAIL_TLS,
    USE_CREDENTIALS=settings.USE_CREDENTIALS
)


@shared_task(
    autoretry_for=(Exception,),
    retry_backoff=True,         
    retry_jitter=True,         
    max_retries=3              
)
def send_mail(email_to: str):
    asyncio.run(_send_email(email_to))


@shared_task(
    autoretry_for=(Exception,),
    retry_backoff=True,         
    retry_jitter=True,         
    max_retries=3              
)
def send_notification_mail(email_to: list, task_data):
    asyncio.run(_send_notification_email(email_to, task_data))

async def _send_email(email_to: str):

    token =  create_verification_token(email_to)

    base_url = "http://0.0.0.0:8000" 

    link = f"{base_url}/app/api/v1/auth/verify-email/{token}"

    print("Sending mail")

    message = MessageSchema(
        subject="Multi-Tenant Task Manager : Email verification",
        recipients=[email_to],
        body=f"Your email verification link is : <a href={link}> Click here </a>",
        subtype=MessageType.html
    )

    fm = FastMail(conf)
    await fm.send_message(message)

    redis_server.setex(token, 600, email_to)

    return {"message": "Email has been sent"}

@log_function
async def _send_notification_email(email_to: list, task_data : dict):

    print("Sending notification mail")

    for email in email_to : 
        message = MessageSchema(
            subject="New task is assigned to you",
            recipients=[email],
            body=f"<h4>Title : {task_data['title']}</h4>" \
            f"<h4>Description : {task_data['description']}</h4>" \
            f"<h4>Priority : {task_data['priority']}</h4>" \
            f"<h4>message: Confirmed</h4>",
            subtype=MessageType.html
        )

        fm = FastMail(conf)
        await fm.send_message(message)

    return {"message": "Email has been sent"} 