
# app/config.py

import os

from dotenv import load_dotenv

load_dotenv()

META_ACCESS_TOKEN = os.getenv("META_ACCESS_TOKEN")
META_PAGE_ID = os.getenv("META_PAGE_ID")
META_API_VERSION = os.getenv("META_API_VERSION", "v27.0")

if not META_ACCESS_TOKEN:
    raise ValueError("META_ACCESS_TOKEN não configurado.")

if not META_PAGE_ID:
    raise ValueError("META_PAGE_ID não configurado.")

if not META_API_VERSION:
    raise ValueError("META_API_VERSION não configurado.")