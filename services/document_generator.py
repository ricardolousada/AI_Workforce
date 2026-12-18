
from pathlib import Path
from datetime import datetime
from xml.sax.saxutils import escape

from docx import Document
from docx.shared import Inches, Pt, RGBColor

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)


BASE_DIR = Path(__file__).resolve().parents[1]
OUTPUT_DIR = BASE_DIR / "generated_quotations"


def format_currency(value):
    return f"€{float(value):,.2f}"


def generate_quotation_documents(
    customer_name: str,
    sales_opportunity: dict,
    finance_quote: dict,
    approval_record: dict
):
    """
    Generate an editable Word quotation and a PDF quotation.
    Only call this function after validating human approval.
    """

    if not approval_record:
        raise ValueError("Approval record not found.")

    if approval_record.get("decision") != "approved":
        raise ValueError("Quotation must be approved before document generation.")

    approval_id = approval_record.get("id")

    if not approval_id:
        raise ValueError("Approval ID is missing.")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    date_text = datetime.now().strftime("%d/%m/%Y")

    quotation_number = (
        f"Q-{datetime.now().strftime('%Y%m%d')}-{approval_id[:8].upper()}"
    )

    safe_customer = "".join(
        character if character.isalnum() or character in "-_" else "_"
        for character in customer_name
    ).strip("_")

    docx_path = OUTPUT_DIR / f"{quotation_number}_{safe_customer}.docx"
    pdf_path = OUTPUT_DIR / f"{quotation_number}_{safe_customer}.pdf"

    # --------------------------------------------------
    # 1. WORD DOCUMENT
    # --------------------------------------------------

    document = Document()

    section = document.sections[0]
    section.top_margin = Inches(0.65)
    section.bottom_margin = Inches(0.65)
    section.left_margin = Inches(0.75)
    section.right_margin = Inches(0.75)

    styles = document.styles

    styles["Normal"].font.name = "Arial"
    styles["Normal"].font.size = Pt(10)
    styles["Normal"].font.color.rgb = RGBColor(55, 65, 81)

    styles["Title"].font.name = "Arial"
    styles["Title"].font.size = Pt(25)
    styles["Title"].font.bold = True
    styles["Title"].font.color.rgb = RGBColor(20, 43, 74)

    for heading_name in ["Heading 1", "Heading 2"]:
        styles[heading_name].font.name = "Arial"
        styles[heading_name].font.color.rgb = RGBColor(20, 43, 74)

    document.add_heading("AI WORKFORCE", 0)

    document.add_paragraph("Commercial Quotation")

    document.add_paragraph(f"Quotation Number: {quotation_number}")
    document.add_paragraph(f"Date: {date_text}")
    document.add_paragraph(f"Customer: {customer_name}")

    document.add_heading("1. Executive Summary", level=1)

    document.add_paragraph(
        sales_opportunity.get(
            "opportunity_summary",
            "Commercial opportunity summary not provided."
        )
    )

    document.add_heading("2. Recommended Services", level=1)

    for service in sales_opportunity.get("recommended_services", []):
        document.add_paragraph(service, style="List Bullet")

    document.add_heading("3. Business Value", level=1)

    document.add_paragraph(
        sales_opportunity.get("value_proposition", "Not specified.")
    )

    document.add_heading("4. Financial Proposal", level=1)

    document.add_paragraph(
        finance_quote.get("implementation_summary", "")
    )

    table = document.add_table(rows=1, cols=4)
    table.style = "Light Shading Accent 1"

    headers = ["Role", "Hours", "Hourly Rate", "Estimated Cost"]

    for cell, header in zip(table.rows[0].cells, headers):
        cell.text = header

    for item in finance_quote.get("line_items", []):
        cells = table.add_row().cells

        cells[0].text = str(item.get("role", ""))
        cells[1].text = str(item.get("hours", 0))
        cells[2].text = format_currency(item.get("hourly_rate", 0))
        cells[3].text = format_currency(item.get("estimated_cost", 0))

    document.add_paragraph("")

    document.add_paragraph(
        f"Total Delivery Cost: "
        f"{format_currency(finance_quote.get('total_delivery_cost', 0))}"
    )

    document.add_paragraph(
        f"Target Margin: "
        f"{finance_quote.get('target_margin_percent', 0):.2f}%"
    )

    document.add_paragraph(
        f"Proposed Price Excl. VAT: "
        f"{format_currency(finance_quote.get('proposed_price_ex_vat', 0))}"
    )

    document.add_paragraph(
        f"VAT ({finance_quote.get('vat_rate_percent', 0):.2f}%): "
        f"{format_currency(finance_quote.get('vat_amount', 0))}"
    )

    total_paragraph = document.add_paragraph()
    total_run = total_paragraph.add_run(
        f"TOTAL PRICE INCL. VAT: "
        f"{format_currency(finance_quote.get('proposed_price_inc_vat', 0))}"
    )
    total_run.bold = True
    total_run.font.size = Pt(14)
    total_run.font.color.rgb = RGBColor(40, 120, 208)

    document.add_heading("5. Assumptions", level=1)

    for assumption in finance_quote.get("assumptions", []):
        document.add_paragraph(assumption, style="List Bullet")

    document.add_heading("6. Exclusions", level=1)

    for exclusion in finance_quote.get("exclusions", []):
        document.add_paragraph(exclusion, style="List Bullet")

    document.add_heading("7. Approval Record", level=1)

    document.add_paragraph("Status: APPROVED")
    document.add_paragraph(
        f"Reviewer: {approval_record.get('reviewer', 'Not specified')}"
    )
    document.add_paragraph(
        f"Approval Date: {approval_record.get('created_at', 'Not specified')}"
    )

    if approval_record.get("comments"):
        document.add_paragraph(
            f"Reviewer Comments: {approval_record['comments']}"
        )

    document.add_paragraph("")
    document.add_paragraph(
        "This quotation is a preliminary commercial proposal. "
        "Final commercial conditions, scope and applicable VAT treatment "
        "must be confirmed before contractual acceptance."
    )

    document.save(docx_path)

    # --------------------------------------------------
    # 2. PDF DOCUMENT
    # --------------------------------------------------

    pdf = SimpleDocTemplate(
        str(pdf_path),
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm
    )

    sample_styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "CustomTitle",
        parent=sample_styles["Title"],
        textColor=colors.HexColor("#142B4A"),
        alignment=TA_CENTER,
        fontSize=23,
        spaceAfter=12
    )

    heading_style = ParagraphStyle(
        "CustomHeading",
        parent=sample_styles["Heading2"],
        textColor=colors.HexColor("#142B4A"),
        spaceBefore=12,
        spaceAfter=7
    )

    body_style = sample_styles["BodyText"]

    story = []

    def add_paragraph(text, style=body_style):
        story.append(
            Paragraph(escape(str(text)), style)
        )
        story.append(Spacer(1, 5))

    story.append(Paragraph("AI WORKFORCE", title_style))
    story.append(Paragraph("Commercial Quotation", heading_style))

    add_paragraph(f"Quotation Number: {quotation_number}")
    add_paragraph(f"Date: {date_text}")
    add_paragraph(f"Customer: {customer_name}")

    story.append(Paragraph("1. Executive Summary", heading_style))

    add_paragraph(
        sales_opportunity.get("opportunity_summary", "Not provided.")
    )

    story.append(Paragraph("2. Recommended Services", heading_style))

    for service in sales_opportunity.get("recommended_services", []):
        add_paragraph(f"• {service}")

    story.append(Paragraph("3. Business Value", heading_style))

    add_paragraph(
        sales_opportunity.get("value_proposition", "Not provided.")
    )

    story.append(Paragraph("4. Financial Proposal", heading_style))

    add_paragraph(
        finance_quote.get("implementation_summary", "")
    )

    pdf_data = [
        ["Role", "Hours", "Hourly Rate", "Estimated Cost"]
    ]

    for item in finance_quote.get("line_items", []):
        pdf_data.append([
            str(item.get("role", "")),
            str(item.get("hours", 0)),
            format_currency(item.get("hourly_rate", 0)),
            format_currency(item.get("estimated_cost", 0))
        ])

    financial_table = Table(
        pdf_data,
        colWidths=[55 * mm, 20 * mm, 35 * mm, 40 * mm],
        repeatRows=1
    )

    financial_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#142B4A")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D1D5DB")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
            colors.white,
            colors.HexColor("#F5F7FA")
        ]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("PADDING", (0, 0), (-1, -1), 7)
    ]))

    story.append(financial_table)
    story.append(Spacer(1, 12))

    story.append(Paragraph("Financial Summary", heading_style))

    add_paragraph(
        f"Total Delivery Cost: "
        f"{format_currency(finance_quote.get('total_delivery_cost', 0))}"
    )

    add_paragraph(
        f"Target Margin: "
        f"{finance_quote.get('target_margin_percent', 0):.2f}%"
    )

    add_paragraph(
        f"Price Excl. VAT: "
        f"{format_currency(finance_quote.get('proposed_price_ex_vat', 0))}"
    )

    add_paragraph(
        f"VAT: {format_currency(finance_quote.get('vat_amount', 0))}"
    )

    total_style = ParagraphStyle(
        "TotalPrice",
        parent=body_style,
        textColor=colors.HexColor("#2878D0"),
        fontSize=14,
        leading=18
    )

    add_paragraph(
        f"TOTAL PRICE INCL. VAT: "
        f"{format_currency(finance_quote.get('proposed_price_inc_vat', 0))}",
        total_style
    )

    story.append(Paragraph("5. Assumptions", heading_style))

    for assumption in finance_quote.get("assumptions", []):
        add_paragraph(f"• {assumption}")

    story.append(Paragraph("6. Exclusions", heading_style))

    for exclusion in finance_quote.get("exclusions", []):
        add_paragraph(f"• {exclusion}")

    story.append(Paragraph("7. Approval Record", heading_style))

    add_paragraph("Status: APPROVED")
    add_paragraph(
        f"Reviewer: {approval_record.get('reviewer', 'Not specified')}"
    )
    add_paragraph(
        f"Approval Date: {approval_record.get('created_at', 'Not specified')}"
    )

    if approval_record.get("comments"):
        add_paragraph(
            f"Reviewer Comments: {approval_record['comments']}"
        )

    add_paragraph(
        "This quotation is a preliminary commercial proposal. "
        "Final commercial conditions, scope and applicable VAT treatment "
        "must be confirmed before contractual acceptance."
    )

    pdf.build(story)

    return {
        "quotation_number": quotation_number,
        "docx_path": str(docx_path),
        "pdf_path": str(pdf_path)
    }
