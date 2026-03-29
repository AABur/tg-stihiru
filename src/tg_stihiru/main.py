"""Entry point for tg-stihiru bot."""

from __future__ import annotations

import asyncio
import logging
import signal

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

from tg_stihiru.config import load_config
from tg_stihiru.publisher import send_poem
from tg_stihiru.scheduler import setup_scheduler
from tg_stihiru.selector import select_next_poem
from tg_stihiru.storage import load_state, save_state

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


async def run() -> None:
    """Run the bot until a stop signal is received."""
    config = load_config()
    state = load_state()

    app = Application.builder().token(config.token).build()

    async def publish_job() -> None:
        logger.info("Scheduled publish job triggered")
        try:
            poem, author = await select_next_poem(config, state)
            await send_poem(app.bot, config.channel_id, poem)
            save_state(state)
            logger.info("Published poem by %s: %s", author, poem.url)
        except Exception:
            logger.exception("Error during publish job")

    async def cmd_post(update: Update, _context: ContextTypes.DEFAULT_TYPE) -> None:
        if not update.effective_user or not update.message:
            return
        if config.admin_id and update.effective_user.id != config.admin_id:
            await update.message.reply_text("Not authorized.")
            return
        await update.message.reply_text("Posting now...")
        await publish_job()
        await update.message.reply_text("Done.")

    app.add_handler(CommandHandler("post", cmd_post))

    scheduler = setup_scheduler(publish_job, config)

    async with app:
        await app.start()
        await app.updater.start_polling()  # type: ignore[union-attr]
        scheduler.start()
        logger.info("Bot started. Waiting for scheduled slots...")

        stop_event = asyncio.Event()
        loop = asyncio.get_running_loop()
        for sig in (signal.SIGINT, signal.SIGTERM):
            loop.add_signal_handler(sig, stop_event.set)

        await stop_event.wait()
        scheduler.shutdown()
        await app.updater.stop()  # type: ignore[union-attr]
        await app.stop()

    logger.info("Bot stopped.")


def main() -> None:
    """CLI entry point."""
    asyncio.run(run())


if __name__ == "__main__":
    main()
