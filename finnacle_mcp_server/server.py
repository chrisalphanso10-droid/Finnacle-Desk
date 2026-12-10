"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import json
import logging
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims. No fields: the tool takes no input."""
    pass


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.

    Takes no input. The employee's identity comes from the authenticated session, not from the AI model.

    Returns: a JSON array of the employee's expense claims, newest first (sorted by submission date).
    Each claim has these fields:
    - claim_id: the claim identifier (e.g., "EXP-0033")
    - employee_id: the employee who made the claim (e.g., "E017")
    - expense_date: the date of the expense, in YYYY-MM-DD format (e.g., "2026-12-07")
    - vendor: the vendor or merchant name
    - category: the expense category (e.g., "meal", "local_conveyance", "client_entertainment")
    - amount: the amount in rupees, as a string (e.g., "4200")
    - status: the claim status ("pending", "approved", "rejected")
    - submitted_on: the date the claim was submitted, in YYYY-MM-DD format (e.g., "2026-12-08")

    If the employee has no claims, returns an empty array [].
    """
    import csv
    from pathlib import Path

    # Step 4: Read the asker
    asker = asker_id_from(ctx)

    # Step 5: Check if asker is None
    if asker is None:
        raise ValueError("No asker provided. This tool requires an authenticated employee context.")

    # Step 6: Log the call
    logger.info("get_my_expense_claims called by %s", asker)

    # Step 7: Read the claims CSV
    claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    if not claims_file.exists():
        raise RuntimeError("Cannot read expense claims data")

    # Step 8-9: Filter claims and build result
    employee_claims = []
    with open(claims_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["employee_id"] == asker:
                # Build claim dict with 8 fields (exclude decided_by)
                claim = {
                    "claim_id": row["claim_id"],
                    "employee_id": row["employee_id"],
                    "expense_date": row["expense_date"],
                    "vendor": row["vendor"],
                    "category": row["category"],
                    "amount": row["amount"],
                    "status": row["status"],
                    "submitted_on": row["submitted_on"]
                }
                employee_claims.append(claim)

    # Step 10: Sort by submitted_on descending (newest first)
    sorted_claims = sorted(employee_claims, key=lambda c: c["submitted_on"], reverse=True)

    # Step 11: Return as JSON
    return json.dumps(sorted_claims, ensure_ascii=False)
