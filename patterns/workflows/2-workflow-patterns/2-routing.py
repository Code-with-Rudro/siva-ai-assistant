
from typing import Optional, Literal
from datetime import datetime
from pydantic import BaseModel, Field, ValidationError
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

class CalendarRequestType(BaseModel):
    """Determine the type of calendar request"""

    request_type: Literal[
        "new_event",
        "modify_event",
        "other"
    ]

    confidence_score: float = Field(
        ge=0,
        le=1,
        description="Confidence score between 0 and 1"
    )

    description: str


class NewEventDetails(BaseModel):
    """Details for creating a new event"""

    name: str
    date: str
    duration_minutes: int
    participants: list[str]


class Change(BaseModel):
    """Details for changing an existing event"""

    field: str
    new_value: str


class ModifyEventDetails(BaseModel):
    """Details for modifying an existing event"""

    event_identifier: str
    changes: list[Change]
    participants_to_add: list[str]
    participants_to_remove: list[str]


class CalendarResponse(BaseModel):
    """Final response format"""

    success: bool
    message: str
    calendar_link: Optional[str] = None


# --------------------------------------------------------------
# Helper function for structured output
# --------------------------------------------------------------

def ask_model(system_prompt: str, user_prompt: str, schema):

    schema_description = json.dumps(
        schema.model_json_schema(),
        indent=2
    )

    enhanced_prompt = (
        system_prompt
        + "\n\nOUTPUT JSON SCHEMA:\n"
        + schema_description
        + "\n\nReturn JSON matching this schema exactly. "
        "Do not add Markdown or explanations."
    )

    for attempt in range(2):

        completion = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": enhanced_prompt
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

        try:
            return schema.model_validate_json(response)

        except ValidationError as error:

            logger.warning(
                f"Structured output validation failed "
                f"(attempt {attempt + 1}/2): {error}"
            )

            if attempt == 1:
                raise

            user_prompt = (
                user_prompt
                + "\n\nYour previous response did not match "
                "the required JSON schema.\n"
                + "Validation error:\n"
                + str(error)
                + "\nReturn corrected JSON only."
            )


# --------------------------------------------------------------
# Step 2: Routing function
# --------------------------------------------------------------

def route_calendar_request(
    user_input: str
) -> CalendarRequestType:

    """Determine the type of calendar request"""

    logger.info("Routing calendar request")

    result = ask_model(
        system_prompt=(
            "You are an intelligent calendar request router.\n\n"

            "Classify the user's request into exactly one category:\n\n"

            "1. new_event:\n"
            "The user wants to create, schedule, arrange, "
            "or book a NEW meeting, appointment, or event.\n\n"

            "2. modify_event:\n"
            "The user wants to change, reschedule, move, "
            "cancel, or update an EXISTING calendar event.\n\n"

            "3. other:\n"
            "The request is unrelated to calendar operations.\n\n"

            "EXAMPLES:\n"
            "Schedule a team meeting next Tuesday -> new_event\n"
            "Move my meeting to Wednesday at 3 PM -> modify_event\n"
            "What's the weather today? -> other\n\n"

            "Do not confuse creating a new event with modifying "
            "an existing event.\n"

            "Preserve the original meaning of the user's request "
            "in description.\n"

            "Return request_type, confidence_score and description."
        ),

        user_prompt=(
            f"Classify this request:\n{user_input}"
        ),

        schema=CalendarRequestType
    )

    logger.info(
        f"Request routed as: {result.request_type} "
        f"with confidence: {result.confidence_score:.2f}"
    )

    return result


# --------------------------------------------------------------
# Step 3: Handle new event requests
# --------------------------------------------------------------

def handle_new_event(
    description: str
) -> CalendarResponse:

    """Process a new event request"""

    logger.info("Processing new event request")

    today = datetime.now()

    date_context = (
        f"Today is {today.strftime('%A, %B %d, %Y')}."
    )

    details = ask_model(
        system_prompt=(
            f"{date_context}\n\n"

            "You are a calendar event information extractor.\n\n"

            "Extract:\n"
            "- Event name\n"
            "- Event date and time\n"
            "- Duration in minutes\n"
            "- Participants\n\n"

            "RULES:\n"
            "1. Resolve relative dates using today's date.\n"
            "2. Calculate the correct calendar date for weekdays. "
            "Do not guess or invent dates.\n"
            "3. Use ISO 8601 date format.\n"
            "4. Convert hours into minutes.\n"
            "5. If duration is missing, use 60 minutes.\n"
            "6. Include ONLY participants explicitly named "
            "in the request.\n"
            "7. Never add fictional participants.\n"
            "8. Preserve the requested time accurately.\n\n"

            "Return name, date, duration_minutes and participants."
        ),

        user_prompt=description,

        schema=NewEventDetails
    )

    logger.info(
        f"New event details:\n"
        f"{details.model_dump_json(indent=2)}"
    )

    participant_text = (
        ", ".join(details.participants)
        if details.participants
        else "no specified participants"
    )

    return CalendarResponse(
        success=True,

        message=(
            f"New event prepared: '{details.name}' "
            f"for {details.date}, lasting "
            f"{details.duration_minutes} minutes, "
            f"with {participant_text}."
        ),

        calendar_link=None
    )


# --------------------------------------------------------------
# Step 4: Handle modify event requests
# --------------------------------------------------------------

def handle_modify_event(
    description: str
) -> CalendarResponse:

    """Process an event modification request"""

    logger.info("Processing event modification request")

    details = ask_model(
        system_prompt=(
            "You are a calendar event modification assistant.\n\n"

            "Extract these details:\n"
            "1. event_identifier: identify the existing event.\n"
            "2. changes: a list of objects, each containing "
            "'field' and 'new_value'.\n"
            "3. participants_to_add: a list of names to add.\n"
            "4. participants_to_remove: a list of names to remove.\n\n"

            "IMPORTANT JSON EXAMPLE:\n"

            "{\n"
            '  "event_identifier": "Team meeting with Alice and Bob",\n'
            '  "changes": [\n'
            '    {"field": "date", "new_value": "Wednesday"},\n'
            '    {"field": "time", "new_value": "3:00 PM"}\n'
            "  ],\n"
            '  "participants_to_add": [],\n'
            '  "participants_to_remove": []\n'
            "}\n\n"

            "STRICT RULES:\n"
            "- Every changes item MUST be an object.\n"
            "- Every changes object MUST contain field and new_value.\n"
            "- Never return plain strings inside changes.\n"
            "- Use empty lists if no participants are added "
            "or removed.\n"
            "- Do not invent event details or modifications.\n"
            "- Preserve the user's requested changes accurately.\n\n"

            "Return valid JSON only."
        ),

        user_prompt=(
            f"Extract the modification details from this request:\n"
            f"{description}"
        ),

        schema=ModifyEventDetails
    )

    logger.info(
        f"Modification details:\n"
        f"{details.model_dump_json(indent=2)}"
    )

    changes_text = ", ".join(
        f"{change.field}: {change.new_value}"
        for change in details.changes
    )

    if not changes_text:
        changes_text = "No specific field changes identified"

    return CalendarResponse(
        success=True,

        message=(
            f"Modification prepared for event "
            f"'{details.event_identifier}'. "
            f"Changes: {changes_text}. "
            f"Participants to add: "
            f"{', '.join(details.participants_to_add) or 'None'}. "
            f"Participants to remove: "
            f"{', '.join(details.participants_to_remove) or 'None'}."
        ),

        calendar_link=None
    )


# --------------------------------------------------------------
# Step 5: Main routing workflow
# --------------------------------------------------------------

def process_calendar_request(
    user_input: str
) -> Optional[CalendarResponse]:

    """Main function implementing the routing workflow"""

    logger.info("Processing calendar request")

    # Stage 1: Route the request
    route_result = route_calendar_request(user_input)

    # Check confidence threshold
    if route_result.confidence_score < 0.7:

        logger.warning(
            f"Low confidence score: "
            f"{route_result.confidence_score:.2f}"
        )

        return None

    # Stage 2: Route to the appropriate handler

    if route_result.request_type == "new_event":

        logger.info("Routing to new event handler")

        return handle_new_event(
            route_result.description
        )

    elif route_result.request_type == "modify_event":

        logger.info("Routing to modify event handler")

        return handle_modify_event(
            route_result.description
        )

    else:

        logger.warning("Request type not supported")

        return None


# --------------------------------------------------------------
# Step 6: Test with new event
# --------------------------------------------------------------

print("\n========== NEW EVENT REQUEST ==========")

new_event_input = (
    "Let's schedule a team meeting next Tuesday at 2pm "
    "with Alice and Bob"
)

result = process_calendar_request(new_event_input)

if result:
    print("\nResponse:", result.message)
else:
    print("\nRequest could not be processed.")


# --------------------------------------------------------------
# Step 7: Test with modify event
# --------------------------------------------------------------

print("\n========== MODIFY EVENT REQUEST ==========")

modify_event_input = (
    "Can you move the team meeting with Alice and Bob "
    "to Wednesday at 3pm instead?"
)

result = process_calendar_request(modify_event_input)

if result:
    print("\nResponse:", result.message)
else:
    print("\nRequest could not be processed.")


# --------------------------------------------------------------
# Step 8: Test with invalid request
# --------------------------------------------------------------

print("\n========== INVALID REQUEST ==========")

invalid_input = (
    "What's the weather like today?"
)

result = process_calendar_request(invalid_input)

if not result:
    print("\nRequest not recognized as a calendar operation.")
