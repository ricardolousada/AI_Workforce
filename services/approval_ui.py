
import streamlit as st

from services.approval_service import save_approval


def render_approval_panel(
    sales_opportunity: dict,
    finance_quote: dict
):

    st.header("Human Approval")

    st.write(
        "Review the commercial opportunity and "
        "preliminary quotation before authorising "
        "document generation."
    )

    # Customer information
    st.subheader("Commercial Opportunity")

    st.write(
        sales_opportunity.get(
            "opportunity_summary",
            "No opportunity summary available."
        )
    )

    st.markdown("**Recommended services**")

    for service in sales_opportunity.get(
        "recommended_services", []
    ):
        st.write(f"- {service}")

    st.markdown("**Customer pain points**")

    for pain_point in sales_opportunity.get(
        "customer_pain_points", []
    ):
        st.write(f"- {pain_point}")

    # Financial information
    st.divider()

    st.subheader("Financial Review")

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Delivery Cost",
            f"€{finance_quote['total_delivery_cost']:,.2f}"
        )

        st.metric(
            "Target Margin",
            f"{finance_quote['target_margin_percent']}%"
        )

    with col2:
        st.metric(
            "Price Excluding VAT",
            f"€{finance_quote['proposed_price_ex_vat']:,.2f}"
        )

        st.metric(
            "Price Including VAT",
            f"€{finance_quote['proposed_price_inc_vat']:,.2f}"
        )

    # Cost breakdown
    st.markdown("**Delivery Cost Breakdown**")

    st.dataframe(
        finance_quote["line_items"],
        use_container_width=True,
        hide_index=True
    )

    # Assumptions
    with st.expander("Review assumptions and exclusions"):

        st.markdown("**Assumptions**")

        for item in finance_quote.get("assumptions", []):
            st.write(f"- {item}")

        st.markdown("**Exclusions**")

        for item in finance_quote.get("exclusions", []):
            st.write(f"- {item}")

    st.divider()

    # Approval form
    st.subheader("Approval Decision")

    reviewer = st.text_input(
        "Reviewer name",
        key="approval_reviewer"
    )

    comments = st.text_area(
        "Comments / approval conditions",
        key="approval_comments"
    )

    col1, col2 = st.columns(2)

    with col1:

        if st.button(
            "Approve Quotation",
            type="primary",
            use_container_width=True
        ):

            if not reviewer.strip():

                st.error("Please enter the reviewer name.")

            else:

                approval_id = save_approval(
                    customer_name=st.session_state.get(
                        "approval_customer_name",
                        "Unknown Customer"
                    ),
                    decision="approved",
                    reviewer=reviewer,
                    comments=comments
                )

                st.session_state["approval_decision"] = "approved"
                st.session_state["approval_id"] = approval_id

                st.success(
                    "Quotation approved. Document generation "
                    "is now authorised."
                )

    with col2:

        if st.button(
            "Reject Quotation",
            use_container_width=True
        ):

            if not reviewer.strip():

                st.error("Please enter the reviewer name.")

            elif not comments.strip():

                st.error("Please provide a reason for rejection.")

            else:

                approval_id = save_approval(
                    customer_name=st.session_state.get(
                        "approval_customer_name",
                        "Unknown Customer"
                    ),
                    decision="rejected",
                    reviewer=reviewer,
                    comments=comments
                )

                st.session_state["approval_decision"] = "rejected"
                st.session_state["approval_id"] = approval_id

                st.warning(
                    "Quotation rejected. It must be revised "
                    "before document generation."
                )

    # Display current decision
    decision = st.session_state.get("approval_decision")

    if decision == "approved":

        st.success("Status: APPROVED")

    elif decision == "rejected":

        st.error("Status: REJECTED")

    else:

        st.info("Status: PENDING HUMAN APPROVAL")
