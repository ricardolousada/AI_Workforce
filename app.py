
import streamlit as st

from database.db import init_db, get_dashboard_metrics
from workflows.customer_intake_workflow import run_customer_intake
from services.approval_ui import render_approval_panel
from services.ui_theme import apply_theme, show_status
from pathlib import Path
from services.document_generator import generate_quotation_documents
from services.approval_service import get_latest_approval


# --------------------------------------------------
# 1. APPLICATION CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Workforce",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialise database and apply visual theme
init_db()
apply_theme()


# --------------------------------------------------
# 2. SESSION STATE INITIALISATION
# --------------------------------------------------

default_values = {
    "workflow_result": None,
    "sales_opportunity": {},
    "finance_quote": {},
    "approval_customer_name": "Unknown Customer",
    "approval_decision": None,
    "approval_id": None,
    "generated_documents": None
}

for key, value in default_values.items():
    if key not in st.session_state:
        st.session_state[key] = value


# --------------------------------------------------
# 3. SIDEBAR NAVIGATION
# --------------------------------------------------

with st.sidebar:

    st.title("🤖 AI Workforce")

    st.caption("Autonomous Business Operations Platform")

    st.divider()

    page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "AI Workforce",
            "Task Manager",
            "CRM",
            "Quotations",
            "Human Approval",
            "Settings"
        ]
    )

    st.divider()

    st.caption("AI Workforce Platform")
    st.caption("MVP Version 1.0")


# --------------------------------------------------
# 4. DASHBOARD
# --------------------------------------------------

if page == "Dashboard":

    st.title("Business Overview")

    st.caption(
        "Monitor your AI workforce and business operations."
    )

    metrics = get_dashboard_metrics()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Customers",
        metrics["customers"]
    )

    col2.metric(
        "Total Tasks",
        metrics["tasks"]
    )

    col3.metric(
        "Quotations",
        metrics["quotations"]
    )

    col4.metric(
        "Pending Tasks",
        metrics["pending_tasks"]
    )

    st.divider()

    st.subheader("AI Workforce Activity")

    workflow_result = st.session_state.workflow_result

    if workflow_result:

        st.success("Latest workflow execution completed.")

        status = workflow_result.get(
            "workflow_status",
            "processing"
        )

        show_status(status)

        customer_request = workflow_result.get(
            "customer_request",
            {}
        )

        st.markdown("### Latest Customer Request")

        st.write(
            customer_request.get(
                "business_need",
                "No business need available."
            )
        )

        st.markdown("### Workflow Progress")

        st.write("Customer Service Agent")
        show_status("completed")

        st.write("Sales Agent")
        show_status(
            "completed"
            if workflow_result.get("sales_opportunity")
            else "pending"
        )

        st.write("Finance Agent")
        show_status(
            "completed"
            if workflow_result.get("finance_quote")
            else "pending"
        )

        st.write("Human Approval")
        show_status(
            st.session_state.approval_decision or "pending"
        )

    else:

        st.info(
            "No workflow executions yet. "
            "Go to AI Workforce to start your first business workflow."
        )


# --------------------------------------------------
# 5. AI WORKFORCE
# --------------------------------------------------

elif page == "AI Workforce":

    st.title("AI Workforce")

    st.caption(
        "Submit a customer request and let your AI agents "
        "qualify, analyse and prepare a commercial quotation."
    )

    st.divider()

    st.subheader("New Customer Request")

    with st.form("customer_request_form"):

        st.markdown("### Customer Information")

        company_name = st.text_input(
            "Company Name",
            value="XYZ Manufacturing"
        )

        employees = st.number_input(
            "Number of Employees",
            min_value=1,
            max_value=100000,
            value=120
        )

        monthly_applications = st.number_input(
            "Monthly Applications",
            min_value=0,
            value=200
        )

        st.markdown("### Business Requirements")

        customer_message = st.text_area(
            "Customer Request",
            value=(
                "XYZ Manufacturing is looking for a solution "
                "to automate its recruitment process. "
                "The HR team currently manages applications "
                "using Excel and email and wants to reduce "
                "the time spent screening CVs and coordinating interviews."
            ),
            height=130
        )

        current_process = st.text_area(
            "Current Business Process",
            value=(
                "We currently manage applications using Excel "
                "and email. HR manually reviews every CV."
            )
        )

        recruitment_system = st.text_input(
            "Current Recruitment System",
            value="We don't currently have a dedicated ATS."
        )

        desired_integrations = st.text_input(
            "Desired Integrations",
            value=(
                "We use Microsoft 365 and would like "
                "the solution to integrate with it."
            )
        )

        main_challenge = st.text_area(
            "Main Business Challenge",
            value=(
                "The HR team spends too much time screening "
                "CVs and coordinating interviews."
            )
        )

        submitted = st.form_submit_button(
            "🚀 Start AI Workforce",
            use_container_width=True
        )

    if submitted:

        if not company_name.strip():
            st.error("Please provide a company name.")

        elif not customer_message.strip():
            st.error("Please provide a customer request.")

        else:

            customer_profile = {
                "company_name": company_name,
                "employees": employees,
                "monthly_applications": monthly_applications,
                "current_recruitment_process": current_process,
                "recruitment_system": recruitment_system,
                "desired_integrations": desired_integrations,
                "main_challenge": main_challenge
            }

            # Reset previous workflow and approval data
            st.session_state.workflow_result = None
            st.session_state.sales_opportunity = {}
            st.session_state.finance_quote = {}
            st.session_state.approval_decision = None
            st.session_state.approval_id = None
            st.session_state.approval_customer_name = company_name
            st.session_state.generated_documents = None

            try:

                with st.spinner(
                    "AI Workforce is processing the customer request..."
                ):

                    result = run_customer_intake(
                        customer_message=customer_message,
                        customer_profile=customer_profile
                    )

                st.session_state.workflow_result = result

                st.session_state.sales_opportunity = (
                    result.get("sales_opportunity", {})
                )

                st.session_state.finance_quote = (
                    result.get("finance_quote", {})
                )

                st.success(
                    "AI Workforce workflow completed successfully!"
                )

                st.rerun()

            except Exception as error:

                st.error(
                    f"An error occurred during workflow execution: {error}"
                )

    # Display latest workflow results
    workflow_result = st.session_state.workflow_result

    if workflow_result:

        st.divider()

        st.subheader("Latest Workflow Results")

        customer_request = workflow_result.get(
            "customer_request",
            {}
        )

        with st.expander("Customer Service Agent", expanded=True):

            st.write(
                "**Business Need:**",
                customer_request.get("business_need", "N/A")
            )

            st.write(
                "**Service Category:**",
                customer_request.get("service_category", "N/A")
            )

            st.write(
                "**Next Action:**",
                customer_request.get("next_action", "N/A")
            )

            missing_information = customer_request.get(
                "missing_information",
                []
            )

            if missing_information:
                st.warning("Information still required:")
                for item in missing_information:
                    st.write(f"- {item}")
            else:
                st.success("Customer information successfully qualified.")

        with st.expander("Sales Agent"):

            opportunity = st.session_state.sales_opportunity

            st.write(
                opportunity.get(
                    "opportunity_summary",
                    "No opportunity summary available."
                )
            )

            st.markdown("**Recommended Services**")

            for service in opportunity.get(
                "recommended_services",
                []
            ):
                st.write(f"- {service}")

            st.markdown("**Value Proposition**")

            st.write(
                opportunity.get("value_proposition", "N/A")
            )

        with st.expander("Finance Agent"):

            quote = st.session_state.finance_quote

            if quote:

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Delivery Cost",
                    f"€{quote.get('total_delivery_cost', 0):,.2f}"
                )

                col2.metric(
                    "Price Excl. VAT",
                    f"€{quote.get('proposed_price_ex_vat', 0):,.2f}"
                )

                col3.metric(
                    "Price Incl. VAT",
                    f"€{quote.get('proposed_price_inc_vat', 0):,.2f}"
                )

        st.info(
            "Next step: review the quotation in the Human Approval section."
        )


# --------------------------------------------------
# 6. HUMAN APPROVAL
# --------------------------------------------------

elif page == "Human Approval":

    st.title("Human Approval")

    st.caption(
        "Review the commercial opportunity and financial quotation "
        "before authorising document generation."
    )

    sales_opportunity = st.session_state.sales_opportunity

    finance_quote = st.session_state.finance_quote

    if sales_opportunity and finance_quote:

        render_approval_panel(
            sales_opportunity=sales_opportunity,
            finance_quote=finance_quote
        )

    else:

        st.warning(
            "There is no quotation awaiting approval. "
            "Please execute a workflow in the AI Workforce section first."
        )


# --------------------------------------------------
# 7. QUOTATIONS
# --------------------------------------------------


# --------------------------------------------------
# 7. QUOTATIONS
# --------------------------------------------------

elif page == "Quotations":

    st.title("Quotations")

    st.caption(
        "Review and generate customer-ready commercial quotations."
    )

    quote = st.session_state.finance_quote

    if quote:

        st.subheader("Latest Quotation")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Delivery Cost",
            f"€{quote.get('total_delivery_cost', 0):,.2f}"
        )

        col2.metric(
            "Price Excl. VAT",
            f"€{quote.get('proposed_price_ex_vat', 0):,.2f}"
        )

        col3.metric(
            "Price Incl. VAT",
            f"€{quote.get('proposed_price_inc_vat', 0):,.2f}"
        )

        st.divider()

        decision = st.session_state.approval_decision

        st.markdown("### Approval Status")
        show_status(decision or "draft")

        if decision == "approved":

            st.success("Quotation approved.")

            st.markdown("### Document Generation")

            st.write(
                "You can now generate the official Word and PDF "
                "versions of this quotation."
            )

            if st.button(
                "Generate Word and PDF Quotation",
                type="primary",
                use_container_width=True
            ):

                approval_record = get_latest_approval(
                    st.session_state.approval_customer_name
                )

                # Validate that the latest approval belongs
                # to the current approved quotation session.
                if (
                    not approval_record
                    or approval_record.get("decision") != "approved"
                    or approval_record.get("id") != st.session_state.approval_id
                ):

                    st.error(
                        "Approval validation failed. "
                        "Please review and approve the quotation again."
                    )

                else:

                    try:

                        with st.spinner(
                            "Generating Word and PDF documents..."
                        ):

                            documents = generate_quotation_documents(
                                customer_name=(
                                    st.session_state.approval_customer_name
                                ),
                                sales_opportunity=(
                                    st.session_state.sales_opportunity
                                ),
                                finance_quote=quote,
                                approval_record=approval_record
                            )

                        st.session_state.generated_documents = documents

                        st.success(
                            "Quotation documents generated successfully!"
                        )

                    except Exception as error:

                        st.error(
                            f"Document generation failed: {error}"
                        )

            # Display download options
            documents = st.session_state.generated_documents

            if documents:

                st.divider()

                st.subheader("Generated Documents")

                st.write(
                    f"Quotation Reference: "
                    f"**{documents['quotation_number']}**"
                )

                docx_path = Path(documents["docx_path"])
                pdf_path = Path(documents["pdf_path"])

                col1, col2 = st.columns(2)

                with col1:

                    st.download_button(
                        label="Download Word Document",
                        data=docx_path.read_bytes(),
                        file_name=docx_path.name,
                        mime=(
                            "application/vnd.openxmlformats-officedocument."
                            "wordprocessingml.document"
                        ),
                        use_container_width=True
                    )

                with col2:

                    st.download_button(
                        label="Download PDF Document",
                        data=pdf_path.read_bytes(),
                        file_name=pdf_path.name,
                        mime="application/pdf",
                        use_container_width=True
                    )

        elif decision == "rejected":

            st.error(
                "This quotation was rejected. "
                "Document generation is not authorised."
            )

        else:

            st.warning(
                "Human approval is required before generating documents."
            )

        st.divider()

        st.markdown("### Financial Breakdown")

        line_items = quote.get("line_items", [])

        if line_items:

            st.dataframe(
                line_items,
                use_container_width=True,
                hide_index=True
            )

        st.markdown("### Assumptions")

        for assumption in quote.get("assumptions", []):
            st.write(f"- {assumption}")

        st.markdown("### Exclusions")

        for exclusion in quote.get("exclusions", []):
            st.write(f"- {exclusion}")

    else:

        st.info(
            "No quotations available yet. "
            "Run the AI Workforce workflow to generate a quotation."
        )



# --------------------------------------------------
# 8. TASK MANAGER
# --------------------------------------------------

elif page == "Task Manager":

    st.title("Task Manager")

    st.caption(
        "Monitor tasks assigned to your AI workforce."
    )

    st.info(
        "The Task Manager module will be implemented in a future milestone."
    )


# --------------------------------------------------
# 9. CRM
# --------------------------------------------------

elif page == "CRM":

    st.title("Customer Relationship Management")

    st.caption(
        "Manage customer information and commercial opportunities."
    )

    st.info(
        "The CRM module will be implemented in a future milestone."
    )


# --------------------------------------------------
# 10. SETTINGS
# --------------------------------------------------

elif page == "Settings":

    st.title("Settings")

    st.caption(
        "Configure your AI Workforce platform."
    )

    st.markdown("### Platform Configuration")

    st.write("**Platform:** AI Workforce")

    st.write("**Version:** 1.0")

    st.write("**Framework:** Streamlit + LangGraph")

    st.write("**AI Provider:** OpenRouter")

    st.write("**Database:** SQLite")

    st.divider()

    st.markdown("### Colour Theme")

    st.write("Primary: Navy Blue (#142B4A)")

    st.write("Accent: Blue (#2878D0)")

    st.write("Success: Green (#16A36A)")

    st.write("Warning: Amber (#E5A000)")

    st.write("Error: Red (#D94848)")
