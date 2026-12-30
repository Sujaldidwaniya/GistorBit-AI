import os
from fpdf import FPDF

SECTIONS = [("title", "Title"), ("summary", "Summary"), ("actions", "Action items"),
            ("decisions", "Key decisions"), ("questions", "Open questions"),
            ("transcript", "Transcript")]
FONTS = [r"C:\Windows\Fonts\Nirmala.ttf", r"C:\Windows\Fonts\Nirmala.ttc",
         r"C:\Windows\Fonts\arial.ttf"]


def to_txt(job: dict) -> str:
    return "\n\n".join(f"{label}\n{'-' * len(label)}\n{job[key]}"
                       for key, label in SECTIONS if job.get(key))


def to_pdf(job: dict) -> bytes:
    pdf = FPDF()
    pdf.add_page()
    text = to_txt(job)
    font = next((f for f in FONTS if os.path.exists(f)), None)
    if font:
        pdf.add_font("body", "", font)
        pdf.set_font("body", size=11)
        pdf.set_text_shaping(True)  # needed for Hindi
    else:
        pdf.set_font("Helvetica", size=11)
        text = text.encode("latin-1", "replace").decode("latin-1")
    pdf.multi_cell(0, 6, text)
    return bytes(pdf.output())
