"""
PingPad Telegram Bot — @PINGPAD_bot
Free Solana price & rug alerts. Your coins, watched.

pingpad.online | x.com/TRADEPINGPAD | t.me/PINGPAD
"""

import os
import logging
import httpx
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.constants import ParseMode
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

# ---------- CONFIG ----------
BOT_TOKEN = os.getenv("BOT_TOKEN", "PASTE_YOUR_TOKEN_HERE")
PING_CA = os.getenv("PING_CA", "TBA")
WEBSITE = "https://pingpad.online"
TWITTER = "https://x.com/TRADEPINGPAD"
TELEGRAM = "https://t.me/PINGPAD"

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
log = logging.getLogger("pingpad")


# ---------- HELPERS ----------
async def fetch_dex(query: str):
    url =
