
from pydantic import BaseModel, Field
from typing import Optional


class CustomerRequest(BaseModel):

    customer_type: str = Field(
        description="Type of customer, such as SME or Enterprise"
    )

    company_name: Optional[str] = Field(
        default=None,
        description="Customer company name"
    )

    employees: Optional[int] = Field(
        default=None,
        description="Number of employees"
    )

    business_need: str = Field(
        description="Main business need identified"
    )

    service_category: str = Field(
        description="Relevant business service category"
    )

    next_action: str = Field(
        description="Recommended next business action"
    )

    missing_information: list[str] = Field(
        default_factory=list,
        description="Information still required from the customer"
    )
