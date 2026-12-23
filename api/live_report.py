import io

from fastapi import APIRouter, HTTPException, Response
from reportlab.graphics.shapes import Drawing, PolyLine, String
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Table

from live import history

router = APIRouter(prefix="/live", tags=["live test"])


def chart(readings, signal):
    values = [r[signal] for r in readings]
    low, high = min(values), max(values)
    points = []
    for i, value in enumerate(values):
        points += [i * 450 / (len(values) - 1), (value - low) * 80 / (high - low or 1)]
    drawing = Drawing(450, 105)
    drawing.add(PolyLine(points, strokeColor=colors.HexColor("#c93a20"), strokeWidth=0.8))
    drawing.add(String(0, 92, f"{signal}: {low:.2f} to {high:.2f}", fontSize=9))
    return drawing


def build_pdf(test):
    style = getSampleStyleSheet()
    profile = test["profile"]
    rows = [
        ["Test number", test["id"]], ["Date", test["created_at"]],
        ["Readings from", test["source"]], ["Part", profile["name"]],
        ["Place of use", profile["mission"]], ["Length", f"{profile['hours']:g} hours"],
        ["Settings", f"{profile['voltage']:g} V, {profile['current']:g} A, "
                     f"{profile['temperature']:g} C"],
        ["Score", f"{test['score']:.2f} (retest from {test['watch']}, "
                  f"reject from {test['cutoff']})"],
    ]
    story = [
        Paragraph("BurnGuard Test Report", style["Title"]),
        Paragraph(f"Verdict: {test['verdict'].upper()}", style["Heading2"]),
        Table(rows, colWidths=[120, 330], style=[("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey)]),
        Paragraph(f"<b>Why:</b> {test['why']}", style["BodyText"]),
        Paragraph(f"<b>Suggestion:</b> {test['suggestion']}", style["BodyText"]),
        *[Paragraph(f"<b>Warning:</b> {w}", style["BodyText"]) for w in test["warnings"]],
        *[chart(test["readings"], s) for s in ("temperature", "current", "voltage")],
        Paragraph("The models were trained on simulated data. This report supports an "
                  "engineer's decision; it is not a qualification certificate.", style["Italic"]),
    ]
    buffer = io.BytesIO()
    SimpleDocTemplate(buffer, title="BurnGuard Test Report").build(story)
    return buffer.getvalue()


@router.get("/history/{test_id}/report.pdf")
def report(test_id: int):
    test = history.one(test_id)
    if test is None:
        raise HTTPException(404, "No test with this id")
    return Response(build_pdf(test), media_type="application/pdf", headers={
        "Content-Disposition": f'attachment; filename="burnguard_test_{test_id}.pdf"'})
