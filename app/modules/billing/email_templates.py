from app.core.email import send_email
from app.modules.email_templates.templates import (
    subscription_purchased_html,
    subscription_expired_html,
    subscription_warning_html,
    promo_code_html,
)


async def send_subscription_email(email: str, full_name: str, plan, subscription):
    """Send email when subscription is created"""
    subject = "Subscription purchased - Lexis"

    plan_name = plan.name if plan else "Subscription"
    end_date = (
        subscription.end_date.strftime("%Y-%m-%d")
        if subscription.end_date
        else "Unlimited"
    )

    html_body = subscription_purchased_html(
        full_name, plan_name, end_date, subscription.auto_renew
    )

    try:
        await send_email(email, subject, html_body)
    except Exception as e:
        print(f"Failed to send subscription email to {email}: {e}")


async def send_subscription_expired_email(email: str, full_name: str, subscription):
    """Send email when subscription expires"""
    subject = "Subscription expired - Lexis"

    plan_name = subscription.plan.name if subscription.plan else "Subscription"

    html_body = subscription_expired_html(full_name, plan_name)

    try:
        await send_email(email, subject, html_body)
    except Exception as e:
        print(f"Failed to send expiry email to {email}: {e}")


async def send_subscription_warning_email(
    email: str, full_name: str, subscription, days_left: int
):
    """Send warning email before subscription expires"""
    subject = f"Subscription expires in {days_left} days - Lexis"

    plan_name = subscription.plan.name if subscription.plan else "Subscription"

    html_body = subscription_warning_html(full_name, plan_name, days_left)

    try:
        await send_email(email, subject, html_body)
    except Exception as e:
        print(f"Failed to send warning email to {email}: {e}")


async def send_promo_code_email(
    email: str, full_name: str, promo_code, discount_value: float, discount_type: str
):
    """Send email when a promo code is applied"""
    subject = "Promo code applied - Lexis"

    if discount_type == "PERCENT":
        discount_text = f"{discount_value}% discount"
    else:
        discount_text = f"{discount_value} UZS discount"

    html_body = promo_code_html(full_name, promo_code.code, discount_text)

    try:
        await send_email(email, subject, html_body)
    except Exception as e:
        print(f"Failed to send promo code email to {email}: {e}")
