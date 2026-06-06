"""
Notification service using AWS SNS (SMS) and SES (Email).
Replaces Twilio. In dev mode, just logs.
"""
import logging
import boto3
from typing import List, Optional, Dict
from config import settings

logger = logging.getLogger(__name__)


def _sns():
    return boto3.client("sns", region_name=settings.SNS_REGION)


def _ses():
    return boto3.client("ses", region_name=settings.SES_REGION)


def send_sms(phone: str, message: str) -> bool:
    if settings.APP_ENV == "development":
        logger.info(f"[DEV SMS] → {phone}: {message[:80]}")
        return True
    try:
        _sns().publish(
            PhoneNumber=phone,
            Message=message[:160],
            MessageAttributes={
                "AWS.SNS.SMS.SenderID": {"DataType": "String", "StringValue": settings.SNS_SENDER_ID},
                "AWS.SNS.SMS.SMSType":  {"DataType": "String", "StringValue": "Transactional"},
            },
        )
        return True
    except Exception as e:
        logger.error(f"SNS SMS failed for {phone}: {e}")
        return False


def send_email(to_email: str, subject: str, body: str) -> bool:
    if settings.APP_ENV == "development":
        logger.info(f"[DEV EMAIL] → {to_email}: {subject}")
        return True
    try:
        _ses().send_email(
            Source=settings.SES_SENDER_EMAIL,
            Destination={"ToAddresses": [to_email]},
            Message={
                "Subject": {"Data": subject},
                "Body":    {"Text": {"Data": body}},
            },
        )
        return True
    except Exception as e:
        logger.error(f"SES email failed for {to_email}: {e}")
        return False


def send_notification(phone: str, message: str, email: Optional[str] = None) -> Dict[str, bool]:
    return {
        "sms":   send_sms(phone, message),
        "email": send_email(email, "LifeLink AI Notification", message) if email else False,
    }


def notify_donor_request(
    phone: str, donor_name: str, blood_group: str,
    hospital: str, city: str, urgency: str,
    needed_by: Optional[str], distance_km: Optional[float],
) -> bool:
    urgency_tag = "🔴 CRITICAL" if urgency.upper() == "CRITICAL" else \
                  "🟠 HIGH"     if urgency.upper() == "HIGH"     else "🟡 MEDIUM"
    dist_str = f"{distance_km:.1f}km away" if distance_km else "in your city"
    msg = (f"Hi {donor_name}! {urgency_tag} {blood_group} blood needed\n"
           f"📍 {hospital}, {city} ({dist_str})\n"
           f"📅 Needed by: {needed_by or 'ASAP'}\n"
           f"Reply YES to confirm or NO to decline. -LifeLink AI")
    return send_sms(phone, msg)


def notify_donors_bulk(
    donor_phones: List[str], blood_group: str, hospital: str, city: str, urgency: str
) -> int:
    urgency_tag = "🔴 CRITICAL" if urgency.upper() == "CRITICAL" else "🟠 HIGH"
    msg = (f"{urgency_tag} Blood Needed — LifeLink AI\n"
           f"Blood group: {blood_group}\n📍 {hospital}, {city}\n"
           f"Open LifeLink app or reply to this message.")
    return sum(1 for p in donor_phones if send_sms(p, msg))


def notify_patient_status(phone: str, patient_name: str, status: str, hospital: str, date_str: Optional[str]) -> bool:
    msgs = {
        "matching":  f"We're finding a donor for {date_str}. We'll update you soon 🔍",
        "confirmed": f"Donor confirmed! ✅ See you at {hospital} on {date_str} 🙏",
        "fulfilled": f"Transfusion complete. We hope you're doing well 💙",
    }
    body = msgs.get(status.lower(), f"Your request status: {status}")
    return send_sms(phone, f"Hi {patient_name} 🌸\n{body}")