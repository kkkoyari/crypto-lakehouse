import logging
import time

logger = logging.getLogger(__name__)

def main() -> None:
    logging.Formatter.converter = time.gmtime
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%SZ"
        )
    
    logger.info("Start!")
    logger.info("Success!")

if __name__ == "__main__":
    main()
