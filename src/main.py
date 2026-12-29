import os
import sys

# Add project root to python path to allow direct execution
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.telegram_bot import GyanAIBot
from src.logger_config import setup_logger

logger = setup_logger(__name__)

def main():
    logger.info("Initializing GyanAI Application...")
    try:
        bot = GyanAIBot()
        bot.run()
    except Exception as e:
        logger.error(f"Failed to start application: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
