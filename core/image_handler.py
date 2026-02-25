# core/image_handler.py - 图片下载和处理模块

import requests
from pathlib import Path
from PIL import Image
from typing import Optional
from utils.logger import get_logger
from utils.retry import retry_on_failure
import config

logger = get_logger(__name__)


class ImageHandler:
    """图片下载和处理类"""

    def __init__(self):
        self.timeout = config.IMAGE_TIMEOUT
        self.max_size = config.IMAGE_MAX_SIZE

    @retry_on_failure(max_retries=config.MAX_RETRY, delay=config.RETRY_DELAY)
    def download_image(self, url: str, save_path: str) -> bool:
        """
        下载图片到本地

        Args:
            url: 图片URL
            save_path: 保存路径

        Returns:
            bool: 下载是否成功
        """
        try:
            logger.info(f"下载图片: {url}")

            # 发送请求
            headers = {
                "User-Agent": config.PLAYWRIGHT_CONFIG["user_agent"],
                "Referer": config.AUTOHOME_BASE_URL
            }
            response = requests.get(
                url,
                headers=headers,
                timeout=self.timeout,
                stream=True
            )

            if not response.ok:
                logger.warning(f"图片下载失败: HTTP {response.status_code}")
                return False

            # 检查文件大小
            content_length = response.headers.get("Content-Length")
            if content_length and int(content_length) > self.max_size:
                logger.warning(f"图片过大({int(content_length)/1024/1024:.2f}MB)，跳过")
                return False

            # 保存图片
            save_path = Path(save_path)
            save_path.parent.mkdir(parents=True, exist_ok=True)

            with open(save_path, "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)

            # 验证图片
            if self.validate_image(str(save_path)):
                logger.info(f"图片已保存: {save_path}")
                return True
            else:
                logger.warning(f"图片验证失败，删除: {save_path}")
                save_path.unlink(missing_ok=True)
                return False

        except requests.exceptions.Timeout:
            logger.error(f"图片下载超时: {url}")
            raise
        except Exception as e:
            logger.error(f"图片下载失败: {url}, 错误: {str(e)}")
            raise

    def validate_image(self, file_path: str) -> bool:
        """
        验证图片文件完整性

        Args:
            file_path: 图片文件路径

        Returns:
            bool: 图片是否有效
        """
        try:
            with Image.open(file_path) as img:
                img.verify()  # 验证图片完整性
            return True
        except Exception as e:
            logger.error(f"图片验证失败: {file_path}, 错误: {str(e)}")
            return False

    def optimize_image(self, file_path: str, max_size_kb: int = 500) -> bool:
        """
        优化压缩图片（可选功能）

        Args:
            file_path: 图片文件路径
            max_size_kb: 目标最大大小（KB）

        Returns:
            bool: 优化是否成功
        """
        try:
            file_path = Path(file_path)

            # 检查当前大小
            current_size_kb = file_path.stat().st_size / 1024
            if current_size_kb <= max_size_kb:
                logger.debug(f"图片已符合大小要求: {current_size_kb:.2f}KB")
                return True

            logger.info(f"优化图片: {file_path.name} ({current_size_kb:.2f}KB -> {max_size_kb}KB)")

            # 打开并压缩图片
            with Image.open(file_path) as img:
                # 转换为RGB（移除透明通道）
                if img.mode in ("RGBA", "LA", "P"):
                    img = img.convert("RGB")

                # 逐步降低质量直到符合要求
                quality = 85
                while quality > 20:
                    temp_path = file_path.with_suffix(".tmp.jpg")
                    img.save(temp_path, "JPEG", quality=quality, optimize=True)

                    # 检查大小
                    new_size_kb = temp_path.stat().st_size / 1024
                    if new_size_kb <= max_size_kb:
                        # 替换原文件
                        temp_path.replace(file_path)
                        logger.info(f"图片优化成功: {new_size_kb:.2f}KB (质量={quality})")
                        return True

                    quality -= 5
                    temp_path.unlink(missing_ok=True)

                logger.warning(f"无法将图片优化到{max_size_kb}KB以内")
                return False

        except Exception as e:
            logger.error(f"图片优化失败: {file_path}, 错误: {str(e)}")
            return False

    def create_placeholder(self, save_path: str) -> bool:
        """
        创建占位图（当无法下载图片时）

        Args:
            save_path: 保存路径

        Returns:
            bool: 创建是否成功
        """
        try:
            save_path = Path(save_path)
            save_path.parent.mkdir(parents=True, exist_ok=True)

            # 创建简单的灰色占位图
            img = Image.new("RGB", (400, 300), color=(200, 200, 200))
            img.save(save_path, "JPEG")

            logger.info(f"已创建占位图: {save_path}")
            return True

        except Exception as e:
            logger.error(f"创建占位图失败: {str(e)}")
            return False
