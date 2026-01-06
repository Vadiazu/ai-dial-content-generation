import asyncio
import time
from functools import wraps
from typing import Callable, Any, Coroutine, Tuple, Type


def retry_sync(tries: int = 3, delay: float = 1.0, backoff: float = 2.0, exceptions: Tuple[Type[Exception], ...] = (Exception,)):
    def decorator(fn: Callable[..., Any]):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            mtries, mdelay = tries, delay
            while mtries > 1:
                try:
                    return fn(*args, **kwargs)
                except exceptions as e:
                    print(f"Retryable error: {e}, retrying in {mdelay}s...")
                    time.sleep(mdelay)
                    mtries -= 1
                    mdelay *= backoff
            # final attempt
            return fn(*args, **kwargs)
        return wrapper
    return decorator


def retry_async(tries: int = 3, delay: float = 1.0, backoff: float = 2.0, exceptions: Tuple[Type[Exception], ...] = (Exception,)):
    def decorator(fn: Callable[..., Coroutine[Any, Any, Any]]):
        @wraps(fn)
        async def wrapper(*args, **kwargs):
            mtries, mdelay = tries, delay
            while mtries > 1:
                try:
                    return await fn(*args, **kwargs)
                except exceptions as e:
                    print(f"Retryable async error: {e}, retrying in {mdelay}s...")
                    await asyncio.sleep(mdelay)
                    mtries -= 1
                    mdelay *= backoff
            return await fn(*args, **kwargs)
        return wrapper
    return decorator