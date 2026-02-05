import requests
from .config import config

def send_discord_alert(message):
    if not config.DISCORD_WEBHOOK_URL:
        print("Discord webhook not configured.")
        return
    
    payload = {"content": message}
    try:
        requests.post(config.DISCORD_WEBHOOK_URL, json=payload)
    except Exception as e:
        print(f"Failed to send Discord alert: {e}")

def send_slack_alert(message):
    if not config.SLACK_WEBHOOK_URL:
        print("Slack webhook not configured.")
        return
    
    payload = {"text": message}
    try:
        requests.post(config.SLACK_WEBHOOK_URL, json=payload)
    except Exception as e:
        print(f"Failed to send Slack alert: {e}")

def notify_price_change(plan_name, old_price, new_price):
    msg = f"PRICE ALERT: {plan_name} changed from {old_price} to {new_price}!"
    print(msg)
    send_discord_alert(msg)
