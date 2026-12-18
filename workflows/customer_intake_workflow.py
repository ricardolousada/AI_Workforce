
from typing import TypedDict

from langgraph.graph import StateGraph, START, END

# Import agents
from agents.customer_service import customer_service_agent
from agents.customer_simulator import customer_simulator_agent
from agents.sales_agent import sales_agent
from agents.finance_agent import finance_agent


# ==================================================
# CONFIGURATION
# ==================================================

MAX_CLARIFICATION_ROUNDS = 2


# ==================================================
# 1. WORKFLOW STATE
# ==================================================

class CustomerIntakeState(TypedDict):
    customer_message: str
    conversation: str
    customer_request: dict
    customer_profile: dict
    clarification_round: int
    simulated_responses: list[str]
    sales_opportunity: dict
    effort_estimate: dict
    finance_quote: dict
    workflow_status: str


# ==================================================
# 2. CUSTOMER SERVICE AGENT
# ==================================================

def analyse_customer_request(
    state: CustomerIntakeState
) -> dict:

    print("\n[Customer Service Agent] Analysing request...")

    result = customer_service_agent(
        state["conversation"]
    )

    customer_data = result.model_dump()

    print("[Customer Service Agent] Analysis completed.")

    print("\nExtracted customer information:")

    for key, value in customer_data.items():
        print(f"  {key}: {value}")

    return {
        "customer_request": customer_data
    }


# ==================================================
# 3. CUSTOMER SIMULATOR
# ==================================================

def simulate_customer_response(
    state: CustomerIntakeState
) -> dict:

    print("\n[Customer Simulator] Preparing response...")

    missing_information = (
        state["customer_request"]["missing_information"]
    )

    response = customer_simulator_agent(
        original_request=state["customer_message"],
        missing_information=missing_information,
        customer_profile=state["customer_profile"]
    )

    print(f"\n[Simulated Customer] {response}")

    # Add the clarification to the conversation history

    new_conversation = (
        state["conversation"]
        + "\n\nCustomer clarification: "
        + response
    )

    new_responses = (
        state["simulated_responses"] + [response]
    )

    return {
        "conversation": new_conversation,
        "simulated_responses": new_responses,
        "clarification_round": (
            state["clarification_round"] + 1
        )
    }


# ==================================================
# 4. WORKFLOW ROUTING
# ==================================================

def route_after_analysis(
    state: CustomerIntakeState
) -> str:

    missing_information = (
        state["customer_request"]["missing_information"]
    )

    clarification_round = state["clarification_round"]

    print("\n========== ROUTING DIAGNOSTICS ==========")
    print(f"Clarification round: {clarification_round}")
    print(f"Missing information: {missing_information}")
    print("=========================================")

    # Ask for clarification if attempts remain

    if (
        missing_information
        and clarification_round < MAX_CLARIFICATION_ROUNDS
    ):

        print("[Workflow] Requesting customer clarification.")

        return "clarify"

    # Continue to Sales even if some information
    # remains unavailable after clarification attempts.

    if missing_information:

        print(
            "[Workflow] Clarification limit reached. "
            "Proceeding with available information."
        )

    print("[Workflow] Sending opportunity to Sales.")

    return "sales"


# ==================================================
# 5. SALES AGENT
# ==================================================

def create_sales_opportunity(
    state: CustomerIntakeState
) -> dict:

    print("\n[Sales Agent] Creating commercial opportunity...")

    opportunity = sales_agent(
        state["customer_request"]
    )

    opportunity_data = opportunity.model_dump()

    print("[Sales Agent] Commercial opportunity created.")

    return {
        "sales_opportunity": opportunity_data
    }


# ==================================================
# 6. FINANCE AGENT
# ==================================================

def create_financial_quote(
    state: CustomerIntakeState
) -> dict:

    print("\n[Finance Agent] Preparing financial quotation...")

    result = finance_agent(
        state["sales_opportunity"]
    )

    print("[Finance Agent] Financial quotation generated.")

    return {
        "effort_estimate": result["effort_estimate"],
        "finance_quote": result["finance_quote"]
    }


# ==================================================
# 7. FINALIZE WORKFLOW
# ==================================================

def finalize_intake(
    state: CustomerIntakeState
) -> dict:

    if state["finance_quote"]:

        status = "quotation_generated"

    elif state["sales_opportunity"]:

        status = "opportunity_created"

    else:

        status = "needs_follow_up"

    print("\n==========================================")
    print(f"[Workflow] Final status: {status}")
    print("==========================================")

    return {
        "workflow_status": status
    }


# ==================================================
# 8. BUILD LANGGRAPH WORKFLOW
# ==================================================

workflow = StateGraph(CustomerIntakeState)


# Register workflow nodes

workflow.add_node(
    "customer_service",
    analyse_customer_request
)

workflow.add_node(
    "customer_simulator",
    simulate_customer_response
)

workflow.add_node(
    "sales_agent",
    create_sales_opportunity
)

workflow.add_node(
    "finance_agent",
    create_financial_quote
)

workflow.add_node(
    "finalize",
    finalize_intake
)


# Define entry point

workflow.add_edge(
    START,
    "customer_service"
)


# Define conditional routing after Customer Service

workflow.add_conditional_edges(
    "customer_service",
    route_after_analysis,
    {
        "clarify": "customer_simulator",
        "sales": "sales_agent"
    }
)


# Define clarification loop

workflow.add_edge(
    "customer_simulator",
    "customer_service"
)


# Define commercial workflow

workflow.add_edge(
    "sales_agent",
    "finance_agent"
)

workflow.add_edge(
    "finance_agent",
    "finalize"
)


# Define exit point

workflow.add_edge(
    "finalize",
    END
)


# Compile workflow

customer_intake_app = workflow.compile()


# ==================================================
# 9. PUBLIC WORKFLOW EXECUTION FUNCTION
# ==================================================

def run_customer_intake(
    customer_message: str,
    customer_profile: dict
) -> dict:

    initial_state = {

        "customer_message": customer_message,

        "conversation": customer_message,

        "customer_request": {},

        "customer_profile": customer_profile,

        "clarification_round": 0,

        "simulated_responses": [],

        "sales_opportunity": {},

        "effort_estimate": {},

        "finance_quote": {},

        "workflow_status": "processing"
    }

    print("\n==========================================")
    print("       AI WORKFORCE - WORKFLOW START")
    print("==========================================")

    result = customer_intake_app.invoke(
        initial_state
    )

    print("\n==========================================")
    print("       AI WORKFORCE - WORKFLOW END")
    print("==========================================")

    return result


