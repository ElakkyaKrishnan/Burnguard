import csv
import io
import os
from xml.sax.saxutils import escape
 
from matplotlib.figure import Figure
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (Image, Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle)
 
from api import queries
 
COLUMNS = ["rank", "component_id", "final_score", "isolation_forest", "autoencoder",
           "reason", "decision", "note", "decided_at"]
 
 
def make_csv():
    """The flagged components as CSV text (opens in Excel)."""
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=COLUMNS)
    writer.writeheader()
    for row in queries.report_rows():
        writer.writerow({n: "" if row[n] is None else row[n] for n in COLUMNS})
    return buffer.getvalue()
 

def top_chart(rows, count=3):
    """A picture of the temperature of the most suspicious components."""
    count = min(count, len(rows))
    fig = Figure(figsize=(7.2, 2.3))
    axes = fig.subplots(1, count, squeeze=False)[0]
    for ax, row in zip(axes, rows[:count]):
        readings = queries.get_readings(row["component_id"])
        ax.plot([r["minute"] for r in readings], [r["temperature"] for r in readings],
                linewidth=0.8, color="#e53935")
        ax.set_title(row["component_id"], fontsize=9)
        ax.set_xlabel("minutes", fontsize=7)
        ax.tick_params(labelsize=7)
    axes[0].set_ylabel("temperature", fontsize=7)
    fig.tight_layout()
    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", dpi=150)
    buffer.seek(0)
    return buffer
 
 
def table_style(header_rows=1):
    return TableStyle([
        ("BACKGROUND", (0, 0), (-1, header_rows - 1), colors.HexColor("#DCE6F1")),
        ("FONTNAME", (0, 0), (-1, header_rows - 1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#BFC5CC")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ])
 
 
def page_footer(canvas, doc):
    canvas.setFont("Helvetica", 8)
    canvas.drawString(15 * mm, 10 * mm, "BurnGuard report")
    canvas.drawRightString(A4[0] - 15 * mm, 10 * mm, f"Page {doc.page}")
 
 
def make_pdf():
    """A PDF report as bytes."""
    summary = queries.summary()
    rows = queries.report_rows()
    models = queries.get_models()
 
    styles = getSampleStyleSheet()
    small = styles["BodyText"].clone("small")
    small.fontSize = 8
    small.leading = 10
 
    story = [
        Paragraph("BurnGuard burn-in report", styles["Title"]),
        Paragraph("Components tested, flagged and reviewed", styles["Normal"]),
        Spacer(1, 10),
    ]
 
    # --- summary numbers ---
    story.append(Table(
        [["Tested", "Flagged", "Passed", "Reviewed by an engineer"],
         [summary["total"], summary["flagged"], summary["passed"],
          summary["reviewed"]]],
        style=table_style()))
 
    # --- picture of the most suspicious components ---
    story += [Spacer(1, 14),
              Paragraph("The three most suspicious components", styles["Heading2"])]
    if rows:
        story.append(Image(top_chart(rows), width=180 * mm, height=57.5 * mm))
 
    # --- flagged components ---
    story += [Spacer(1, 6), Paragraph("Flagged components", styles["Heading2"])]
    data = [["Rank", "Component", "Score", "Decision", "Why it was flagged"]]
    for row in rows:
        decision = row["decision"] or "not reviewed"
        if row["note"]:
            decision += " (" + escape(row["note"]) + ")"
        data.append([row["rank"], row["component_id"], f"{row['final_score']:.2f}",
                     Paragraph(decision, small),
                     Paragraph(escape(row["reason"]), small)])
    story.append(Table(data, repeatRows=1, style=table_style(),
                       colWidths=[28, 58, 36, 80, 280]))
 
    # --- model results ---
    story += [Spacer(1, 14),
              Paragraph("How well the models work", styles["Heading2"]),
              Paragraph("Measured on 250 components the cut-off never saw.", small),
              Spacer(1, 4)]
    data = [["Model", "Cut-off", "Precision", "Recall", "F1", "AUC"]]
    for m in models:
        data.append([m["model"], m["threshold"], f"{m['precision']:.3f}",
                     f"{m['recall']:.3f}", f"{m['f1']:.3f}", f"{m['auc']:.3f}"])
    widths = [110, 50, 60, 60, 50, 50]
    story.append(Table(data, style=table_style(), colWidths=widths))
 
    story += [Spacer(1, 10), Paragraph(
        "A component is flagged when its final score is at or above the cut-off. "
        "The system supports the decision. An engineer makes it.", small)]
 
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, title="BurnGuard report",
                            leftMargin=15 * mm, rightMargin=15 * mm,
                            topMargin=15 * mm, bottomMargin=18 * mm)
    doc.build(story, onFirstPage=page_footer, onLaterPages=page_footer)
    return buffer.getvalue()
 
if __name__ == "__main__":
    os.makedirs("reports", exist_ok=True)
    with open("reports/burnguard_report.csv", "w", newline="") as f:
        f.write(make_csv())
    with open("reports/burnguard_report.pdf", "wb") as f:
        f.write(make_pdf())
    print("Saved reports/burnguard_report.csv")
    print("Saved reports/burnguard_report.pdf")