
from services.llm_client import client, OPENROUTER_MODEL

from schemas.finance_schema import EffortEstimate

from tools.pricing_tools import calculate_quote


def finance_agent(
    sales_opportunity: dict
):

    """
    Analyse a commercial opportunity, estimate delivery
    effort and generate a preliminary financial quotation.
    """

    print("\n[Finance Agent] Analysing commercial opportunity...")

    system_prompt = """
You are an experienced Finance and Project Estimation
Consultant working for a technology consulting company.

Your responsibility is to estimate the professional
effort required to deliver a proposed technology solution.

You must analyse the commercial opportunity and estimate
the hours required for each relevant professional role.

AVAILABLE ROLES:

- Project Manager
- Business Analyst
- AI Consultant
- AI Engineer
- QA Engineer

IMPORTANT RULES:

1. Estimate realistic implementation effort.
2. Only include roles relevant to the project.
3. Do not invent customer requirements.
4. Consider the complexity of the proposed solution.
5. Include discovery, design, implementation and testing
   effort where relevant.
6. Identify assumptions and project risks.
7. Do not calculate prices or hourly rates.
8. Do not include VAT or financial calculations.
9. Return only valid JSON.

Use EXACTLY this JSON structure:

{
    "implementation_summary": "Description of the implementation",
    "role_efforts": [
        {
            "role": "AI Engineer",
            "hours": 100,
            "rationale": "Reason for the estimated hours"
        }
    ],
    "risks": [
        "Implementation risk"
    ],
    "assumptions": [
        "Assumption requiring confirmation"
    ]
}

The role field must use one of the five exact role names
listed above.
"""

    response = client.chat.completions.create(

        model=OPENROUTER_MODEL,

        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": (
                    "Estimate the implementation effort for "
                    "this commercial opportunity:\n\n"
                    f"{sales_opportunity}"
                )
            }
        ],

        response_format={"type": "json_object"},

        max_tokens=1200
    )

    result = response.choices[0].message.content

    print("\n[Finance Agent] Effort estimation received.")

    print("\n[Finance Agent] Estimated effort:")
    print(result)

    # Validate LLM output against our Pydantic schema

    effort_estimate = EffortEstimate.model_validate_json(
        result
    )

    # Calculate financial values using Python

    quote = calculate_quote(effort_estimate)

    print("\n[Finance Agent] Financial calculations completed.")

    return {
        "effort_estimate": effort_estimate.model_dump(),
        "finance_quote": quote.model_dump()
    }
