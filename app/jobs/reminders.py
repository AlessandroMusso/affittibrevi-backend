from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.booking import Booking
from app.services.email import send_email

REMINDER_LEVELS = [
    (12, "approaching_12h", 11, 12),
    (4, "approaching_4h", 3, 4),
    (1, "approaching_1h", 0, 1),
]


def check_and_send_reminders():
    print("REMINDER JOB RUNNING")
    db: Session = SessionLocal()
    now = datetime.now(timezone.utc)

    pending = db.query(Booking).filter(
        Booking.alloggiati_web_status.in_(["pending", "exported", "failed"])
    ).all()

    for booking in pending:
        deadline = datetime.combine(
            booking.check_in_date, datetime.min.time(), tzinfo=timezone.utc
        ) + timedelta(hours=24)

        remaining = deadline - now
        hours_left = remaining.total_seconds() / 3600

        if booking.alloggiati_web_status == "submitted":
            continue

        for level_hours, rem_type, low, high in REMINDER_LEVELS:
            if low <= hours_left < high:
                guest = booking.guests[0] if booking.guests else None
                guest_name = f"{guest.last_name} {guest.first_name}" if guest else "—"

                subject = f"[Alloggiati Web] Promemoria: {guest_name} — {booking.check_in_date.strftime('%d/%m/%Y')}"
                body = (
                    f"La prenotazione per {guest_name} con arrivo il "
                    f"{booking.check_in_date.strftime('%d/%m/%Y')} non è ancora stata inviata ad Alloggiati Web.\n\n"
                    f"Tempo rimanente: circa {level_hours} ore.\n\n"
                    f"Vai alla dashboard: https://affittibrevi-frontend.vercel.app/dashboard"
                )
                send_email("alessandromusso@gmail.com", subject, body)
                break

        if hours_left <= 0:
            guest = booking.guests[0] if booking.guests else None
            guest_name = f"{guest.last_name} {guest.first_name}" if guest else "—"
            subject = f"[Alloggiati Web] SCADENZA: {guest_name} — {booking.check_in_date.strftime('%d/%m/%Y')}"
            body = f"La prenotazione per {guest_name} è scaduta e non è ancora stata inviata ad Alloggiati Web."
            send_email("alessandromusso@gmail.com", subject, body)

    db.close()
