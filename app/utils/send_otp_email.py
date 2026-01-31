from fastapi_mail import MessageSchema,FastMail,ConnectionConfig
from decouple import config

conf = ConnectionConfig(
    MAIL_USERNAME = "harshsharmahs.798@gmail.com",
    MAIL_PASSWORD = config("MAIL_PASSWORD"),
    MAIL_FROM = "harshsharmahs.798@gmail.com",
    MAIL_PORT = 587,
    MAIL_SERVER = "smtp.gmail.com",
    MAIL_STARTTLS = True,
    MAIL_SSL_TLS = False,
)

async def send_otp_email(email: str, otp: str):
    message = MessageSchema(
        subject="Your Cognexia Verification Code",
        recipients=[email],
        body=f"Your OTP is {otp}. Valid for 5 minutes.",
        subtype="plain"
    )
    fm = FastMail(conf)
    await fm.send_message(message)