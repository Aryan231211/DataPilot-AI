
from pathlib import Path
from xml.sax.saxutils import escape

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
    TableStyle,
    KeepTogether,
)


def generate_pdf_report(report: dict, output_path: str) -> str:
    """Generate a professional PDF from a DataPilot AI analysis report."""

    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="ReportTitle",
        parent=styles["Title"],
        fontSize=20,
        leading=25,
        textColor=colors.HexColor("#17365D"),
        alignment=TA_CENTER,
        spaceAfter=8,
    ))

    styles.add(ParagraphStyle(
        name="SectionHeading",
        parent=styles["Heading2"],
        fontSize=13,
        leading=17,
        textColor=colors.HexColor("#17365D"),
        spaceBefore=12,
        spaceAfter=7,
    ))

    styles.add(ParagraphStyle(
        name="ReportBody",
        parent=styles["BodyText"],
        fontSize=9,
        leading=13,
        spaceAfter=5,
    ))

    styles.add(ParagraphStyle(
        name="SmallText",
        parent=styles["BodyText"],
        fontSize=8,
        leading=11,
    ))

    def safe_text(value):
        """Escape dynamic text before placing it in a ReportLab paragraph."""
        if value is None:
            return "N/A"
        return escape(str(value))

    def paragraph(value, style="ReportBody"):
        return Paragraph(safe_text(value), styles[style])

    def make_table(headers, rows):
        """Create a styled table with wrapped cell content."""
        data = [
            [paragraph(header, "SmallText") for header in headers]
        ]

        for row in rows:
            data.append([
                paragraph(value, "SmallText") for value in row
            ])

        table = Table(data, repeatRows=1, hAlign="LEFT")

        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D6DCE5")),
            ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F5F7FA")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]))

        return table

    story = []

    # 1. Branding and title
    story.append(paragraph("DATAPILOT AI", "ReportTitle"))
    story.append(paragraph(
        report.get("report_title", "Dataset Analysis Report"),
        "ReportBody",
    ))
    story.append(paragraph(
        f"Generated: {report.get('generated_at', 'N/A')}",
        "SmallText",
    ))
    story.append(Spacer(1, 8 * mm))

    # 2. Executive summary
    story.append(paragraph("1. Executive Summary", "SectionHeading"))
    story.append(paragraph(
        report.get("executive_summary", "No summary available.")
    ))

    # 3. Dataset overview
    overview = report.get("dataset_overview", {})
    story.append(paragraph("2. Dataset Overview", "SectionHeading"))

    overview_rows = [
        ["Rows", overview.get("rows", "N/A")],
        ["Columns", overview.get("columns", "N/A")],
        ["Numerical columns", overview.get("numerical_columns", "N/A")],
        ["Categorical columns", overview.get("categorical_columns", "N/A")],
    ]

    story.append(make_table(["Metric", "Value"], overview_rows))

    # 4. Data quality
    quality = report.get("data_quality", {})
    story.append(paragraph("3. Data Quality Findings", "SectionHeading"))

    quality_rows = [
        ["Overall status", quality.get("status", "N/A")],
        ["Quality score", f"{quality.get('quality_score', 'N/A')} / 100"],
        ["Missing cells", quality.get("missing_cells", "N/A")],
        ["Missing percentage", f"{quality.get('missing_percentage', 0)}%"],
        ["Duplicate rows", quality.get("duplicate_rows", "N/A")],
        ["Warning count", quality.get("warning_count", "N/A")],
    ]

    story.append(make_table(["Metric", "Value"], quality_rows))
    score_breakdown = quality.get("score_breakdown", {})

    if score_breakdown:
        story.append(Spacer(1, 4 * mm))
        story.append(paragraph("Quality Score Breakdown", "ReportBody"))

        breakdown_rows = [
            [name.replace("_", " ").title(), penalty]
            for name, penalty in score_breakdown.items()
        ]

        story.append(make_table(
            ["Quality Factor", "Penalty Points"],
            breakdown_rows,
        ))

    warnings = quality.get("warnings", [])

    if warnings:
        story.append(Spacer(1, 4 * mm))
        story.append(paragraph("Detected warnings", "ReportBody"))

        warning_rows = []

        for warning in warnings:
            if isinstance(warning, dict):
                warning_rows.append([
                    warning.get("severity", "N/A"),
                    warning.get("column", "N/A"),
                    warning.get("message", "N/A"),
                ])
            else:
                warning_rows.append(["N/A", "N/A", warning])

        story.append(make_table(
            ["Severity", "Column", "Finding"],
            warning_rows,
        ))
    else:
        story.append(paragraph("No data-quality warnings were reported."))

    # 5. Statistical analysis
    story.append(paragraph("4. Statistical Analysis", "SectionHeading"))

    numerical = report.get("numerical_findings", [])

    if numerical:
        numerical_rows = []

        for item in numerical:
            numerical_rows.append([
                item.get("column", "N/A"),
                item.get("mean", "N/A"),
                item.get("median", "N/A"),
                item.get("minimum", "N/A"),
                item.get("maximum", "N/A"),
                item.get("standard_deviation", "N/A"),
            ])

        story.append(paragraph("Numerical findings", "ReportBody"))
        story.append(make_table(
            ["Column", "Mean", "Median", "Minimum", "Maximum", "Std. Dev."],
            numerical_rows,
        ))
    else:
        story.append(paragraph("No numerical findings available."))

    categorical = report.get("categorical_findings", [])

    if categorical:
        story.append(Spacer(1, 4 * mm))
        story.append(paragraph("Categorical findings", "ReportBody"))

        for item in categorical:
            story.append(paragraph(
                f"{item.get('column', 'N/A')} — "
                f"Unique values: {item.get('unique_values', 'N/A')}"
            ))

            top_values = item.get("top_values", {})
            story.append(paragraph(f"Top values: {top_values}", "SmallText"))

    # Statistical insights
    insights = report.get("statistical_insights", [])

    story.append(Spacer(1, 4 * mm))
    story.append(paragraph("Statistical insights", "ReportBody"))

    if insights:
        for insight in insights:
            story.append(paragraph(f"• {insight}"))
    else:
        story.append(paragraph("No statistical insights were reported."))

    # 6. Recommendations
    story.append(paragraph("5. Recommendations", "SectionHeading"))

    recommendations = report.get("recommendations", [])

    if recommendations:
        for recommendation in recommendations:
            story.append(paragraph(f"• {recommendation}"))
    else:
        story.append(paragraph("No recommendations available."))

    # 7. Limitations
    story.append(paragraph("6. Limitations", "SectionHeading"))

    limitations = report.get("limitations", [])

    if limitations:
        for limitation in limitations:
            story.append(paragraph(f"• {limitation}"))
    else:
        story.append(paragraph("No limitations specified."))

    # Footer with page numbers
    def add_page_number(canvas, document):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.grey)
        canvas.drawString(
            20 * mm,
            12 * mm,
            "Generated by DataPilot AI",
        )
        canvas.drawRightString(
            A4[0] - 20 * mm,
            12 * mm,
            f"Page {document.page}",
        )
        canvas.restoreState()

    document = SimpleDocTemplate(
        str(output_file),
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=18 * mm,
        bottomMargin=22 * mm,
        title="DataPilot AI Dataset Analysis Report",
        author="DataPilot AI",
    )

    document.build(
        story,
        onFirstPage=add_page_number,
        onLaterPages=add_page_number,
    )

    return str(output_file)
