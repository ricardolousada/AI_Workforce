
from services.llm_client import client, OPENROUTER_MODEL
from schemas.sales_schema import SalesOpportunity


def sales_agent(customer_request: dict) -> SalesOpportunity:
    """
    Analyse a qualified customer request and create
    a structured commercial opportunity.
    """

    system_prompt = """
You are an experienced B2B Sales Consultant working
for a technology consulting company.

Your responsibility is to transform customer requests
into structured commercial opportunities.

Analyse the customer information and identify:

1. The commercial opportunity.
2. The customer's main pain points.
3. Relevant technology consulting services.
4. The potential business value.
5. Assumptions requiring validation.
6. The recommended next sales action.

Available service areas:

- Artificial Intelligence and Machine Learning
- Business Process Automation
- HR Automation
- Finance Automation
- Data Analytics
- Cloud Services
- Software Development
- IT Consulting

IMPORTANT RULES:

- Only recommend services relevant to the customer.
- Do not invent customer information.
- Do not invent financial benefits or guaranteed savings.
- Clearly identify assumptions.
- Do not calculate prices or produce quotations.
- If information is missing, document it as an assumption.
- Recommend a practical next commercial action.

CRITICAL:
Return ONLY valid JSON.
Use EXACTLY the following field names.
Do not rename, omit or add fields.

{
    "opportunity_summary": "Description of the commercial opportunity",
    "customer_pain_points": [
        "Customer pain point 1"
    ],
    "recommended_services": [
        "Recommended service 1"
    ],
    "value_proposition": "Expected business value",
    "assumptions": [
        "Assumption requiring validation"
    ],
    "sales_next_step": "Recommended next commercial action"
}
"""

    print("\n[Sales Agent] Analysing customer opportunity...")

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
                    "Analyse this customer request and create "
                    "a commercial opportunity:\n\n"
                    f"{customer_request}"
                )
            }
        ],
        response_format={"type": "json_object"},
        max_tokens=900
    )

    result = response.choices[0].message.content

    print("\n[Sales Agent] Raw LLM response:")
    print(result)

    try:
        opportunity = SalesOpportunity.model_validate_json(result)

    except Exception as error:
        print("\n[Sales Agent] Validation error:")
        print(error)
        raise

    print("\n[Sales Agent] Opportunity successfully validated.")

    return opportunity

