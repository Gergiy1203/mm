import pathlib

from jinja2 import Environment, FileSystemLoader
from weasyprint import HTML

from .config import settings

TEMPLATES_DIR = pathlib.Path(__file__).parent.parent / "templates"
PDF_DIR = pathlib.Path(settings.pdf_storage_dir)
PDF_DIR.mkdir(parents=True, exist_ok=True)

env = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR)))


def render_invoice_html(invoice_obj) -> str:
    template = env.get_template("invoice.html")
    return template.render(invoice=invoice_obj)


def html_to_pdf(html: str) -> bytes:
    return HTML(string=html).write_pdf()


def save_invoice_pdf(invoice_id: int, pdf_bytes: bytes) -> str:
    path = PDF_DIR / f"invoice_{invoice_id}.pdf"
    path.write_bytes(pdf_bytes)
    return str(path)
