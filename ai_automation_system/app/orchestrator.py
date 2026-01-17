from app.services.ingestion import EmailIngester
from app.services.ai_processor import AIProcessor
from app.services.actions import ActionDispatcher
from app.db.database import SessionLocal
from app.db.models import Interaction, ProcessedData
import json
import logging

class Orchestrator:
    def __init__(self):
        self.email_ingester = EmailIngester()
        self.ai_processor = AIProcessor()
        self.actions = ActionDispatcher()

    def run_email_pipeline(self):
        """
        Polls emails, processes them, and triggers actions.
        """
        logging.info("Starting email pipeline...")
        emails = self.email_ingester.fetch_unread_emails()
        logging.info(f"Found {len(emails)} unread emails.")
        
        db = SessionLocal()
        
        for email_data in emails:
            # 1. Log Interaction
            interaction = Interaction(
                source_type="email",
                source_identifier=email_data["source_identifier"],
                raw_content=email_data["raw"]
            )
            db.add(interaction)
            db.commit()
            db.refresh(interaction)

            # 2. Process with AI (Example: Extract Actionable Info)
            # Define a schema for what we want to extract
            extraction_schema = {
                "intent": "What is the user asking for? (e.g., 'invoice', 'support', 'greeting')",
                "sender_name": "Name of the sender",
                "urgency": "high/medium/low",
                "requires_response": "boolean"
            }
            
            extracted = self.ai_processor.extract_info(email_data["body"], extraction_schema)
            
            # 3. Store Processed Data
            processed = ProcessedData(
                interaction_id=interaction.id,
                ai_summary=json.dumps(extracted),
                extracted_json=json.dumps(extracted),
                action_taken="pending"
            )
            db.add(processed)
            db.commit()

            # 4. Trigger Action
            if extracted.get("requires_response"):
                # Draft a reply
                reply_body = self.ai_processor.generate_reply(
                    context=email_data["body"],
                    instruction="Draft a polite and helpful reply based on the user's request."
                )
                
                # Send email (In production, maybe save as draft or require approval)
                # For demo, we might just log it or send if safely configured
                self.actions.send_email(
                    to_email=email_data["source_identifier"], # Note: "From" field might be "Name <email>", needs parsing in real app
                    subject=f"Re: {email_data['subject']}",
                    body=reply_body
                )
                processed.action_taken = "replied"
            else:
                logging.info(f"No response required for email from {email_data['source_identifier']}")
                processed.action_taken = "logged"

            db.commit()

        db.close()
        logging.info("Email pipeline finished.")
