
from pydantic import BaseModel, Field


class SalesOpportunity(BaseModel):

    opportunity_summary: str = Field(
        description="Summary of the commercial opportunity"
    )

    customer_pain_points: list[str] = Field(
        description="Main business problems identified"
    )

    recommended_services: list[str] = Field(
        description="Services that could address the customer's needs"
    )

    value_proposition: str = Field(
        description="Business value expected from the proposed services"
    )

    assumptions: list[str] = Field(
        default_factory=list,
        description="Assumptions that require confirmation"
    )

    sales_next_step: str = Field(
        description="Recommended next commercial action"
    )
