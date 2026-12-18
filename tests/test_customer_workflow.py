
from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from agents.customer_service import customer_service_agent
from agents.customer_simulator import customer_simulator_agent
from agents.sales_agent import sales_agent
from agents.finance_agent import finance_agent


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
# 2. CUSTOMER SERVICE
# ==================================================

def analyse_customer_request(
    state: CustomerIntakeState
) -> dict:

    print("\n[Customer Service Agent] Analysing request...")

    result = customer_service_agent(
        state["conversation"]
    )

    return {
        "customer_request": result.model_dump()
    }


# ==================================================
# 3. CUSTOMER SIMULATOR
# ==================================================

def simulate_customer_response(
    state: CustomerIntakeState
) -> dict:

    print("\n[Customer Simulator] Preparing response...")

    response = customer_simulator_agent(
        original_request=state["customer_message"],
        missing_information=(
            state["customer_request"]["missing_information"]
        ),
        customer_profile=state["customer_profile"]
    )

    print(f"\n[Simulated Customer] {response}")

    return {
        "conversation": (
            state["conversation"]
            + "\n\nCustomer clarification: "
            + response
        ),
        "simulated_responses": (
            state["simulated_responses"] + [response]
        ),
        "clarification_round": (
            state["clarification_round"] + 1
        )
    }


# ==================================================
# 4. ROUTING
# ==================================================

def route_after_analysis(
    state: CustomerIntakeState
) -> str:

    missing_information = (
        state["customer_request"]["missing_information"]
    )

    clarification_round = state["clarification_round"]

    print("\n========== ROUTING ==========")
    print(f"Clarification round: {clarification_round}")
    print(f"Missing information: {missing_information}")

    if (
        missing_information
        and clarification_round < MAX_CLARIFICATION_ROUNDS
    ):

        print("[Workflow] Requesting clarification.")
        return "clarify"

    print("[Workflow] Sending opportunity to Sales.")
    return "sales"


# ==================================================
# 5. SALES AGENT
# ==================================================

def create_sales_opportunity(
    state: CustomerIntakeState
) -> dict:

    print("\n[Sales Agent] Creating opportunity...")

    opportunity = sales_agent(
        state["customer_request"]
    )

    print("[Sales Agent] Opportunity created.")

    return {
        "sales_opportunity": opportunity.model_dump()
    }


# ==================================================
# 6. FINANCE AGENT
# ==================================================

def create_financial_quote(
    state: CustomerIntakeState
) -> dict:

    print("\n[Finance Agent] Preparing quotation...")

    result = finance_agent(
        state["sales_opportunity"]
    )

    print("[Finance Agent] Quotation generated.")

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

    print(f"\n[Workflow] Final status: {status}")

    return {
        "workflow_status": status
    }


# ==================================================
# 8. BUILD LANGGRAPH WORKFLOW
# ==================================================

workflow = StateGraph(CustomerIntakeState)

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


# Entry point

workflow.add_edge(
    START,
    "customer_service"
)


# Customer clarification routing

workflow.add_conditional_edges(
    "customer_service",
    route_after_analysis,
    {
        "clarify": "customer_simulator",
        "sales": "sales_agent"
    }
)


# Clarification loop

workflow.add_edge(
    "customer_simulator",
    "customer_service"
)


# Commercial workflow

workflow.add_edge(
    "sales_agent",
    "finance_agent"
)

workflow.add_edge(
    "finance_agent",
    "finalize"
)

workflow.add_edge(
    "finalize",
    END
)


# Compile workflow

customer_intake_app = workflow.compile()


# ==================================================
# 9. EXECUTE WORKFLOW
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
