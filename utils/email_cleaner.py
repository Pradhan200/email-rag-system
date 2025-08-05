import re
from typing import Dict, Optional, Any
from email import policy
from email.parser import BytesParser
from email.utils import getaddresses

def clean_enron_email(raw_email: str) -> Dict[str, Optional[Any]]:
    msg = BytesParser(policy=policy.default).parsebytes(raw_email.encode('utf-8'))

    # Extract fields
    sender = msg.get('From')
    recipients = []
    for field in ['To', 'Cc', 'Bcc']:
        recipients.extend(getaddresses(msg.get_all(field, [])))
    recipient_emails = ', '.join(addr for name, addr in recipients) if recipients else None
    subject = msg.get('Subject')
    date = msg.get('Date')
    message_id = msg.get('Message-ID')

    # Extract body (prefer plain text)
    body = None
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == 'text/plain' and not part.get_content_disposition():
                body = part.get_content()
                break
        if body is None:
            body = ""
    else:
        body = msg.get_content() or ""

    return {
        "sender": sender,
        "recipient": recipient_emails,
        "subject": subject,
        "date": date,
        "message_id": message_id,
        "body": body
    }
