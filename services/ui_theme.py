
import streamlit as st


def apply_theme():
    """Apply the global AI Workforce visual theme."""

    st.markdown(
        """
        <style>
        /* Main application */
        .stApp {
            background-color: #F5F7FA;
            color: #1F2937;
        }

        /* Sidebar */
        [data-testid="stSidebar"] {
            background-color: #142B4A;
        }

        [data-testid="stSidebar"] * {
            color: #FFFFFF !important;
        }

        [data-testid="stSidebar"] [data-testid="stRadio"] label {
            color: #FFFFFF !important;
        }

        /* Main headings */
        h1, h2, h3 {
            color: #142B4A !important;
        }

        /* Primary buttons */
        .stButton > button {
            background-color: #2878D0;
            color: white;
            border: none;
            border-radius: 8px;
            padding: 0.5rem 1rem;
            font-weight: 600;
        }

        .stButton > button:hover {
            background-color: #1D5FA8;
            color: white;
            border: none;
        }

        /* Metric cards */
        [data-testid="stMetric"] {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            padding: 16px;
            border-radius: 10px;
        }

        /* Input fields */
        .stTextInput input,
        .stTextArea textarea,
        .stNumberInput input {
            border-radius: 8px;
        }

        /* Dividers */
        hr {
            border-color: #E2E8F0;
        }

        /* Status indicators */
        .status-approved {
            background-color: #DCFCE7;
            color: #166534;
        }

        .status-pending {
            background-color: #FEF3C7;
            color: #92400E;
        }

        .status-rejected {
            background-color: #FEE2E2;
            color: #991B1B;
        }

        .status-progress {
            background-color: #DBEAFE;
            color: #1E40AF;
        }

        .status-draft {
            background-color: #E5E7EB;
            color: #374151;
        }

        .status-badge {
            display: inline-block;
            padding: 5px 12px;
            border-radius: 20px;
            font-size: 13px;
            font-weight: 600;
            margin: 4px 0;
        }
        </style>
        """,
        unsafe_allow_html=True
    )


def show_status(status: str):
    """Display a colour-coded status badge."""

    status_styles = {
        "approved": ("Approved", "status-approved"),
        "pending": ("Pending Approval", "status-pending"),
        "rejected": ("Rejected", "status-rejected"),
        "in_progress": ("In Progress", "status-progress"),
        "draft": ("Draft", "status-draft"),
        "completed": ("Completed", "status-approved"),
    }

    label, css_class = status_styles.get(
        status.lower(),
        (status.replace("_", " ").title(), "status-draft")
    )

    st.markdown(
        f'<span class="status-badge {css_class}">{label}</span>',
        unsafe_allow_html=True
    )
