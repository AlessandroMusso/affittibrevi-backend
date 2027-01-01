from decimal import Decimal
from pathlib import Path
from weasyprint import HTML
from jinja2 import Environment, FileSystemLoader

from app.models.booking import Booking
from app.models.guest import Guest
from app.models.property import Property

TEMPLATES_DIR = Path(__file__).parent.parent / "templates"
env = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR)))


def _fmt_date(d) -> str:
    if not d:
        return ""
    return d.strftime("%d/%m/%Y")


def generate_contract(booking: Booking, guest: Guest, property: Property) -> bytes:
    if not property.cin:
        raise ValueError("CIN mancante: impossibile generare il contratto")
    template = env.get_template("contract.html")
    html = template.render(
        property_owner_name=getattr(property, "owner_name", "") or "",
        property_owner_cf=getattr(property, "owner_cf", "") or "",
        property_owner_birth_place=getattr(property, "owner_birth_place", "") or "",
        property_owner_birth_date=getattr(property, "owner_birth_date", "") or "",
        property_owner_residence=getattr(property, "owner_residence", "") or "",
        property_city=property.city or "",
        property_address=property.address,
        property_cin=property.cin,
        property_cadastral_foglio=getattr(property, "cadastral_foglio", "") or "",
        property_cadastral_particella=getattr(property, "cadastral_particella", "") or "",
        property_cadastral_subalterno=getattr(property, "cadastral_subalterno", "") or "",
        max_guests=property.max_guests or "",
        guest_full_name=f"{guest.first_name} {guest.last_name}",
        guest_place_of_birth=guest.place_of_birth or "",
        guest_date_of_birth=_fmt_date(guest.date_of_birth),
        guest_document_type=guest.document_type or "",
        guest_document_number=guest.document_number or "",
        guest_document_issue_place=guest.document_issue_place or "",
        check_in_date=_fmt_date(booking.check_in_date),
        check_out_date=_fmt_date(booking.check_out_date),
        check_in_time="15:00",
        check_out_time="10:00",
        nights=booking.nights,
        total_amount=booking.total_amount or Decimal("0"),
        tourist_tax_amount=booking.tourist_tax_amount or Decimal("0"),
        deposit_amount=booking.deposit_amount or Decimal("0"),
        contract_date=_fmt_date(booking.check_in_date),
    )
    return HTML(string=html).write_pdf()


def generate_receipt(booking: Booking, guest: Guest, property: Property, receipt_number: str = "") -> bytes:
    template = env.get_template("receipt.html")
    tourist_tax = booking.tourist_tax_amount or Decimal("0")
    total = booking.total_amount or Decimal("0")
    html = template.render(
        receipt_number=receipt_number or f"RIC-{str(booking.id)[:8].upper()}",
        receipt_date=_fmt_date(booking.check_out_date),
        property_owner_name=getattr(property, "owner_name", "") or "",
        property_owner_cf=getattr(property, "owner_cf", "") or "",
        property_owner_residence=getattr(property, "owner_residence", "") or "",
        property_city=property.city or "",
        property_name=property.name,
        property_address=property.address,
        property_cin=property.cin or "",
        guest_full_name=f"{guest.first_name} {guest.last_name}",
        guest_document_type=guest.document_type or "",
        guest_document_number=guest.document_number or "",
        check_in_date=_fmt_date(booking.check_in_date),
        check_out_date=_fmt_date(booking.check_out_date),
        nights=booking.nights,
        tourist_tax_amount=tourist_tax,
        total_amount=total,
        payment_method="Bonifico bancario / Contanti",
    )
    return HTML(string=html).write_pdf()
