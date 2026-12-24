import logging
import time
from functools import wraps

logger = logging.getLogger(__name__)


def timed(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        duration = round(time.perf_counter() - start, 2)
        logger.info("%s took %s s", func.__name__, duration)
        return result
    return wrapper