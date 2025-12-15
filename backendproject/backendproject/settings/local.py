from backendproject.settings.base import *
import os
from dotenv import load_dotenv
load_dotenv()

# ✅ Development Mode
DEBUG = True

# ✅ Allow all hosts (only for development)
ALLOWED_HOSTS = ['*']

# ✅ PostgreSQL Local Database Configuration
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.getenv('LOCAL_DB_NAME'),
        'USER': os.getenv('LOCAL_DB_USER'),
        'PASSWORD': os.getenv('LOCAL_DB_PASS'),
        'HOST': 'localhost',
        'PORT': '5432',
    }
}

# ✅ Relaxed password validation (for testing/demo purposes only)
AUTH_PASSWORD_VALIDATORS = []

# ✅ Local URLs and Domains
SITE_DOMAIN = 'http://127.0.0.1:8000/'
EMAIL_DOMAIN = '127.0.0.1:8000'
SERVER_URL = 'http://127.0.0.1:8000/api'
APP_DOMAIN = 'http://127.0.0.1:3000'

# ✅ Email settings (development)
EMAIL_USE_SSL = False








# from backendproject.settings.base import *
# import json
# import os

# # SECURITY WARNING: don't run with debug turned on in production!
# DEBUG = True
# from dotenv import load_dotenv
# load_dotenv()

# ALLOWED_HOSTS = ['*']

 

# # # Load Database Credentials Securely
# DATABASES = {
#     'default': {
#         'ENGINE': 'django.db.backends.postgresql',
#         'NAME': os.getenv('LOCAL_DB_NAME'),
#         'USER': os.getenv('LOCAL_DB_USER'),
#         'PASSWORD': os.getenv('LOCAL_DB_PASS'),
#         'HOST': 'localhost',
#         'PORT': '5432',
#     }
# }
 

# # Other Settings
# SITE_DOMAIN = 'http://127.0.0.1:8000/'
# EMAIL_DOMAIN = '127.0.0.1:8000'
# EMAIL_USE_SSL = False


 
# SERVER_URL = 'http://127.0.0.1:8000/api'
# APP_DOMAIN = 'http://127.0.0.1:3000'