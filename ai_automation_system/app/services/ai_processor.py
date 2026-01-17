import google.generativeai as genai
from app.core.config import settings
import json
import logging

class AIProcessor:
    def __init__(self):
        if not settings.GOOGLE_API_KEY:
             logging.warning("GOOGLE_API_KEY not found. AI features will fail.")
        else:
            genai.configure(api_key=settings.GOOGLE_API_KEY)
            self.model = genai.GenerativeModel('gemini-pro')

    def extract_info(self, text: str, schema: dict) -> dict:
        """
        Extracts structured information from text based on a provided JSON schema using Gemini.
        """
        prompt = f"""
        You are an expert data extraction assistant. 
        Extract the following information from the user's text:
        {json.dumps(schema, indent=2)}
        
        Return ONLY valid JSON matching the schema. Do not include markdown formatting like ```json.
        
        User Text:
        {text}
        """
        
        try:
            response = self.model.generate_content(prompt)
            content = response.text
            # Clean up potential markdown formatting from Gemini
            content = content.replace("```json", "").replace("```", "").strip()
            return json.loads(content)
                
        except Exception as e:
            logging.error(f"Error in extraction: {e}")
            return {}

    def classify_text(self, text: str, categories: list) -> str:
        """
        Classifies text into one of the provided categories using Gemini.
        """
        prompt = f"""
        Classify the following text into one of these categories:
        {', '.join(categories)}
        
        Return ONLY the category name.
        
        Text:
        {text}
        """
        
        try:
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            logging.error(f"Error in classification: {e}")
            return "Uncategorized"

    def generate_reply(self, context: str, instruction: str) -> str:
        """
        Generates a reply or report based on context and instructions using Gemini.
        """
        prompt = f"""
        Instruction: {instruction}
        
        Context:
        {context}
        """
        
        try:
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            logging.error(f"Error generating reply: {e}")
            return ""
