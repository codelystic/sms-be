from sys import platform
import os
from dotenv import load_dotenv
from backendproject.settings.base import *


# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

load_dotenv()

# ALLOWED_HOSTS=['147.93.53.96','127.0.0.1:8000']
ALLOWED_HOSTS=['*']

BASE_DIR = '/var/www/html/api_static'


SITE_DOMAIN = ''
EMAIL_DOMAIN = 'domain.com'


# # Load Database Credentials Securely
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ.get('DB_NAME'),
        'USER': os.environ.get('DB_USER'),
        'PASSWORD': os.environ.get('DB_PASSWORD'),
        'HOST': os.environ.get('DB_HOST'),
        'PORT': os.environ.get('DB_PORT', '5432'),
    }
}


SERVER_URL = ''
APP_DOMAIN = ''

STATIC_ROOT = os.path.join(BASE_DIR, 'static')
BASE_DIR = Path(__file__).resolve().parent.parent

STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')  # Collect static files here
STATICFILES_DIRS = [
    os.path.join(BASE_DIR, 'static'),  # Your local static folder
]

# for SMTP
DEFAULT_FROM_EMAIL = 'admin@yourschool.edu.pk'

EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.yourprovider.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'your@email.com'
EMAIL_HOST_PASSWORD = 'yourpassword'