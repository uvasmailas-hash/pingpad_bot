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
    url = f"https://api.dexscreener.com/latest/dex/search?q={query}"
    async with httpx.AsyncClient(timeout=10) as client:
        r = await client.get(url)
        r.raise_for_status()
        data = r.json()
    pairs = data.get("pairs") or []
    sol_pairs = [p for p in pairs if p.get("chainId") == "solana"]
    return sol_pairs[0] if sol_pairs else None


def fmt_usd(n):
    try:
        n = float(n)
    except (TypeError, ValueError):
        return "—"
    if n >= 1_000_000:
        return f"${n/1_000_000:.2f}M"
    if n >= 1_000:
        return f"${n/1_000:.2f}K"
    if n >= 1:
        return f"${n:,.4f}"
    return f"${n:.8f}"


# ---------- COMMANDS ----------
async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("🛎️ Open PingPad", url=WEBSITE)],
        [
            InlineKeyboardButton("𝕏 Twitter", url=TWITTER),
            InlineKeyboardButton("💬 Group", url=TELEGRAM),
        ],
    ])
    await update.message.reply_text(
        f"🛎️ *Welcome to PingPad, {update.effective_user.first_name}*\n\n"
        "Your coins, watched. You get pinged.\n\n"
        "Free Solana alerts — price, pump/dump, rug & volume.\n"
        "No signup. No wallet. Just pings.\n\n"
        "Type /help to see all commands.\n"
        "$PING coming to Pump.fun 👀",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb,
    )


async def help_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "*PingPad bot commands* 🛎️\n\n"
        "/start — welcome & intro\n"
        "/alerts — open the alert tool\n"
        "/price <ca|symbol> — live price\n"
        "/mcap <ca|symbol> — market cap\n"
        "/volume <ca|symbol> — 24h volume\n"
        "/chart <ca|symbol> — DexScreener chart\n"
        "/ca — $PING contract address\n"
        "/buy — how to buy $PING\n"
        "/socials — all official links\n"
        "/website — pingpad.online\n"
        "/twitter — @TRADEPINGPAD\n"
        "/rules — group rules\n"
        "/support — contact support",
        parse_mode=ParseMode.MARKDOWN,
    )


async def alerts(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("🛎️ Launch PingPad", url=WEBSITE)]
    ])
    await update.message.reply_text(
        "Set alerts in your browser — no signup, no wallet.\n\n"
        "• Price & market cap targets\n"
        "• Pump & dump (5m)\n"
        "• Volume spikes\n"
        "• Rug alerts (liquidity pulls)\n\n"
        "Checks every 15s via DexScreener.",
        reply_markup=kb,
    )


async def price(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not ctx.args:
        await update.message.reply_text("Usage: /price <contract or symbol>")
        return
    q = " ".join(ctx.args)
    await update.message.chat.send_action("typing")
    pair = await fetch_dex(q)
    if not pair:
        await update.message.reply_text(f"No Solana pair found for `{q}`", parse_mode=ParseMode.MARKDOWN)
        return
    sym = pair["baseToken"]["symbol"]
    price_usd = pair.get("priceUsd")
    change = pair.get("priceChange", {}).get("h24", 0)
    arrow = "🟢" if (change or 0) >= 0 else "🔴"
    await update.message.reply_text(
        f"*{sym}* — {fmt_usd(price_usd)}\n"
        f"{arrow} 24h: {change:+.2f}%\n"
        f"[Chart]({pair.get('url')})",
        parse_mode=ParseMode.MARKDOWN,
        disable_web_page_preview=True,
    )


async def mcap(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not ctx.args:
        await update.message.reply_text("Usage: /mcap <contract or symbol>")
        return
    pair = await fetch_dex(" ".join(ctx.args))
    if not pair:
        await update.message.reply_text("Not found.")
        return
    sym = pair["baseToken"]["symbol"]
    mc = pair.get("marketCap") or pair.get("fdv")
    await update.message.reply_text(f"*{sym}* market cap: {fmt_usd(mc)}", parse_mode=ParseMode.MARKDOWN)


async def volume(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not ctx.args:
        await update.message.reply_text("Usage: /volume <contract or symbol>")
        return
    pair = await fetch_dex(" ".join(ctx.args))
    if not pair:
        await update.message.reply_text("Not found.")
        return
    sym = pair["baseToken"]["symbol"]
    v24 = pair.get("volume", {}).get("h24", 0)
    v5 = pair.get("volume", {}).get("m5", 0)
    await update.message.reply_text(
        f"*{sym}* volume\n24h: {fmt_usd(v24)}\n5m:  {fmt_usd(v5)}",
        parse_mode=ParseMode.MARKDOWN,
    )


async def chart(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not ctx.args:
        await update.message.reply_text("Usage: /chart <contract or symbol>")
        return
    pair = await fetch_dex(" ".join(ctx.args))
    if not pair:
        await update.message.reply_text("Not found.")
        return
    await update.message.reply_text(f"Chart: {pair.get('url')}")


async def ca(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"*$PING contract address*\n`{PING_CA}`\n\n"
        "Tap to copy. Verify only from official sources.",
        parse_mode=ParseMode.MARKDOWN,
    )


async def buy(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("Pump.fun", url=f"https://pump.fun/{PING_CA}")],
        [InlineKeyboardButton("Jupiter", url=f"https://jup.ag/swap/SOL-{PING_CA}")],
    ])
    await update.message.reply_text(
        "*How to buy $PING*\n\n"
        "1. Get a Solana wallet (Phantom / Backpack)\n"
        "2. Fund it with SOL\n"
        "3. Buy on Pump.fun or Jupiter below\n\n"
        f"CA: `{PING_CA}`",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb,
    )


async def socials(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "*Official PingPad links* 🛎️\n\n"
        f"🌐 Website: {WEBSITE}\n"
        f"𝕏 Twitter: {TWITTER}\n"
        f"💬 Telegram: {TELEGRAM}\n\n"
        "⚠️ Admins NEVER DM first. Verify every link.",
        parse_mode=ParseMode.MARKDOWN,
        disable_web_page_preview=True,
    )


async def website(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(WEBSITE)


async def twitter(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(TWITTER)


async def support(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "For help: post in the group or DM an admin from the official admin list.\n"
        "⚠️ Admins NEVER DM first."
    )


async def rules(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "*PingPad group rules* 📜\n\n"
        "1. No shilling other coins\n"
        "2. No FUD / price begging\n"
        "3. Admins NEVER DM first\n"
        "4. English in main chat\n"
        "5. No NSFW / politics\n"
        "6. 3 warns = ban\n\n"
        "Stay sharp. Stay pinged. 🛎️",
        parse_mode=ParseMode.MARKDOWN,
    )


# ---------- TRIGGER RESPONSES ----------
async def text_triggers(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return
    text = update.message.text.lower().strip()
    if text in ("gm", "gm ☀️", "gm!"):
        await update.message.reply_text("gm ☀️ get pinged early today")
    elif text in ("ca?", "ca", "contract?"):
        await ca(update, ctx)
    elif text in ("price?", "price"):
        await update.message.reply_text("Try: /price <contract or symbol>")


# ---------- MAIN ----------
def main():
    if BOT_TOKEN == "PASTE_YOUR_TOKEN_HERE":
        raise SystemExit("❌ Set BOT_TOKEN env variable or edit the file.")

    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("alerts", alerts))
    app.add_handler(CommandHandler("price", price))
    app.add_handler(CommandHandler("mcap", mcap))
    app.add_handler(CommandHandler("volume", volume))
    app.add_handler(CommandHandler("chart", chart))
    app.add_handler(CommandHandler("ca", ca))
    app.add_handler(CommandHandler("buy", buy))
    app.add_handler(CommandHandler("socials", socials))
    app.add_handler(CommandHandler("website", website))
    app.add_handler(CommandHandler("twitter", twitter))
    app.add_handler(CommandHandler("support", support))
    app.add_handler(CommandHandler("rules", rules))

    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_triggers))

    log.info("PingPad bot online 🛎️")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
