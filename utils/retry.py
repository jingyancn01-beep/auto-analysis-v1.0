# utils/retry.py - 重试装饰器模块

import time
import functools
from typing import Tuple, Type
from utils.logger import get_logger

logger = get_logger(__name__)


def retry_on_failure(
    max_retries: int = 3,
    delay: int = 5,
    exceptions: Tuple[Type[Exception], ...] = (Exception,)
):
    """
    重试装饰器：当函数执行失败时自动重试

    Args:
        max_retries: 最大重试次数
        delay: 重试间隔（秒）
        exceptions: 需要捕获并重试的异常类型元组

    Returns:
        装饰器函数

    示例:
        @retry_on_failure(max_retries=3, delay=5)
        def fetch_data():
            # 可能失败的操作
            pass
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    if attempt == max_retries:
                        logger.error(
                            f"{func.__name__} 失败，已重试 {max_retries} 次: {str(e)}"
                        )
                        raise
                    else:
                        logger.warning(
                            f"{func.__name__} 第 {attempt} 次失败，{delay}秒后重试: {str(e)}"
                        )
                        time.sleep(delay)
            return None
        return wrapper
    return decorator
