from decimal import Decimal
from pathlib import Path
from weasyprint import HTML
from jinja2 import Environment, FileSystemLoader

from app.models.booking import Booking
from app.models.guest import Guest
from app.models.property import Property

TEMPLATES_DIR = Path(__file__).parent.parent / "templates"
env = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR)))


def generate_contract(booking: Booking, guest: Guest, property: Property) -> bytes:
    if not property.cin:
        raise ValueError("CIN mancante: impossibile generare il contratto")
    template = env.get_template("contract.html")
    html = template.render(
        property_owner_name=getattr(property, "owner_name", ""),
        guest_full_name=f"{guest.first_name} {guest.last_name}",
        guest_document_type=guest.document_type or "",
        guest_document_number=guest.document_number or "",
        property_address=property.address,
        property_cin=property.cin,
        check_in_date=booking.check_in_date.strftime("%d/%m/%Y"),
        check_out_date=booking.check_out_date.strftime("%d/%m/%Y"),
        nights=booking.nights,
        total_amount=booking.total_amount or Decimal("0"),
    )
    return HTML(string=html).write_pdf()


def generate_receipt(booking: Booking, guest: Guest, property: Property) -> bytes:
    template = env.get_template("receipt.html")
    tourist_tax = booking.tourist_tax_amount or Decimal("0")
    total = booking.total_amount or Decimal("0")
    html = template.render(
        property_name=property.name,
        property_address=property.address,
        guest_full_name=f"{guest.first_name} {guest.last_name}",
        guest_document_type=guest.document_type or "",
        guest_document_number=guest.document_number or "",
        nights=booking.nights,
        tourist_tax_amount=tourist_tax,
        total_amount=total,
    )
    return HTML(string=html).write_pdf()
