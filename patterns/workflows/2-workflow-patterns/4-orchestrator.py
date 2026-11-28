
from typing import List, Dict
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
# Step 1: Define the data models
# --------------------------------------------------------------

class SubTask(BaseModel):
    """Blog section task defined by orchestrator"""

    section_type: str = Field(
        description="Type of blog section to write"
    )

    description: str = Field(
        description="What this section should cover"
    )

    style_guide: str = Field(
        description="Writing style for this section"
    )

    target_length: int = Field(
        description="Target word count for this section"
    )


class OrchestratorPlan(BaseModel):
    """Orchestrator's blog structure and tasks"""

    topic_analysis: str = Field(
        description="Analysis of the blog topic"
    )

    target_audience: str = Field(
        description="Intended audience for the blog"
    )

    sections: List[SubTask] = Field(
        description="List of sections to write"
    )


class SectionContent(BaseModel):
    """Content written by a worker"""

    content: str = Field(
        description="Written content for the section"
    )

    key_points: List[str] = Field(
        description="Main points covered"
    )


class SuggestedEdits(BaseModel):
    """Suggested edits for a section"""

    section_name: str = Field(
        description="Name of the section"
    )

    suggested_edit: str = Field(
        description="Suggested edit"
    )


class ReviewFeedback(BaseModel):
    """Final review and suggestions"""

    cohesion_score: float = Field(
        ge=0,
        le=1,
        description="How well sections flow together (0-1)"
    )

    suggested_edits: List[SuggestedEdits] = Field(
        description="Suggested edits by section"
    )

    final_version: str = Field(
        description="Complete, polished blog post"
    )


# --------------------------------------------------------------
# Step 2: Define prompts
# --------------------------------------------------------------

ORCHESTRATOR_PROMPT = """
You are an expert blog content planner.

Analyze the following blog topic and divide it into logical sections.

Topic: {topic}

Target Length: {target_length} words

Writing Style: {style}

Create a clear and logical blog structure.

RULES:

1. Analyze the topic and identify its main ideas.
2. Define the intended target audience.
3. Create 4 to 6 logical sections.
4. Arrange sections in a meaningful order.
5. Give every section a clear description.
6. Provide a style guide for every section.
7. Distribute the target word count across sections.
8. Avoid unnecessary repetition between sections.

Return JSON with exactly these fields:

- topic_analysis
- target_audience
- sections

Each section must contain:

- section_type
- description
- style_guide
- target_length
"""


WORKER_PROMPT = """
You are a professional blog writer.

Write one section of a larger blog article.

MAIN TOPIC:
{topic}

SECTION TYPE:
{section_type}

SECTION GOAL:
{description}

STYLE GUIDE:
{style_guide}

TARGET WORD COUNT:
{target_length}

PREVIOUS SECTIONS:
{previous_sections}

INSTRUCTIONS:

1. Write only the assigned section.
2. Follow the provided style guide.
3. Stay focused on the main topic.
4. Avoid repeating information from previous sections.
5. Maintain a logical connection with previous sections.
6. Include useful explanations and examples where appropriate.
7. Do not write the introduction or conclusion unless assigned.
8. Provide a list of important key points.

Return JSON with exactly these fields:

- content
- key_points
"""


REVIEWER_PROMPT = """
You are an expert editor and blog reviewer.

Review the complete blog post.

TOPIC:
{topic}

TARGET AUDIENCE:
{audience}

BLOG SECTIONS:
{sections}

YOUR TASK:

1. Review the complete blog for logical flow.
2. Check consistency of tone and writing style.
3. Identify repeated or unnecessary information.
4. Check transitions between sections.
5. Evaluate how well the sections work together.
6. Suggest improvements for individual sections.
7. Produce a complete polished final blog post.

COHESION SCORE:

Give a score between 0.0 and 1.0.

- 0.0 means very poor cohesion.
- 0.5 means moderate cohesion.
- 1.0 means excellent cohesion.

Return JSON with exactly these fields:

- cohesion_score
- suggested_edits
- final_version

The final_version must contain the complete revised blog post.
"""


# --------------------------------------------------------------
# Step 3: Helper function for structured output
# --------------------------------------------------------------

def ask_model(system_prompt: str, user_prompt: str, schema):

    schema_description = json.dumps(
        schema.model_json_schema(),
        indent=2
    )

    enhanced_prompt = (
        system_prompt
        + "\n\nREQUIRED JSON SCHEMA:\n"
        + schema_description
        + "\n\nReturn valid JSON matching this schema exactly. "
        "Do not include Markdown code fences or explanations."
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
            temperature=0.3
        )

        response = completion.choices[0].message.content

        if not response:
            raise ValueError("The model returned an empty response.")

        try:
            return schema.model_validate_json(response)

        except ValidationError as error:

            logger.warning(
                f"Validation failed (attempt {attempt + 1}/2): {error}"
            )

            if attempt == 1:
                raise

            user_prompt = (
                user_prompt
                + "\n\nYour previous response did not match "
                + "the required JSON schema.\n"
                + str(error)
                + "\nReturn corrected JSON only."
            )


# --------------------------------------------------------------
# Step 4: Implement the Blog Orchestrator
# --------------------------------------------------------------

class BlogOrchestrator:

    def __init__(self):

        self.sections_content = {}


    # ----------------------------------------------------------
    # Orchestrator: Create the blog plan
    # ----------------------------------------------------------

    def get_plan(
        self,
        topic: str,
        target_length: int,
        style: str
    ) -> OrchestratorPlan:

        """Get orchestrator's blog structure plan"""

        logger.info("Creating blog structure plan")

        result = ask_model(
            system_prompt=ORCHESTRATOR_PROMPT.format(
                topic=topic,
                target_length=target_length,
                style=style
            ),

            user_prompt=(
                "Create a complete and logical plan for this blog."
            ),

            schema=OrchestratorPlan
        )

        return result


    # ----------------------------------------------------------
    # Worker: Write an individual section
    # ----------------------------------------------------------

    def write_section(
        self,
        topic: str,
        section: SubTask
    ) -> SectionContent:

        """Worker writes a specific blog section"""

        logger.info(
            f"Worker writing section: {section.section_type}"
        )

        # Get previously written sections
        previous_sections = "\n\n".join(
            [
                f"=== {section_type} ===\n{content.content}"
                for section_type, content
                in self.sections_content.items()
            ]
        )

        if not previous_sections:
            previous_sections = "This is the first section."

        result = ask_model(
            system_prompt=WORKER_PROMPT.format(
                topic=topic,
                section_type=section.section_type,
                description=section.description,
                style_guide=section.style_guide,
                target_length=section.target_length,
                previous_sections=previous_sections
            ),

            user_prompt=(
                f"Write the section: {section.section_type}"
            ),

            schema=SectionContent
        )

        return result


    # ----------------------------------------------------------
    # Reviewer: Review the complete blog
    # ----------------------------------------------------------

    def review_post(
        self,
        topic: str,
        plan: OrchestratorPlan
    ) -> ReviewFeedback:

        """Review and improve overall blog cohesion"""

        logger.info("Reviewing complete blog post")

        sections_text = "\n\n".join(
            [
                f"=== {section_type} ===\n{content.content}"
                for section_type, content
                in self.sections_content.items()
            ]
        )

        result = ask_model(
            system_prompt=REVIEWER_PROMPT.format(
                topic=topic,
                audience=plan.target_audience,
                sections=sections_text
            ),

            user_prompt=(
                "Review these sections and create "
                "the final polished blog post."
            ),

            schema=ReviewFeedback
        )

        return result


    # ----------------------------------------------------------
    # Main Orchestration Workflow
    # ----------------------------------------------------------

    def write_blog(
        self,
        topic: str,
        target_length: int = 1000,
        style: str = "informative"
    ) -> Dict:

        """Coordinate the complete blog writing workflow"""

        logger.info(
            f"Starting blog writing process for: {topic}"
        )

        # Reset state for each new blog
        self.sections_content = {}


        # Stage 1: Create blog plan
        logger.info("STAGE 1: Creating blog plan")

        plan = self.get_plan(
            topic,
            target_length,
            style
        )

        logger.info(
            f"Blog structure planned: "
            f"{len(plan.sections)} sections"
        )

        logger.info(
            f"Blog plan:\n{plan.model_dump_json(indent=2)}"
        )


        # Stage 2: Write each section
        logger.info("STAGE 2: Writing blog sections")

        for section in plan.sections:

            logger.info(
                f"Processing section: {section.section_type}"
            )

            content = self.write_section(
                topic,
                section
            )

            self.sections_content[
                section.section_type
            ] = content

            logger.info(
                f"Completed section: {section.section_type}"
            )


        # Stage 3: Review and polish
        logger.info("STAGE 3: Reviewing blog post")

        review = self.review_post(
            topic,
            plan
        )


        logger.info(
            "Blog writing process completed successfully"
        )

        return {
            "structure": plan,
            "sections": self.sections_content,
            "review": review
        }


# --------------------------------------------------------------
# Step 5: Example usage
# --------------------------------------------------------------

if __name__ == "__main__":

    orchestrator = BlogOrchestrator()

    # Example technical blog post
    topic = "The impact of AI on software development"

    result = orchestrator.write_blog(
        topic=topic,
        target_length=1200,
        style="technical but accessible"
    )


    # ----------------------------------------------------------
    # Display final blog
    # ----------------------------------------------------------

    print("\n" + "=" * 65)
    print("FINAL BLOG POST")
    print("=" * 65)

    print(
        result["review"].final_version
    )


    # ----------------------------------------------------------
    # Display cohesion score
    # ----------------------------------------------------------

    print("\n" + "=" * 65)
    print("BLOG REVIEW RESULTS")
    print("=" * 65)

    print(
        f"\nCohesion Score: "
        f"{result['review'].cohesion_score:.2f}/1.00"
    )


    # ----------------------------------------------------------
    # Display suggested edits
    # ----------------------------------------------------------

    if result["review"].suggested_edits:

        print("\nSUGGESTED EDITS:")

        for edit in result["review"].suggested_edits:

            print(
                f"\nSection: {edit.section_name}"
            )

            print(
                f"Suggested Edit: {edit.suggested_edit}"
            )

    else:

        print("\nNo additional edits suggested.")


    print("\n" + "=" * 65)
    print("ORCHESTRATOR WORKFLOW FINISHED")
    print("=" * 65)
