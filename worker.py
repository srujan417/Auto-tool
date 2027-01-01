import asyncio
import logging

logger = logging.getLogger(__name__)

async def run_automation(notify_callback):
    """
    Replace the loop below with your actual automation logic.
    Use `await notify_callback("message")` anytime you want to send an alert to Telegram.
    """
    cycle = 0
    try:
        await notify_callback("Automation started.")
        while True:
            cycle += 1
            logger.info(f"Running automation cycle #{cycle}...")

            # --- YOUR AUTOMATION CODE GOES HERE ---
            # Example: check an API, run a strategy, scrape a page, etc.
            await asyncio.sleep(60)  # Wait 60 seconds between cycles
            # --------------------------------------

            # Optional: send periodic updates
            if cycle % 5 == 0:
                await notify_callback(f"Heartbeat: completed {cycle} cycles.")

    except asyncio.CancelledError:
        logger.info("Automation task cancelled cleanly.")
        await notify_callback("Automation stopped.")
        raise
    except Exception as e:
        logger.exception("Automation crashed!")
        await notify_callback(f"Error: automation crashed:\n`{e}`")