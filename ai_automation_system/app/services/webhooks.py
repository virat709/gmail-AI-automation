from pydantic import BaseModel
from typing import Dict, Any

class WebhookPayload(BaseModel):
    form_id: str
    response_id: str
    answers: Dict[str, Any]

class WebhookHandler:
    def process_form_submission(self, payload: WebhookPayload) -> str:
        """
        Parses a generic form submission and returns a formatted string for the AI.
        """
        # Convert the dictionary of answers into a readable string
        text_content = f"Form ID: {payload.form_id}\nResponse ID: {payload.response_id}\n\nAnswers:\n"
        for question, answer in payload.answers.items():
            text_content += f"- {question}: {answer}\n"
        
        return text_content
