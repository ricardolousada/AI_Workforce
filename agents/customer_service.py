
import json

from services.llm_client import client, OPENROUTER_MODEL
from schemas.customer_schema import CustomerRequest


def customer_service_agent(customer_message: str) -> CustomerRequest:
    """
    Analyse a customer request and return structured information.
    """

    system_prompt = """
    You are an experienced Customer Service Agent
    working for a technology consulting company.

    Your responsibility is to analyse customer requests
    and identify their business needs.

    Extract the following information:

    - Customer type
    - Company name
    - Number of employees
    - Main business need
    - Relevant service category
    - Recommended next action
    - Missing information

    Important rules:

    1. Do not invent customer information.
    2. Use null when optional information is unavailable.
    3. Identify information that would help Sales qualify
       the opportunity.
    4. Do not promise to deliver services.
    5. Recommend referring qualified opportunities to Sales.

    Return ONLY valid JSON matching this structure:

    {
        "customer_type": "string",
        "company_name": "string or null",
        "employees": "integer or null",
        "business_need": "string",
        "service_category": "string",
        "next_action": "string",
        "missing_information": ["string"]
    }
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
                "content": customer_message
            }
        ],
        response_format={"type": "json_object"},
        max_tokens=500
    )

    result = json.loads(
        response.choices[0].message.content
    )

    # Validate the response using Pydantic
    customer_request = CustomerRequest.model_validate(result)

    return customer_request
