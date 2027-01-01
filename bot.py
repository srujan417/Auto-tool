import asyncio
import logging
import os
from functools import wraps
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

from worker import run_automation

# Load .env locally (Railway injects env vars automatically)
load_dotenv()

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
ALLOWED_USER_ID = int(os.environ["ALLOWED_USER_ID"])

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# Holds the running background task
current_task: asyncio.Task | None = None


def restricted(func):
    """Decorator to block everyone except your Telegram User ID."""
    @wraps(func)
    async def wrapped(update: Update, context: ContextTypes.DEFAULT_TYPE, *args, **kwargs):
        user_id = update.effective_user.id
        if user_id != ALLOWED_USER_ID:
            logger.warning(f"Unauthorized access attempt from user ID: {user_id}")
            return  # Silently ignore strangers
        return await func(update, context, *args, **kwargs)
    return wrapped


@restricted
async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Controller online.\n\n"
        "Commands:\n"
        "/run - Start the automation\n"
        "/stop - Stop the automation\n"
        "/status - Check if it is running"
    )


@restricted
async def run_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global current_task
    if current_task and not current_task.done():
        await update.message.reply_text("Automation is already running.")
        return

    chat_id = update.effective_chat.id

    async def notify(text: str):
        await context.bot.send_message(chat_id=chat_id, text=text, parse_mode="Markdown")

    current_task = asyncio.create_task(run_automation(notify))
    await update.message.reply_text("Starting automation task...")


@restricted
async def stop_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global current_task
    if not current_task or current_task.done():
        await update.message.reply_text("Nothing is currently running.")
        return

    current_task.cancel()
    await update.message.reply_text("Stopping automation...")


@restricted
async def status_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if current_task and not current_task.done():
        await update.message.reply_text("Status: RUNNING")
    else:
        await update.message.reply_text("Status: IDLE")


def main():
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start_cmd))
    app.add_handler(CommandHandler("run", run_cmd))
    app.add_handler(CommandHandler("stop", stop_cmd))
    app.add_handler(CommandHandler("status", status_cmd))

    logger.info("Bot polling started...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()