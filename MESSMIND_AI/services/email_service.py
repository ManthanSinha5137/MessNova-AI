
import os
import smtplib
from email.message import EmailMessage

from dotenv import load_dotenv

load_dotenv()


class EmailService:

    def __init__(self):
        self.smtp_host = os.getenv("SMTP_HOST")
        self.smtp_port = int(os.getenv("SMTP_PORT", 587))
        self.smtp_email = os.getenv("SMTP_EMAIL")
        self.smtp_password = os.getenv("SMTP_PASSWORD")

    def send_otp(self, receiver_email, otp):

        if not all([
            self.smtp_host,
            self.smtp_email,
            self.smtp_password
        ]):
            return False, "Email configuration is incomplete."

        message = EmailMessage()

        message["Subject"] = "MessNova AI - Login Verification OTP"
        message["From"] = self.smtp_email
        message["To"] = receiver_email

        message.set_content(
            f"""
Hello,

Your MessNova AI login verification OTP is:

{otp}

This OTP is valid for 5 minutes.

Do not share this OTP with anyone.

If you did not request this OTP, please ignore this email.

Regards,
MessNova AI Team
"""
        )

        try:
            with smtplib.SMTP(
                self.smtp_host,
                self.smtp_port
            ) as server:

                server.starttls()

                server.login(
                    self.smtp_email,
                    self.smtp_password
                )

                server.send_message(message)

            return True, "OTP email sent successfully."

        except Exception as error:
            print("Email sending error:", error)
            return False, "Unable to send OTP email."


email_service = EmailService()
