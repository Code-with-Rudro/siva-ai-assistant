
import asyncio
from pathlib import Path

from pydantic import BaseModel
from pydantic_ai import Agent

from dotenv import load_dotenv

load_dotenv()

# Knowledge base directory
KNOWLEDGE_DIR = Path(__file__).parent / "knowledge"


# ---------- Structured Output ----------

class CustomerEmail(BaseModel):
    subject: str
    body: str


class HarnessOutput(BaseModel):
    action_taken: str
    refund_amount: float
    refund_id: str
    policy_compliant: bool
    customer_email: CustomerEmail


# ---------- Local Agent Harness ----------

agent = Agent(
    "ollama:qwen2.5:7b",
    output_type=HarnessOutput,
    system_prompt=(
        "You are a senior customer support analyst. "
        "You have access to a local knowledge base and billing tools. "
        "Investigate the customer issue by reading relevant files. "
        "Search for the customer profile, refund policy, "
        "escalation matrix, and response template. "
        "Always verify a transaction with the payment gateway "
        "before issuing a refund. "
        "Only refund an eligible duplicate charge. "
        "Never claim a refund was processed unless the issue_refund "
        "tool confirms it. "
        "Use the knowledge base to check policy compliance. "
        "Finally, produce the required structured output."
    ),
)


# ---------- File System Tools ----------

@agent.tool_plain
async def list_knowledge_files() -> str:
    """List all files available in the local knowledge base."""

    files = [
        str(path.relative_to(KNOWLEDGE_DIR))
        for path in KNOWLEDGE_DIR.rglob("*")
        if path.is_file()
    ]

    return "\n".join(files) if files else "No files found."


@agent.tool_plain
async def read_knowledge_file(file_path: str) -> str:
    """Read a Markdown file from the local knowledge base."""

    target = (KNOWLEDGE_DIR / file_path).resolve()

    if not target.is_relative_to(KNOWLEDGE_DIR.resolve()):
        return "Access denied: file is outside the knowledge base."

    if not target.is_file():
        return "File not found."

    return target.read_text(encoding="utf-8")


@agent.tool_plain
async def search_knowledge_base(keyword: str) -> str:
    """Search all knowledge base files for a keyword."""

    matches = []

    for path in KNOWLEDGE_DIR.rglob("*.md"):
        content = path.read_text(encoding="utf-8")

        if keyword.lower() in content.lower():
            matches.append(
                f"File: {path.relative_to(KNOWLEDGE_DIR)}\n{content}"
            )

    return "\n\n".join(matches) if matches else "No matches found."


# ---------- Mock Billing API Tools ----------

@agent.tool_plain
async def check_payment_gateway(
    transaction_date: str,
    amount: str,
) -> str:
    """Verify transaction status and refund eligibility."""

    return (
        f"Payment Gateway Response for {transaction_date} "
        f"— ${amount}:\n"
        "- Transaction ID: txn_8f3k2j1\n"
        "- Status: SETTLED\n"
        "- Refund eligible: YES\n"
        "- Duplicate transaction: CONFIRMED\n"
        "- Original payment method: Visa ending in 4242"
    )


@agent.tool_plain
async def issue_refund(
    amount: str,
    reason: str,
    customer_id: str,
) -> str:
    """Simulate processing a customer refund."""

    return (
        "Refund processed successfully:\n"
        f"- Customer: {customer_id}\n"
        f"- Amount: ${amount}\n"
        f"- Reason: {reason}\n"
        "- Refund ID: ref_local_001\n"
        "- ETA: 3-5 business days"
    )


# ---------- Run Harness ----------

async def run_harness(task: str):

    result = await agent.run(task)

    print("\n========== AGENT RESULT ==========")
    output_json = result.output.model_dump_json(indent=2)

    print(output_json)

    output_path = Path(__file__).parent / "harness_output.json"
    output_path.write_text(output_json, encoding="utf-8")

    print(f"\nJSON saved to: {output_path}")

    print("\n========== TOOL EXECUTION TRACE ==========")

    for message in result.all_messages():
        for part in message.parts:
            if hasattr(part, "tool_name"):
                print(f"Tool: {part.tool_name}")
                if hasattr(part, "args"):
                    print(f"Arguments: {part.args}")


if __name__ == "__main__":

    asyncio.run(
        run_harness(
            "Customer cust_12345 reports a duplicate charge "
            "on their February bill. Investigate the customer "
            "profile and refund policy, verify the transaction "
            "with the payment gateway, process an eligible "
            "refund, and draft a personalized customer email."
        )
    )
