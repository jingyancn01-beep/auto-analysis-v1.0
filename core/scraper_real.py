# core/scraper_real.py - 真实爬虫版本（使用requests + BeautifulSoup）
# 此版本从汽车之家网站真实抓取数据

import requests
from bs4 import BeautifulSoup
import time
import random
import re
from typing import List, Dict, Optional
from utils.logger import get_logger
from utils.retry import retry_on_failure
import config

logger = get_logger(__name__)


class AutoHomeScraperReal:
    """汽车之家真实爬虫类 - 使用requests"""

    def __init__(self):
        """初始化爬虫"""
        self.session = requests.Session()
        # 模拟真实浏览器请求头
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Cache-Control': 'max-age=0',
            'Referer': 'https://www.autohome.com.cn/'
        })

    def __enter__(self):
        """上下文管理器入口"""
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器退出"""
        self.close()

    def start(self):
        """启动会话"""
        logger.info("启动真实爬虫会话（requests）")

    def close(self):
        """关闭会话"""
        try:
            self.session.close()
            logger.info("爬虫会话已关闭")
        except Exception as e:
            logger.error(f"关闭会话失败: {str(e)}")

    def _random_delay(self):
        """随机延迟，避免反爬"""
        delay = random.uniform(*config.REQUEST_DELAY)
        logger.debug(f"等待 {delay:.2f} 秒")
        time.sleep(delay)

    @retry_on_failure(max_retries=config.MAX_RETRY, delay=config.RETRY_DELAY)
    def _safe_get(self, url: str, timeout=30) -> Optional[BeautifulSoup]:
        """安全访问URL，带重试机制"""
        try:
            logger.info(f"访问URL: {url}")
            response = self.session.get(url, timeout=timeout)
            response.raise_for_status()
            response.encoding = response.apparent_encoding

            soup = BeautifulSoup(response.text, 'html.parser')
            self._random_delay()
            return soup

        except requests.RequestException as e:
            logger.error(f"请求失败: {str(e)}")
            raise

    def build_search_url(self, filters: dict) -> str:
        """
        根据筛选条件构建搜索URL

        Args:
            filters: 筛选条件字典

        Returns:
            搜索URL
        """
        # 注意：汽车之家的URL结构可能不是简单的查询参数形式
        # 可能需要分析实际的URL模式后调整

        # 暂时使用基础URL进行测试
        base_url = "https://www.autohome.com.cn/car/"

        # TODO: 分析实际网站URL结构后，根据筛选条件构建正确的URL
        # 汽车之家可能使用路径式URL，如：
        # https://www.autohome.com.cn/car/0-0-0-0-0-0-0-0-0-0-0-0-0-0-0-0.html
        # 或其他格式

        logger.info(f"构建搜索URL（测试模式）: {base_url}")
        logger.warning("当前使用基础URL，未应用筛选条件。需要分析实际网站后更新URL构建逻辑。")
        return base_url

    @retry_on_failure(max_retries=config.MAX_RETRY, delay=config.RETRY_DELAY)
    def get_car_list(self, search_url: str, brand_filter: str = None, max_count: int = 15) -> List[Dict]:
        """
        获取符合条件的车型列表

        注意：此方法需要根据实际汽车之家网站结构调整选择器

        Args:
            search_url: 搜索URL
            brand_filter: 品牌过滤
            max_count: 最大数量

        Returns:
            车型信息列表
        """
        logger.info(f"开始获取车型列表，品牌筛选: {brand_filter}, 最大数量: {max_count}")

        soup = self._safe_get(search_url)
        if not soup:
            logger.error("无法获取搜索页面")
            return []

        cars = []

        try:
            # 汽车之家使用 brand-series__item 作为车系容器
            # 注意：这是车系（Series），不是具体车型（Model）
            car_items = soup.find_all(class_='brand-series__item', limit=max_count * 2)

            if not car_items:
                logger.warning("未找到车系列表，尝试其他选择器...")
                # 备选方案：查找所有包含spec链接的元素
                car_items = soup.find_all('a', href=re.compile(r'/(spec|series)/\d+'))
                logger.info(f"备选方案找到 {len(car_items)} 个链接")

            logger.info(f"找到 {len(car_items)} 个候选车系/车型")

            for item in car_items:
                if len(cars) >= max_count:
                    break

                try:
                    # 提取车型/车系名称
                    # 尝试多种可能的标签
                    name_elem = (item.find('h4') or
                                item.find('a') or
                                item.find(class_='name') or
                                item if item.name == 'a' else None)

                    if not name_elem:
                        continue

                    car_name = name_elem.get_text(strip=True)
                    if not car_name or len(car_name) < 2:
                        continue

                    logger.debug(f"处理车型: {car_name}")

                    # 提取价格
                    # 尝试多个可能的位置
                    price_elem = (item.find('span', class_='price') or
                                 item.find('div', class_='price') or
                                 item.find(class_='font-arial') or
                                 item.parent.find('span', class_='price') if item.parent else None)

                    if price_elem:
                        price_text = price_elem.get_text(strip=True)
                        # 提取数字部分，如 "35.98万" -> "35.98"
                        price_match = re.search(r'(\d+\.?\d*)', price_text)
                        price = price_match.group(1) if price_match else "未知"
                    else:
                        price = "未知"

                    # 提取品牌
                    # 尝试从车名中提取，或从属性中获取
                    brand_elem = item.find(class_='brand') or item.get('data-brand')
                    if brand_elem:
                        brand = brand_elem.get_text(strip=True) if hasattr(brand_elem, 'get_text') else brand_elem
                    else:
                        # 从车型名称中提取第一个词作为品牌
                        brand = car_name.split()[0] if car_name and ' ' in car_name else car_name[:2]

                    # 品牌过滤
                    if brand_filter and brand_filter != "不限":
                        if brand_filter not in brand:
                            logger.debug(f"品牌不匹配，跳过: {brand}")
                            continue

                    # 提取详情链接
                    link_elem = item.find('a', href=True) or (item if item.name == 'a' and item.get('href') else None)
                    if link_elem:
                        detail_url = link_elem['href']
                        if not detail_url.startswith('http'):
                            detail_url = f"https://www.autohome.com.cn{detail_url}"

                        # 从URL中提取series_id或spec_id
                        series_match = re.search(r'/(spec|series)/(\d+)', detail_url)
                        series_id = series_match.group(2) if series_match else None
                    else:
                        logger.warning(f"未找到链接: {car_name}")
                        detail_url = None
                        series_id = None

                    car_info = {
                        "name": car_name,
                        "price": price,
                        "brand": brand,
                        "detail_url": detail_url,
                        "series_id": series_id
                    }

                    cars.append(car_info)
                    logger.info(f"找到车型: {car_name} - {price}万 ({brand})")

                except Exception as e:
                    logger.warning(f"解析车型信息失败: {str(e)}")
                    continue

            logger.info(f"成功获取 {len(cars)} 款车型")
            return cars

        except Exception as e:
            logger.error(f"获取车型列表失败: {str(e)}")
            return []

    @retry_on_failure(max_retries=config.MAX_RETRY, delay=config.RETRY_DELAY)
    def get_part_image(self, series_id: str, part_name: str, keywords: List[str]) -> Optional[str]:
        """
        获取指定部位的图片URL

        Args:
            series_id: 车型ID
            part_name: 部位名称
            keywords: 搜索关键词列表

        Returns:
            图片URL或None
        """
        if not series_id:
            logger.warning("series_id为空，无法获取图片")
            return None

        # 构建图片库URL
        image_url = f"https://car.autohome.com.cn/pic/series/{series_id}.html"
        logger.info(f"访问图片库: {image_url}")

        soup = self._safe_get(image_url)
        if not soup:
            return None

        try:
            # TODO: 根据实际网站结构调整
            # 查找包含关键词的图片
            for keyword in keywords:
                # 查找图片元素（通常在img标签中，alt或title属性包含关键词）
                images = soup.find_all('img', alt=re.compile(keyword, re.I)) or \
                        soup.find_all('img', title=re.compile(keyword, re.I))

                if images:
                    img_url = images[0].get('src') or images[0].get('data-src')
                    if img_url:
                        # 转换为高清图URL
                        if not img_url.startswith('http'):
                            img_url = f"https:{img_url}"

                        # 替换为高清版本（通常是去掉尺寸后缀）
                        img_url = re.sub(r'_\d+x\d+\.', '_720x0.', img_url)

                        logger.info(f"找到 {part_name} 图片: {img_url}")
                        return img_url

            logger.warning(f"未找到 {part_name} 的图片")
            return None

        except Exception as e:
            logger.error(f"获取图片失败: {str(e)}")
            return None

    @retry_on_failure(max_retries=config.MAX_RETRY, delay=config.RETRY_DELAY)
    def get_part_config(self, series_id: str, part_name: str, keywords: List[str]) -> Dict:
        """
        从配置页面获取部位的材质、风格、功能信息

        Args:
            series_id: 车型ID
            part_name: 部位名称
            keywords: 搜索关键词

        Returns:
            配置信息字典
        """
        if not series_id:
            return {
                "材质": config.DEFAULT_NO_DATA,
                "风格": config.DEFAULT_NO_DATA,
                "设计特点": config.DEFAULT_NO_DATA,
                "特殊功能": config.DEFAULT_NO_DATA
            }

        # 构建配置页URL
        config_url = f"https://www.autohome.com.cn/spec/{series_id}/config.html"
        logger.info(f"访问配置页: {config_url}")

        soup = self._safe_get(config_url)
        if not soup:
            return {
                "材质": config.DEFAULT_NO_DATA,
                "风格": config.DEFAULT_NO_DATA,
                "设计特点": config.DEFAULT_NO_DATA,
                "特殊功能": config.DEFAULT_NO_DATA
            }

        result = {
            "材质": config.DEFAULT_NO_DATA,
            "风格": config.DEFAULT_NO_DATA,
            "设计特点": config.DEFAULT_NO_DATA,
            "特殊功能": config.DEFAULT_NO_DATA
        }

        try:
            # TODO: 根据实际网站结构调整
            # 查找配置表格
            config_table = soup.find('table', class_='config-table') or soup.find('div', class_='config-cont')
            if not config_table:
                logger.warning("未找到配置表格")
                return result

            # 遍历表格行，匹配关键词
            rows = config_table.find_all('tr')
            for row in rows:
                cells = row.find_all(['td', 'th'])
                if len(cells) < 2:
                    continue

                label = cells[0].get_text(strip=True)
                value = cells[1].get_text(strip=True) if len(cells) > 1 else ""

                # 匹配材质
                if any(k in label for k in ['材质', '材料', 'material']):
                    if any(kw in label for kw in keywords):
                        result["材质"] = value

                # 匹配风格
                if any(k in label for k in ['风格', '样式', 'style']):
                    result["风格"] = value

                # 匹配功能
                if any(k in label for k in ['功能', '配置', 'function']):
                    if any(kw in label for kw in keywords):
                        if result["特殊功能"] == config.DEFAULT_NO_DATA:
                            result["特殊功能"] = value
                        else:
                            result["特殊功能"] += f"; {value}"

            logger.info(f"获取 {part_name} 配置信息: {result}")
            return result

        except Exception as e:
            logger.error(f"获取配置信息失败: {str(e)}")
            return result

    def scrape_car_part_data(self, car_info: Dict, part_name: str, keywords: List[str]) -> Dict:
        """
        抓取单个车型的指定部位数据（整合方法）

        Args:
            car_info: 车型基本信息
            part_name: 部位名称
            keywords: 搜索关键词

        Returns:
            完整的车型部位数据
        """
        logger.info(f"开始抓取 {car_info['name']} 的 {part_name} 数据")

        try:
            # 获取图片
            image_url = self.get_part_image(
                car_info.get('series_id'),
                part_name,
                keywords
            )

            # 获取配置信息
            config_info = self.get_part_config(
                car_info.get('series_id'),
                part_name,
                keywords
            )

            # 整合数据
            result = {
                "车型名称": car_info['name'],
                "品牌": car_info['brand'],
                "价格（万元）": car_info['price'],
                "材质": config_info.get("材质", config.DEFAULT_NO_DATA),
                "风格": config_info.get("风格", config.DEFAULT_NO_DATA),
                "设计特点": config_info.get("设计特点", config.DEFAULT_NO_DATA),
                "特殊功能": config_info.get("特殊功能", config.DEFAULT_NO_DATA),
                "图片URL": image_url,
                "图片路径": config.DEFAULT_NO_DATA  # 将在下载后填充
            }

            logger.info(f"成功抓取 {car_info['name']} 的数据")
            return result

        except Exception as e:
            logger.error(f"抓取 {car_info['name']} 数据失败: {str(e)}")
            # 返回基础数据
            return {
                "车型名称": car_info['name'],
                "品牌": car_info['brand'],
                "价格（万元）": car_info['price'],
                "材质": config.DEFAULT_NO_DATA,
                "风格": config.DEFAULT_NO_DATA,
                "设计特点": config.DEFAULT_NO_DATA,
                "特殊功能": config.DEFAULT_NO_DATA,
                "图片URL": None,
                "图片路径": config.DEFAULT_NO_DATA
            }
