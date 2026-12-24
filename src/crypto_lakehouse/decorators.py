import logging
import time

logger = logging.getLogger(__name__)


def timed(func):
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        logger.info("%s took %s s", func.__name__, time.perf_counter() - start)
        return result
    return wrapper