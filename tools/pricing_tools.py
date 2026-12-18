
from schemas.finance_schema import (
    EffortEstimate,
    FinanceQuote,
    QuoteLineItem
)


# ==================================================
# CONFIGURABLE PRICING MODEL
# ==================================================

HOURLY_RATES = {
    "Project Manager": 75.00,
    "Business Analyst": 70.00,
    "AI Consultant": 90.00,
    "AI Engineer": 85.00,
    "QA Engineer": 65.00
}


TARGET_MARGIN_PERCENT = 35.0

VAT_RATE_PERCENT = 23.0


# ==================================================
# QUOTATION CALCULATION
# ==================================================

def calculate_quote(
    effort_estimate: EffortEstimate,
    target_margin_percent: float = TARGET_MARGIN_PERCENT,
    vat_rate_percent: float = VAT_RATE_PERCENT
) -> FinanceQuote:

    if not 0 <= target_margin_percent < 100:
        raise ValueError(
            "Target margin must be between 0 and 100."
        )

    if not 0 <= vat_rate_percent <= 100:
        raise ValueError(
            "VAT rate must be between 0 and 100."
        )

    line_items = []

    total_delivery_cost = 0.0

    # Calculate cost for each professional role

    for effort in effort_estimate.role_efforts:

        hourly_rate = HOURLY_RATES[effort.role]

        estimated_cost = effort.hours * hourly_rate

        total_delivery_cost += estimated_cost

        line_items.append(
            QuoteLineItem(
                role=effort.role,
                hours=effort.hours,
                hourly_rate=hourly_rate,
                estimated_cost=round(estimated_cost, 2)
            )
        )

    # Calculate selling price using gross margin.
    # Margin = (Selling Price - Cost) / Selling Price

    proposed_price_ex_vat = (
        total_delivery_cost /
        (1 - target_margin_percent / 100)
    )

    vat_amount = (
        proposed_price_ex_vat *
        vat_rate_percent / 100
    )

    proposed_price_inc_vat = (
        proposed_price_ex_vat + vat_amount
    )

    return FinanceQuote(

        implementation_summary=(
            effort_estimate.implementation_summary
        ),

        line_items=line_items,

        total_delivery_cost=round(
            total_delivery_cost, 2
        ),

        target_margin_percent=target_margin_percent,

        proposed_price_ex_vat=round(
            proposed_price_ex_vat, 2
        ),

        vat_rate_percent=vat_rate_percent,

        vat_amount=round(vat_amount, 2),

        proposed_price_inc_vat=round(
            proposed_price_inc_vat, 2
        ),

        assumptions=effort_estimate.assumptions,

        exclusions=[
            "Third-party software licensing",
            "External infrastructure costs",
            "Additional integrations not included in the agreed scope"
        ],

        pricing_note=(
            "Preliminary estimate based on illustrative hourly rates. "
            "Final pricing requires validation of scope, effort "
            "and commercial conditions."
        )
    )
