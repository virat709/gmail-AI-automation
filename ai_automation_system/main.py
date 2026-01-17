from fastapi import FastAPI, BackgroundTasks, Request
from app.core import config
from app.db import models, database
from app.services.webhooks import WebhookHandler, WebhookPayload
from app.orchestrator import Orchestrator
from apscheduler.schedulers.background import BackgroundScheduler
from contextlib import asynccontextmanager
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Scheduler
scheduler = BackgroundScheduler()
orchestrator = Orchestrator()
webhook_handler = WebhookHandler()

def run_scheduler():
    """Function to run the email pipeline periodically"""
    try:
        orchestrator.run_email_pipeline()
    except Exception as e:
        logger.error(f"Error in scheduled task: {e}")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    models.Base.metadata.create_all(bind=database.engine)
    scheduler.add_job(run_scheduler, 'interval', minutes=5)
    scheduler.start()
    logger.info("Scheduler started.")
    yield
    # Shutdown
    scheduler.shutdown()
    logger.info("Scheduler shut down.")

app = FastAPI(title="AI Business Process Automation System", lifespan=lifespan)

@app.get("/")
def read_root():
    return {"message": "AI Automation System is running"}

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/webhook/form")
async def handle_form_webhook(payload: WebhookPayload, background_tasks: BackgroundTasks):
    """
    Endpoint to receive form submissions via webhook.
    """
    # Create text representation
    text_content = webhook_handler.process_form_submission(payload)
    
    # Process with AI (in background to respond quickly to webhook)
    # We can reuse extraction logic or specific form logic here
    background_tasks.add_task(process_form_background, text_content)
    
    return {"status": "received", "message": "Processing in background"}

def process_form_background(text_content: str):
    logger.info(f"Processing form submission: {text_content[:50]}...")
    # Example: Classify or Extract
    # 1. Save to DB
    # 2. Extract
    # 3. Action
    # Implementation optional for this demo, but structure is here.
    pass

@app.post("/trigger/email-pipeline")
def trigger_email_pipeline():
    """Manual trigger to run the email pipeline immediately."""
    orchestrator.run_email_pipeline()
    return {"status": "Pipeline triggered"}
