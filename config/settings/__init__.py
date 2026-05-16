import os

from decouple import config

# Allow DJANGO_SETTINGS_MODULE from .env or environment variable
os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    config("DJANGO_SETTINGS_MODULE", default="config.settings.development"),
)
