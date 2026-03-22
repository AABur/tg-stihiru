"""Entry point for tg-stihiru bot."""

from __future__ import annotations

import asyncio
import logging
import signal

from telegram import Bot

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
    bot = Bot(token=config.token)

    async def publish_job() -> None:
        try:
            poem, author = await select_next_poem(config, state)
            await send_poem(bot, config.channel_id, poem)
            save_state(state)
            logger.info("Published poem by %s: %s", author, poem.url)
        except Exception:
            logger.exception("Error during publish job")

    scheduler = setup_scheduler(publish_job, config)
    scheduler.start()
    logger.info("Bot started. Waiting for scheduled slots...")

    stop_event = asyncio.Event()
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        loop.add_signal_handler(sig, stop_event.set)

    await stop_event.wait()
    scheduler.shutdown()
    logger.info("Bot stopped.")


def main() -> None:
    """CLI entry point."""
    asyncio.run(run())


if __name__ == "__main__":
    main()
