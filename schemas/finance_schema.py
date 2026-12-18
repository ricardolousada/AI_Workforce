
from typing import Literal

from pydantic import BaseModel, Field


RoleName = Literal[
    "Project Manager",
    "Business Analyst",
    "AI Consultant",
    "AI Engineer",
    "QA Engineer"
]


class RoleEffort(BaseModel):
    role: RoleName

    hours: float = Field(
        gt=0,
        le=1000,
        description="Estimated delivery hours"
    )

    rationale: str = Field(
        description="Reason for the estimated effort"
    )


class EffortEstimate(BaseModel):

    implementation_summary: str

    role_efforts: list[RoleEffort] = Field(
        min_length=1
    )

    risks: list[str] = Field(
        default_factory=list
    )

    assumptions: list[str] = Field(
        default_factory=list
    )


class QuoteLineItem(BaseModel):

    role: str
    hours: float
    hourly_rate: float
    estimated_cost: float


class FinanceQuote(BaseModel):

    implementation_summary: str

    line_items: list[QuoteLineItem]

    total_delivery_cost: float

    target_margin_percent: float

    proposed_price_ex_vat: float

    vat_rate_percent: float

    vat_amount: float

    proposed_price_inc_vat: float

    assumptions: list[str]

    exclusions: list[str]

    pricing_note: str
