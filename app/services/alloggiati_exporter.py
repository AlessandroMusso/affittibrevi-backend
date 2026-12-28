from datetime import date
from app.models.booking import Booking
from app.models.guest import Guest

ROLE_CODE = {
    "ospite": "16",
    "capofamiglia": "17",
    "capogruppo": "18",
    "familiare": "19",
    "membro_gruppo": "20",
}
FAMILY_ROLES = {"19", "20"}


def _pad(value: str, length: int) -> str:
    return (value or "").ljust(length)[:length]


def _format_date(d: date | None) -> str:
    if not d:
        return " " * 10
    return d.strftime("%d/%m/%Y")


def build_row(guest: Guest, booking: Booking) -> str:
    role = ROLE_CODE.get(guest.role, "16")
    is_family = role in FAMILY_ROLES

    parts = [
        role.ljust(2),                                       # 0-1
        _format_date(booking.check_in_date).ljust(10),       # 2-11
        str(booking.nights).ljust(2),                        # 12-13
        _pad(guest.last_name, 50),                           # 14-63
        _pad(guest.first_name, 30),                          # 64-93
        ("1" if guest.sex == "M" else "2" if guest.sex == "F" else " "),  # 94
        _format_date(guest.date_of_birth).ljust(10),         # 95-104
        _pad(guest.place_of_birth or "", 9),                 # 105-113
        _pad("", 2),                                         # 114-115
        _pad(guest.citizenship or "", 9),                    # 116-124
        _pad(guest.citizenship or "", 9),                    # 125-133
    ]

    if is_family:
        parts.append(" " * 34)                               # 134-167
    else:
        parts.append(_pad(guest.document_type or "", 5))     # 134-138
        parts.append(_pad(guest.document_number or "", 20))  # 139-158
        parts.append(_pad(guest.document_issue_place or "", 9))  # 159-167

    row = "".join(parts)
    if len(row) != 168:
        raise ValueError(f"Riga di {len(row)} caratteri, attesi 168")
    return row


def generate_file(booking: Booking, guests: list[Guest]) -> str:
    capo = [g for g in guests if g.role in ("capofamiglia", "capogruppo", "ospite")]
    famiglia = [g for g in guests if g.role in ("familiare", "membro_gruppo")]

    rows = [build_row(g, booking) for g in capo] + [build_row(g, booking) for g in famiglia]
    return "\r\n".join(rows)
