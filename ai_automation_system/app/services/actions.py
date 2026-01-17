import smtplib
from email.mime.text import MIMEText
from app.core.config import settings
import logging

class ActionDispatcher:
    def __init__(self):
        self.email_user = settings.EMAIL_USER
        self.email_password = settings.EMAIL_PASSWORD
        self.smtp_server = "smtp.gmail.com"
        self.smtp_port = 587

    def send_email(self, to_email: str, subject: str, body: str):
        """
        Sends an email using SMTP.
        """
        try:
            msg = MIMEText(body)
            msg["Subject"] = subject
            msg["From"] = self.email_user
            msg["To"] = to_email

            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.email_user, self.email_password)
                server.sendmail(self.email_user, to_email, msg.as_string())
            
            logging.info(f"Email sent to {to_email}")
            return True
        except Exception as e:
            logging.error(f"Failed to send email: {e}")
            return False

    def update_sheet(self, sheet_name: str, data: list):
        """
        Mock implementation for Google Sheets update.
        In a real scenario, use gspread here with service account credentials.
        """
        logging.info(f"Adding row to sheet '{sheet_name}': {data}")
        # Placeholder for gspread logic:
        # gc = gspread.service_account(filename='path/to/creds.json')
        # sh = gc.open(sheet_name)
        # sh.sheet1.append_row(data)
        return True
