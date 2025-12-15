import jwt
from datetime import datetime, timedelta
from django.conf import settings
from django.core.mail import send_mail
from backendapp.models.models import User


def get_tokens_for_user(user: User):
    access_token_exp = datetime.utcnow() + timedelta(days=30)
    refresh_token_exp = datetime.utcnow() + timedelta(days=60)

    access_token = jwt.encode(
        {
            'user_id': str(user.id),
            'token_type': 'access',
            'exp': access_token_exp,
            'iat': datetime.utcnow()
        },
        settings.SECRET_KEY,
        algorithm='HS256'
    )

    refresh_token = jwt.encode(
        {
            'user_id': str(user.id),
            'token_type': 'refresh',
            'exp': refresh_token_exp,
            'iat': datetime.utcnow()
        },
        settings.SECRET_KEY,
        algorithm='HS256'
    )

    return {
        'access': access_token,
        'access_exp': access_token_exp,
        'refresh': refresh_token,
        'refresh_exp': refresh_token_exp
    }


# ========== Messaging Utilities ==========

def send_whatsapp_message(number, message):
    """
    Integrate with Twilio or WhatsApp API to send real messages.
    For now, this is a stub.
    """
    print(f"[WhatsApp] Sending to {number}:\n{message}")


def send_email(to_email, subject, message):
    """
    Sends an email using Django's send_mail.
    Make sure EMAIL_BACKEND and other email settings are configured.
    """
    from_email = settings.DEFAULT_FROM_EMAIL
    try:
        send_mail(
            subject,
            message,
            from_email,
            [to_email],
            fail_silently=False
        )
        print(f"[Email] Sent to {to_email}: {subject}")
    except Exception as e:
        print(f"[Email Error] Failed to send to {to_email}: {str(e)}")

