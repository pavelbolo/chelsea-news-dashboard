"""Send the Chelsea FC news dashboard email via SendGrid."""

from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail, HtmlContent


def send_dashboard_email(
    sendgrid_api_key: str,
    from_email: str,
    to_email: str,
    subject: str,
    html_content: str,
) -> bool:
    """Send the dashboard HTML email via SendGrid.

    Returns True if the email was sent successfully.
    """
    message = Mail(
        from_email=from_email,
        to_emails=to_email,
        subject=subject,
        html_content=html_content,
    )

    client = SendGridAPIClient(sendgrid_api_key)
    response = client.send(message)

    if response.status_code not in (200, 201, 202):
        raise RuntimeError(
            f"SendGrid returned status {response.status_code}: {response.body}"
        )

    return True
