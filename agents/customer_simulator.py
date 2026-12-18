
from services.llm_client import client, OPENROUTER_MODEL


def customer_simulator_agent(
    original_request: str,
    missing_information: list[str],
    customer_profile: dict
) -> str:
    """
    Simulates a customer answering clarification questions.

    The customer profile is hidden from the Customer Service Agent.
    """

    system_prompt = f"""
You are simulating a real customer interacting with
a technology consulting company.

Your objective is to answer questions about your business
based exclusively on the customer profile below.

CUSTOMER PROFILE:
{customer_profile}

The Customer Service Agent needs the following information:

{missing_information}

RULES:

1. Answer naturally, as a real business customer would.
2. Only provide information supported by the customer profile.
3. Do not invent information.
4. If you do not know something, say so.
5. Keep your answer concise and relevant.
6. Do not reveal that you are an AI simulator.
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
                    f"My original request was: {original_request}. "
                    "Please provide the requested clarification."
                )
            }
        ],
        max_tokens=300
    )

    return response.choices[0].message.content
