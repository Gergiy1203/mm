import email
import imaplib
from datetime import datetime
from email.header import decode_header
from email.utils import parsedate_to_datetime

from sqlalchemy.orm import Session

from . import crud
from .config import settings


def _decode_header_value(value: str | None) -> str:
    if not value:
        return ""
    parts = decode_header(value)
    decoded = []
    for part, encoding in parts:
        if isinstance(part, bytes):
            decoded.append(part.decode(encoding or "utf-8", errors="replace"))
        else:
            decoded.append(part)
    return "".join(decoded)


def _extract_body(msg: email.message.Message) -> str:
    if msg.is_multipart():
        for part in msg.walk():
            content_type = part.get_content_type()
            if content_type == "text/plain":
                payload = part.get_payload(decode=True)
                if payload:
                    charset = part.get_content_charset() or "utf-8"
                    return payload.decode(charset, errors="replace")
        return ""
    payload = msg.get_payload(decode=True)
    if not payload:
        return ""
    charset = msg.get_content_charset() or "utf-8"
    return payload.decode(charset, errors="replace")


def sync_emails(db: Session, user_id: int, limit: int = 50) -> tuple[int, int]:
    if not settings.imap_host or not settings.imap_user or not settings.imap_password:
        raise ValueError("IMAP is not configured. Set IMAP_HOST, IMAP_USER, IMAP_PASSWORD in .env")

    if settings.imap_use_ssl:
        client = imaplib.IMAP4_SSL(settings.imap_host, settings.imap_port)
    else:
        client = imaplib.IMAP4(settings.imap_host, settings.imap_port)

    synced = 0
    skipped = 0

    try:
        client.login(settings.imap_user, settings.imap_password)
        client.select(settings.imap_folder)

        status, data = client.search(None, "ALL")
        if status != "OK":
            raise ValueError("Could not search mailbox")

        message_ids = data[0].split()
        for message_id in message_ids[-limit:]:
            status, msg_data = client.fetch(message_id, "(RFC822)")
            if status != "OK" or not msg_data or not msg_data[0]:
                continue

            raw_email = msg_data[0][1]
            msg = email.message_from_bytes(raw_email)

            uid_status, uid_data = client.fetch(message_id, "(UID)")
            uid_token = message_id.decode()
            if uid_status == "OK" and uid_data and uid_data[0]:
                uid_token = uid_data[0].decode().split("UID")[-1].strip(" )")
            uid = f"{settings.imap_user}:{uid_token}"

            subject = _decode_header_value(msg.get("Subject"))
            from_addr = _decode_header_value(msg.get("From"))
            date_header = msg.get("Date")
            received_at = parsedate_to_datetime(date_header) if date_header else datetime.utcnow()
            body = _extract_body(msg)

            _, created = crud.upsert_email(
                db,
                user_id=user_id,
                uid=uid,
                subject=subject,
                from_addr=from_addr,
                received_at=received_at,
                body=body,
            )
            if created:
                synced += 1
            else:
                skipped += 1
    finally:
        try:
            client.logout()
        except Exception:
            pass

    return synced, skipped
