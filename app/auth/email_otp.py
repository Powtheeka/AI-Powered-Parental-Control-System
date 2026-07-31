import random
import smtplib
from email.mime.text import MIMEText


def send_email_otp(email: str):
    otp = str(random.randint(100000, 999999))

    msg = MIMEText(f"Your verification code is {otp}")
    msg["Subject"] = "Email OTP Verification"
    msg["From"] = "shadow.text123@gmail.com"  
    msg["To"] = email

    with smtplib.SMTP("smtp.gmail.com", 587) as server:
        server.starttls()
        server.login("shadow.text123@gmail.com", "xljq mlpo ttor qxhx")  
        server.send_message(msg)

    return otp
