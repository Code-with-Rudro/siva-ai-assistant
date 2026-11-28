
from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field
from openai import OpenAI
import logging
import json


# --------------------------------------------------------------
# Logging configuration
# --------------------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

logger = logging.getLogger(__name__)


# --------------------------------------------------------------
# Ollama configuration
# --------------------------------------------------------------

client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

model = "qwen2.5:7b"


# --------------------------------------------------------------
# Step 1: Define data models
# --------------------------------------------------------------

class EventExtraction(BaseModel):
    description: str = Field(
        description="Raw description of the event"
    )

    is_calendar_event: bool = Field(
        description="Whether this text describes a calendar event"
    )

    confidence_score: float = Field(
        description="Confidence score between 0 and 1"
    )


class EventDetails(BaseModel):
    name: str
    date: str
    duration_minutes: int
    participants: list[str]


class EventConfirmation(BaseModel):
    confirmation_message: str
    calendar_link: Optional[str] = None


# --------------------------------------------------------------
# Helper function for structured output
# --------------------------------------------------------------

def ask_model(system_prompt: str, user_prompt: str, schema):

    completion = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        response_format={"type": "json_object"},
        temperature=0
    )

    response = completion.choices[0].message.content

    if not response:
        raise ValueError("The model returned an empty response.")

    return schema.model_validate_json(response)


# --------------------------------------------------------------
# Step 2: First LLM call - Event extraction
# --------------------------------------------------------------

def extract_event_info(user_input: str) -> EventExtraction:

    logger.info("Starting event extraction analysis")

    today = datetime.now()

    date_context = (
        f"Today is {today.strftime('%A, %B %d, %Y')}."
    )

    result = ask_model(
        system_prompt=(
            f"{date_context}\n"
            "You are an expert calendar request classifier.\n\n"

            "CLASSIFICATION RULES:\n"

            "1. Set is_calendar_event to true when the user asks "
            "to schedule, arrange, plan, book, or organize a meeting, "
            "appointment, event, or activity at a specific or relative "
            "date or time.\n"

            "2. A meeting with a date or time is a calendar event, "
            "even when participants and the meeting purpose are mentioned.\n"

            "3. Set is_calendar_event to false when the user only asks "
            "to send an email, explain something, or perform a task "
            "without scheduling an event.\n"

            "4. Preserve the user's original request in description.\n"

            "5. Set confidence_score between 0 and 1.\n\n"

            "IMPORTANT EXAMPLES:\n"

            "Request: Schedule a team meeting next Tuesday at 2pm "
            "with Alice and Bob.\n"
            "is_calendar_event: true\n\n"

            "Request: Send an email to Alice and Bob about the project.\n"
            "is_calendar_event: false\n\n"

            "Return valid JSON with exactly these fields: "
            "description, is_calendar_event, confidence_score.\n"
            "Do not include Markdown or additional text."
        ),

        user_prompt=(
            f"Classify this request:\n{user_input}"
        ),

        schema=EventExtraction
    )

    logger.info(
        f"Extraction complete - Is calendar event: "
        f"{result.is_calendar_event}, "
        f"Confidence: {result.confidence_score:.2f}"
    )

    return result


# --------------------------------------------------------------
# Step 3: Second LLM call - Parse event details
# --------------------------------------------------------------

def parse_event_details(description: str) -> EventDetails:

    logger.info("Starting event details parsing")

    today = datetime.now()

    date_context = (
        f"Today is {today.strftime('%A, %B %d, %Y')}."
    )

    result = ask_model(
        system_prompt=(
            f"{date_context}\n"

            "You are an event information extraction assistant.\n"

            "Extract the following details from the user's request:\n"
            "- Event name\n"
            "- Event date and time\n"
            "- Duration in minutes\n"
            "- Participants\n\n"

            "RULES:\n"
            "1. Resolve relative dates using today's date.\n"
            "2. Use ISO 8601 format for the date.\n"
            "3. Convert hours into minutes.\n"
            "4. If duration is not specified, use 60 minutes.\n"
            "5. Include only explicitly mentioned participants.\n"
            "6. Do not invent missing information.\n\n"

            "Return valid JSON with exactly these fields: "
            "name, date, duration_minutes, participants."
        ),

        user_prompt=description,

        schema=EventDetails
    )

    logger.info(
        f"Parsed event details - Name: {result.name}, "
        f"Date: {result.date}, "
        f"Duration: {result.duration_minutes} min"
    )

    logger.info(
        f"Participants: {', '.join(result.participants)}"
    )

    return result


# --------------------------------------------------------------
# Step 4: Third LLM call - Generate confirmation
# --------------------------------------------------------------

def generate_confirmation(
    event_details: EventDetails
) -> EventConfirmation:

    logger.info("Generating confirmation message")

    result = ask_model(
        system_prompt=(
            "You are a professional calendar assistant.\n\n"

            "Generate a friendly and natural confirmation message "
            "for the event details provided.\n\n"

            "Include:\n"
            "- Event name\n"
            "- Date and time\n"
            "- Duration\n"
            "- Participants\n\n"

            "Sign off with your name: Susie.\n\n"

            "Return valid JSON with exactly these fields: "
            "confirmation_message and calendar_link.\n"

            "Use null for calendar_link because no real calendar "
            "integration is available."
        ),

        user_prompt=json.dumps(
            event_details.model_dump(),
            ensure_ascii=False
        ),

        schema=EventConfirmation
    )

    logger.info("Confirmation message generated successfully")

    return result


# --------------------------------------------------------------
# Step 5: Chain the functions together
# --------------------------------------------------------------

def process_calendar_request(
    user_input: str
) -> Optional[EventConfirmation]:

    logger.info("Processing calendar request")

    # Stage 1: Event extraction
    initial_extraction = extract_event_info(user_input)

    # Gate check
    if (
        not initial_extraction.is_calendar_event
        or initial_extraction.confidence_score < 0.7
    ):

        logger.warning(
            f"Gate check failed - "
            f"is_calendar_event: {initial_extraction.is_calendar_event}, "
            f"confidence: {initial_extraction.confidence_score:.2f}"
        )

        return None

    logger.info(
        "Gate check passed, proceeding with event processing"
    )

    # Stage 2: Extract detailed information
    event_details = parse_event_details(
        initial_extraction.description
    )

    # Stage 3: Generate confirmation
    confirmation = generate_confirmation(event_details)

    logger.info(
        "Calendar request processing completed successfully"
    )

    return confirmation


# --------------------------------------------------------------
# Step 6: Test valid calendar request
# --------------------------------------------------------------

print("\n========== VALID CALENDAR REQUEST ==========")

user_input = (
    "Let's schedule a 1h team meeting next Tuesday at 2pm "
    "with Alice and Bob to discuss the project roadmap."
)

result = process_calendar_request(user_input)

if result:

    print("\nConfirmation:")
    print(result.confirmation_message)

    if result.calendar_link:
        print("Calendar Link:", result.calendar_link)

else:
    print("This doesn't appear to be a calendar event request.")


# --------------------------------------------------------------
# Step 7: Test invalid calendar request
# --------------------------------------------------------------

print("\n========== INVALID CALENDAR REQUEST ==========")

user_input = (
    "Can you send an email to Alice and Bob "
    "to discuss the project roadmap?"
)

result = process_calendar_request(user_input)

if result:

    print("\nConfirmation:")
    print(result.confirmation_message)

    if result.calendar_link:
        print("Calendar Link:", result.calendar_link)

else:
    print("This doesn't appear to be a calendar event request.")
