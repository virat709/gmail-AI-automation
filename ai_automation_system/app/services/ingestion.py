import imaplib
import email
from email.header import decode_header
from app.core.config import settings
import logging

class EmailIngester:
    def __init__(self):
        self.imap_server = "imap.gmail.com"
        self.email_user = settings.EMAIL_USER
        self.email_password = settings.EMAIL_PASSWORD

    def fetch_unread_emails(self):
        """
        Connects to IMAP, fetches unread emails, parses them, and yields data.
        """
        try:
            # Connect to the server
            mail = imaplib.IMAP4_SSL(self.imap_server)
            mail.login(self.email_user, self.email_password)
            mail.select("inbox")

            # Search for unread emails
            status, messages = mail.search(None, "UNSEEN")
            if status != "OK":
                logging.warning("No messages found or error searching.")
                return []

            email_ids = messages[0].split()
            results = []

            for email_id in email_ids:
                # Fetch the email body
                res, msg_data = mail.fetch(email_id, "(RFC822)")
                for response_part in msg_data:
                    if isinstance(response_part, tuple):
                        msg = email.message_from_bytes(response_part[1])
                        
                        # Decode subject
                        subject, encoding = decode_header(msg["Subject"])[0]
                        if isinstance(subject, bytes):
                            subject = subject.decode(encoding if encoding else "utf-8")
                        
                        # Get sender
                        from_ = msg.get("From")
                        
                        # Get body
                        body = ""
                        if msg.is_multipart():
                            for part in msg.walk():
                                content_type = part.get_content_type()
                                content_disposition = str(part.get("Content-Disposition"))
                                if "attachment" not in content_disposition:
                                    if content_type == "text/plain":
                                        try:
                                            body = part.get_payload(decode=True).decode("utf-8", errors="replace")
                                        except Exception:
                                            # Fallback to latin-1 if utf-8 fails
                                            body = part.get_payload(decode=True).decode("latin-1", errors="replace")
                                        break  # Prefer plain text
                        else:
                            try:
                                body = msg.get_payload(decode=True).decode("utf-8", errors="replace")
                            except Exception:
                                body = msg.get_payload(decode=True).decode("latin-1", errors="replace")

                        results.append({
                            "source_identifier": from_,
                            "subject": subject,
                            "body": body,
                            "raw": msg.as_string()
                        })
            
            mail.close()
            mail.logout()
            return results
            
        except Exception as e:
            logging.error(f"Error fetching emails: {e}")
            return []
