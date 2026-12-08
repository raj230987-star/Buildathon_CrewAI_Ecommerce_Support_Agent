
import os
import ssl
import smtplib

from email.message import EmailMessage
from email.utils import parseaddr
from dotenv import load_dotenv

load_dotenv()


def is_valid_email(email: str) -> bool:
    """Perform basic email address validation."""

    if not email or "\n" in email or "\r" in email:
        return False

    _, address = parseaddr(email)

    return (
        address == email
        and address.count("@") == 1
        and bool(address.split("@")[0])
        and "." in address.split("@")[-1]
    )


def send_email(
    recipient: str,
    subject: str,
    body: str
) -> dict:
    """Send an email using Gmail SMTP or dry-run mode."""

    try:
        recipient = recipient.strip()
        subject = subject.strip()
        body = body.strip()

        sender = os.getenv("GMAIL_SENDER", "").strip()

        app_password = os.getenv(
            "GMAIL_APP_PASSWORD", ""
        ).replace(" ", "")

        smtp_host = os.getenv(
            "SMTP_HOST", "smtp.gmail.com"
        )

        smtp_port = int(os.getenv("SMTP_PORT", "587"))

        email_mode = os.getenv(
            "EMAIL_MODE", "dry_run"
        ).strip().lower()

        if not is_valid_email(recipient):
            return {
                "success": False,
                "message": "Invalid recipient email address."
            }

        if not subject or not body:
            return {
                "success": False,
                "message": "Email subject and body are required."
            }

        if "\n" in subject or "\r" in subject:
            return {
                "success": False,
                "message": "Invalid email subject."
            }

        if email_mode not in ["dry_run", "live"]:
            return {
                "success": False,
                "message": "Invalid email mode."
            }

        # Safe simulation mode
        if email_mode == "dry_run":

            return {
                "success": True,
                "email_sent": False,
                "mode": "dry_run",
                "recipient": recipient,
                "subject": subject,
                "body": body,
                "message": (
                    "Email prepared successfully. "
                    "No actual email was sent."
                )
            }

        # Prevent sending to fictional demo customers
        if recipient.lower().endswith("@example.com"):
            return {
                "success": False,
                "email_sent": False,
                "message": (
                    "Live email to fictional demo "
                    "customers is not permitted."
                )
            }

        # Validate live email configuration
        if not is_valid_email(sender) or not app_password:
            return {
                "success": False,
                "email_sent": False,
                "message": "Gmail credentials are not configured."
            }

        message = EmailMessage()

        message["From"] = sender
        message["To"] = recipient
        message["Subject"] = subject

        message.set_content(body)

        context = ssl.create_default_context()

        with smtplib.SMTP(
            smtp_host,
            smtp_port,
            timeout=30
        ) as server:

            server.ehlo()
            server.starttls(context=context)
            server.ehlo()

            server.login(sender, app_password)

            server.send_message(message)

        return {
            "success": True,
            "email_sent": True,
            "mode": "live",
            "recipient": recipient,
            "subject": subject,
            "message": "Email accepted by Gmail SMTP server."
        }

    except smtplib.SMTPAuthenticationError:

        return {
            "success": False,
            "email_sent": False,
            "message": "Gmail SMTP authentication failed."
        }

    except Exception as error:

        return {
            "success": False,
            "email_sent": False,
            "message": f"Email operation failed: {type(error).__name__}"
        }

def _gmail_escalate_raw(
    customer_id: str,
    ticket_id: str
) -> dict:
    """Prepare support escalation and customer acknowledgement emails."""

    try:
        from tools.ticket_tools import get_customer_tickets

        customer_id = customer_id.strip().upper()
        ticket_id = ticket_id.strip().upper()

        if not customer_id or not ticket_id:
            return {
                "success": False,
                "message": "Customer ID and Ticket ID are required."
            }

        # Retrieve customer-specific support tickets
        result = get_customer_tickets(customer_id)

        if not result.get("success"):
            return result

        ticket = next(
            (
                item for item in result.get("tickets", [])
                if item["ticket_id"] == ticket_id
            ),
            None
        )

        if ticket is None:
            return {
                "success": False,
                "message": "No matching support ticket found."
            }

        support_email = os.getenv(
            "SUPPORT_EMAIL", ""
        ).strip()

        customer_email = ticket["email"]
        customer_name = ticket["customer_name"]

        # Prepare support team email
        support_subject = (
            f"ShopSphere Support Escalation | "
            f"{ticket_id} | {ticket['priority']} Priority"
        )

        support_body = f"""
Dear ShopSphere Support Team,

A customer support ticket requires your attention.

Ticket ID: {ticket_id}
Customer ID: {customer_id}
Customer Name: {customer_name}
Customer Email: {customer_email}
Order ID: {ticket['order_id'] or 'Not Applicable'}
Category: {ticket['category']}
Priority: {ticket['priority']}
Status: {ticket['status']}
Subject: {ticket['subject']}

Complaint Description:
{ticket['description']}

Created At: {ticket['created_at']}

Kindly review the ticket and take appropriate action.

Regards,
ShopSphere AI Support Agent
""".strip()

        # Prepare customer acknowledgement email
        customer_subject = (
            f"ShopSphere Support Acknowledgement | "
            f"{ticket_id}"
        )

        customer_body = f"""
Dear {customer_name},

Thank you for contacting ShopSphere Customer Support.

Your support ticket details are provided below:

Ticket ID: {ticket_id}
Order ID: {ticket['order_id'] or 'Not Applicable'}
Category: {ticket['category']}
Subject: {ticket['subject']}
Current Status: {ticket['status']}

Our support team aims to respond to support
requests within 24 hours of successful submission.

Please retain your Ticket ID for future communication.

Thank you for your patience.

Best Regards,
ShopSphere Customer Support Team
""".strip()

        # Process both emails
        support_result = send_email(
            recipient=support_email,
            subject=support_subject,
            body=support_body
        )

        customer_result = send_email(
            recipient=customer_email,
            subject=customer_subject,
            body=customer_body
        )

        success = (
            support_result.get("success", False)
            and customer_result.get("success", False)
        )

        return {
            "success": success,
            "ticket_id": ticket_id,
            "customer_id": customer_id,
            "email_mode": os.getenv(
                "EMAIL_MODE", "dry_run"
            ),
            "support_email": support_result,
            "customer_acknowledgement": customer_result,
            "message": (
                "Both email operations completed successfully."
                if success
                else "One or more email operations failed."
            )
        }

    except Exception as error:
        return {
            "success": False,
            "message": (
                f"Gmail escalation failed: "
                f"{type(error).__name__}"
            )
        }

def gmail_escalate(
    customer_id: str,
    ticket_id: str
) -> dict:
    """Manage ticket escalation with persistent email status."""

    try:
        from pathlib import Path
        from filelock import FileLock
        from tools.ticket_tools import (
            get_customer_tickets,
            update_ticket_email_status
        )

        customer_id = customer_id.strip().upper()
        ticket_id = ticket_id.strip().upper()

        email_mode = os.getenv(
            "EMAIL_MODE", "dry_run"
        ).strip().lower()

        if email_mode not in ["dry_run", "live"]:
            return {
                "success": False,
                "message": "Invalid email mode."
            }

        lock_file = (
            Path(__file__).resolve().parent.parent
            / "data"
            / "gmail_escalation.lock"
        )

        with FileLock(str(lock_file), timeout=60):

            # Verify ticket ownership
            result = get_customer_tickets(customer_id)

            if not result.get("success"):
                return result

            ticket = next(
                (
                    item for item in result.get("tickets", [])
                    if item["ticket_id"] == ticket_id
                ),
                None
            )

            if ticket is None:
                return {
                    "success": False,
                    "message": "No matching support ticket found."
                }

            # Prevent escalation of completed tickets
            if ticket["status"] in ["Resolved", "Closed"]:
                return {
                    "success": False,
                    "message": (
                        "Resolved or closed tickets "
                        "cannot be escalated."
                    )
                }

            current_status = ticket.get(
                "email_status", "Pending"
            )

            # Prevent duplicate or uncertain transmissions
            if current_status in [
                "Sent", "Processing", "Partial", "Failed"
            ]:
                return {
                    "success": False,
                    "ticket_id": ticket_id,
                    "email_status": current_status,
                    "message": (
                        "Email operation blocked. "
                        "Previous email status requires "
                        "review or no further action."
                    )
                }

            # Prevent repeated dry-run processing
            if (
                current_status == "Dry Run"
                and email_mode == "dry_run"
            ):
                return {
                    "success": True,
                    "ticket_id": ticket_id,
                    "email_status": "Dry Run",
                    "duplicate_prevented": True,
                    "message": (
                        "Dry-run escalation was already "
                        "completed for this ticket."
                    )
                }

            # Restrict automated escalation to dry-run mode
            if email_mode == "live":
                return {
                    "success": False,
                    "message": (
                        "Automated live escalation is disabled. "
                        "Administrator review is required."
                    )
                }

            # Mark operation as processing
            status_result = update_ticket_email_status(
                ticket_id,
                "Processing"
            )

            if not status_result.get("success"):
                return status_result

            # Execute existing Gmail escalation
            email_result = _gmail_escalate_raw(
                customer_id,
                ticket_id
            )

            support_result = email_result.get(
                "support_email", {}
            )

            customer_result = email_result.get(
                "customer_acknowledgement", {}
            )

            support_sent = support_result.get(
                "email_sent", False
            )

            customer_sent = customer_result.get(
                "email_sent", False
            )

            # Determine final email status
            if support_sent and customer_sent:
                final_status = "Sent"

            elif support_sent or customer_sent:
                final_status = "Partial"

            elif (
                email_mode == "dry_run"
                and email_result.get("success")
            ):
                final_status = "Dry Run"

            else:
                final_status = "Failed"

            # Save final email status
            update_result = update_ticket_email_status(
                ticket_id,
                final_status
            )

            email_result["email_status"] = final_status
            email_result["database_update"] = update_result
            email_result["duplicate_prevented"] = False

            if not update_result.get("success"):
                email_result["success"] = False
                email_result["message"] = (
                    "Email operation completed, but "
                    "database status update failed. "
                    "Administrator review is required."
                )

            return email_result

    except Exception as error:
        return {
            "success": False,
            "message": (
                f"Managed Gmail escalation failed: "
                f"{type(error).__name__}"
            )
        }
