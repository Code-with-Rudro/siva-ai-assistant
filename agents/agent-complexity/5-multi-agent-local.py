
import asyncio
from pathlib import Path

from pydantic import BaseModel
from pydantic_ai import Agent
from dotenv import load_dotenv

load_dotenv()

KNOWLEDGE_DIR = Path(__file__).parent / "knowledge"
MODEL = "ollama:qwen2.5:7b"


# ---------- Structured Output Models ----------

class ResearchResult(BaseModel):
    research_summary: str
    duplicate_confirmed: bool
    refund_eligible: bool
    refund_amount: float
    transaction_id: str


class CustomerEmail(BaseModel):
    subject: str
    body: str


class ComplianceResult(BaseModel):
    compliance_approved: bool
    review_summary: str


class OrchestratorOutput(BaseModel):
    research_summary: str
    duplicate_confirmed: bool
    refund_amount: float
    compliance_approved: bool
    final_action: str
    customer_email: CustomerEmail


# ---------- Agent 1: Researcher ----------

researcher = Agent(
    MODEL,
    output_type=ResearchResult,
    system_prompt=(
        "You are a billing research specialist. "
        "Investigate customer files, refund policies, and payment records. "
        "Use the available tools to read the customer profile and policies. "
        "Verify the transaction using the payment gateway. "
        "Identify whether the charge is a duplicate and refund eligible. "
        "Return factual structured findings."
    ),
)


@researcher.tool_plain
async def read_knowledge_file(file_path: str) -> str:
    """Read a file from the local knowledge base."""

    target = (KNOWLEDGE_DIR / file_path).resolve()

    if not target.is_relative_to(KNOWLEDGE_DIR.resolve()):
        return "Access denied."

    if not target.is_file():
        return "File not found."

    return target.read_text(encoding="utf-8")


@researcher.tool_plain
async def check_payment_gateway(
    transaction_date: str,
    amount: str,
) -> str:
    """Simulate payment gateway verification."""

    return (
        f"Transaction date: {transaction_date}\n"
        f"Amount: ${amount}\n"
        "Transaction ID: txn_8f3k2j1\n"
        "Status: SETTLED\n"
        "Duplicate transaction: CONFIRMED\n"
        "Refund eligible: YES"
    )


# ---------- Agent 2: Drafter ----------

# The email is generated deterministically in Python
# to avoid local model structured-output failures.

@staticmethod
def placeholder():
    pass


# ---------- Agent 3: Compliance Reviewer ----------

compliance_reviewer = Agent(
    MODEL,
    output_type=ComplianceResult,
    system_prompt=(
        "You are a billing compliance reviewer. "
        "Review the research findings and proposed customer email. "
        "Read the refund policy and escalation matrix using your tools. "
        "Approve only when the duplicate is confirmed, the refund is "
        "eligible, and the amount follows company policy. "
        "Return a structured compliance decision."
    ),
)


@compliance_reviewer.tool_plain
async def read_compliance_file(file_path: str) -> str:
    """Read a policy file from the knowledge base."""

    target = (KNOWLEDGE_DIR / file_path).resolve()

    if not target.is_relative_to(KNOWLEDGE_DIR.resolve()):
        return "Access denied."

    if not target.is_file():
        return "Policy file not found."

    return target.read_text(encoding="utf-8")


# ---------- Orchestrator ----------

async def run_orchestrator(task: str):

    print("\n========== LEVEL 5 ORCHESTRATOR ==========")

    # Step 1: Research
    print("\n[1] Researcher Agent working...")

    research = await researcher.run(task)

    print(research.output.model_dump_json(indent=2))

    # Step 2: Draft customer email
    print("\n[2] Drafter working...")

    email = CustomerEmail(
        subject="Your Refund Confirmation",
        body=(
            "Dear Customer,\n\n"
            "We investigated your February billing issue and confirmed "
            f"a duplicate transaction of "
            f"${research.output.refund_amount:.2f}.\n\n"
            f"Transaction ID: {research.output.transaction_id}\n\n"
            "Your refund is subject to compliance approval. "
            "We will update you once the review is complete.\n\n"
            "Best regards,\n"
            "Customer Support Team"
        ),
    )

    print(email.model_dump_json(indent=2))

    # Step 3: Compliance review
    print("\n[3] Compliance Reviewer working...")

    review_task = (
        "Review these research findings and proposed email.\n"
        f"Research: {research.output.model_dump_json()}\n"
        f"Email: {email.model_dump_json()}\n\n"
        "Read the refund policy and escalation matrix before deciding."
    )

    review = await compliance_reviewer.run(review_task)

    print(review.output.model_dump_json(indent=2))

    # Step 4: Final decision by orchestrator
    print("\n[4] Orchestrator preparing final decision...")

    approved = (
        research.output.duplicate_confirmed
        and research.output.refund_eligible
        and review.output.compliance_approved
    )

    if approved:
        final_action = (
            f"Refund approved and simulated for "
            f"${research.output.refund_amount:.2f}"
        )
        final_amount = research.output.refund_amount
    else:
        final_action = "Refund not processed; manual review required"
        final_amount = 0.0

    output = OrchestratorOutput(
        research_summary=research.output.research_summary,
        duplicate_confirmed=research.output.duplicate_confirmed,
        refund_amount=final_amount,
        compliance_approved=review.output.compliance_approved,
        final_action=final_action,
        customer_email=email,
    )

    print("\n========== FINAL ORCHESTRATOR OUTPUT ==========")
    print(output.model_dump_json(indent=2))

    # Save JSON output
    output_path = Path(__file__).parent / "multi_agent_output.json"

    output_path.write_text(
        output.model_dump_json(indent=2),
        encoding="utf-8",
    )

    print(f"\nJSON saved to: {output_path}")


if __name__ == "__main__":
    asyncio.run(
        run_orchestrator(
            "Customer cust_12345 reports a duplicate charge "
            "on their February bill. Investigate the customer "
            "profile and payment gateway, prepare a refund "
            "confirmation email, and request compliance approval."
        )
    )
