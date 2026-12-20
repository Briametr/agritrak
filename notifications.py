"""Provider adapters for administrator-approved worker notifications."""
import os
import requests
from requests.auth import HTTPBasicAuth


def send_sms(to, body):
    sid = os.getenv("TWILIO_ACCOUNT_SID", "")
    token = os.getenv("TWILIO_AUTH_TOKEN", "")
    sender = os.getenv("TWILIO_SMS_FROM", "")
    if not all((sid, token, sender)):
        raise RuntimeError("SMS provider is not configured. Set Twilio credentials and sender number.")
    url = f"https://api.twilio.com/2010-04-01/Accounts/{sid}/Messages.json"
    response = requests.post(url, data={"To": to, "From": sender, "Body": body}, auth=HTTPBasicAuth(sid, token), timeout=20)
    response.raise_for_status()
    data = response.json()
    return data.get("sid", "")


def send_whatsapp(to, body):
    token = os.getenv("WHATSAPP_ACCESS_TOKEN", "")
    phone_id = os.getenv("WHATSAPP_PHONE_NUMBER_ID", "")
    version = os.getenv("WHATSAPP_API_VERSION", "v23.0")
    if not token or not phone_id:
        raise RuntimeError("WhatsApp is not configured. Set the Meta WhatsApp Cloud API credentials.")
    url = f"https://graph.facebook.com/{version}/{phone_id}/messages"
    payload = {"messaging_product": "whatsapp", "recipient_type": "individual", "to": to.lstrip("+"), "type": "text", "text": {"preview_url": False, "body": body}}
    response = requests.post(url, json=payload, headers={"Authorization": f"Bearer {token}"}, timeout=20)
    response.raise_for_status()
    messages = response.json().get("messages", [])
    return messages[0].get("id", "") if messages else ""
