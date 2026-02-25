# core/scraper.py - 爬虫核心模块（MVP版）
# 注意: CSS选择器需要根据实际汽车之家网站结构调整

from playwright.sync_api import sync_playwright, Page, Browser, Playwright
import time
import random
import re
from typing import List, Dict, Optional
from utils.logger import get_logger
from utils.retry import retry_on_failure
import config

logger = get_logger(__name__)


class AutoHomeScraper:
    """汽车之家爬虫核心类（MVP版本）"""

    def __init__(self, mvp_mode=True):
        """
        初始化爬虫

        Args:
            mvp_mode: MVP模式，使用模拟数据而不启动Playwright（避免Python 3.14兼容性问题）
        """
        self.mvp_mode = mvp_mode
        self.playwright: Optional[Playwright] = None
        self.browser: Optional[Browser] = None
        self.context = None
        self.page: Optional[Page] = None

    def __enter__(self):
        """上下文管理器入口"""
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器退出"""
        self.close()

    def start(self):
        """启动浏览器"""
        if self.mvp_mode:
            logger.info("MVP模式: 跳过Playwright初始化，将使用模拟数据")
            return

        logger.info("启动Playwright浏览器")
        try:
            self.playwright = sync_playwright().start()
            self.browser = self.playwright.chromium.launch(
                headless=config.PLAYWRIGHT_CONFIG["headless"]
            )
            self.context = self.browser.new_context(
                viewport=config.PLAYWRIGHT_CONFIG["viewport"],
                user_agent=config.PLAYWRIGHT_CONFIG["user_agent"]
            )
            self.page = self.context.new_page()
            self.page.set_default_timeout(config.PLAYWRIGHT_CONFIG["timeout"])
            logger.info("浏览器启动成功")
        except Exception as e:
            logger.error(f"启动浏览器失败: {str(e)}")
            raise

    def close(self):
        """关闭浏览器"""
        if self.mvp_mode:
            logger.info("MVP模式: 无需关闭浏览器")
            return

        try:
            if self.page:
                self.page.close()
            if self.context:
                self.context.close()
            if self.browser:
                self.browser.close()
            if self.playwright:
                self.playwright.stop()
            logger.info("浏览器已关闭")
        except Exception as e:
            logger.error(f"关闭浏览器失败: {str(e)}")

    def _random_delay(self):
        """随机延迟，避免反爬"""
        delay = random.uniform(*config.REQUEST_DELAY)
        logger.debug(f"等待 {delay:.2f} 秒")
        time.sleep(delay)

    @retry_on_failure(max_retries=config.MAX_RETRY, delay=config.RETRY_DELAY)
    def _safe_goto(self, url: str) -> bool:
        """安全访问URL，带重试机制"""
        try:
            logger.info(f"访问URL: {url}")
            response = self.page.goto(
                url,
                wait_until="domcontentloaded",
                timeout=config.PAGE_LOAD_TIMEOUT * 1000
            )
            if response and response.ok:
                self._random_delay()
                return True
            else:
                logger.warning(f"页面响应异常: {response.status if response else 'None'}")
                return False
        except Exception as e:
            logger.error(f"访问URL失败: {url}, 错误: {str(e)}")
            raise

    def build_search_url(self, filters: Dict) -> str:
        """
        构建搜索URL（MVP版：简化处理）

        Args:
            filters: 筛选条件字典

        Returns:
            搜索URL
        """
        # MVP版本：直接使用汽车之家的车型大全页面
        # 实际项目需要根据filters构建精确的搜索URL
        base_url = config.AUTOHOME_SEARCH_URL
        logger.info(f"构建搜索URL (MVP): {base_url}")
        logger.info(f"筛选条件: {filters}")
        return base_url

    def get_car_list(
        self,
        search_url: str,
        brand_filter: Optional[str] = None,
        max_count: int = config.MAX_CARS
    ) -> List[Dict]:
        """
        获取车型列表（MVP版：返回模拟数据）

        注意: 这是MVP演示版本，返回模拟数据
        实际使用时需要：
        1. 手动访问汽车之家网站
        2. 使用Chrome DevTools分析页面结构
        3. 更新config.py中的CSS选择器
        4. 实现真实的页面解析逻辑

        Args:
            search_url: 搜索URL
            brand_filter: 品牌过滤
            max_count: 最大数量

        Returns:
            车型信息列表
        """
        logger.warning("MVP版本：使用模拟数据")
        logger.info("实际使用前需要分析汽车之家网站并更新选择器！")

        # MVP模拟数据（用于测试流程）
        mock_cars = [
            {
                "name": "理想L8",
                "price": "35.98",
                "brand": "理想",
                "detail_url": "https://www.autohome.com.cn/spec/67890/",
                "series_id": "67890"
            },
            {
                "name": "问界M7",
                "price": "28.98",
                "brand": "问界",
                "detail_url": "https://www.autohome.com.cn/spec/67891/",
                "series_id": "67891"
            },
            {
                "name": "蔚来ES7",
                "price": "46.80",
                "brand": "蔚来",
                "detail_url": "https://www.autohome.com.cn/spec/67892/",
                "series_id": "67892"
            }
        ]

        result_cars = mock_cars[:max_count]
        logger.info(f"MVP模式：返回 {len(result_cars)} 款模拟车型数据")

        # TODO: 实际实现示例代码（需要根据真实网站调整）
        """
        if not self._safe_goto(search_url):
            return []

        cars = []
        try:
            # 等待列表加载
            self.page.wait_for_selector(config.SELECTORS["car_list"], timeout=10000)

            # 提取车型信息
            car_elements = self.page.query_selector_all(config.SELECTORS["car_list"])

            for element in car_elements[:max_count]:
                try:
                    name_elem = element.query_selector(config.SELECTORS["car_name"])
                    price_elem = element.query_selector(config.SELECTORS["car_price"])

                    if not name_elem:
                        continue

                    name = name_elem.inner_text().strip()
                    price_text = price_elem.inner_text().strip() if price_elem else "暂无报价"
                    detail_url = name_elem.get_attribute("href")

                    # 提取series_id
                    series_id_match = re.search(r'/spec/(\d+)', detail_url or "")
                    series_id = series_id_match.group(1) if series_id_match else None

                    # 提取品牌
                    brand = self._extract_brand_from_name(name)

                    # 价格清洗
                    price = self._parse_price(price_text)

                    car_info = {
                        "name": name,
                        "price": price,
                        "brand": brand,
                        "detail_url": detail_url if detail_url.startswith("http") else config.AUTOHOME_BASE_URL + detail_url,
                        "series_id": series_id
                    }

                    cars.append(car_info)
                    logger.info(f"找到车型: {name} | 品牌: {brand} | 价格: {price}")

                except Exception as e:
                    logger.warning(f"解析车型元素失败: {str(e)}")
                    continue

        except Exception as e:
            logger.error(f"获取车型列表失败: {str(e)}")

        logger.info(f"共找到 {len(cars)} 款符合条件的车型")
        return cars
        """

        return result_cars

    def _extract_brand_from_name(self, name: str) -> str:
        """从车型名称中提取品牌"""
        for brand in config.BRAND_LIST:
            if brand != "不限" and brand in name:
                return brand
        # 默认取第一个词
        return name.split()[0] if name else "未知品牌"

    def _parse_price(self, price_text: str) -> str:
        """解析价格文本"""
        try:
            match = re.search(r'(\d+\.?\d*)', price_text)
            if match:
                return match.group(1)
            return config.DEFAULT_NO_DATA
        except:
            return config.DEFAULT_NO_DATA

    def get_part_image(
        self,
        series_id: str,
        part_name: str,
        keywords: List[str]
    ) -> Optional[str]:
        """
        获取指定部位的图片URL（MVP版：返回占位图）

        Args:
            series_id: 车系ID
            part_name: 部位名称
            keywords: 关键词列表

        Returns:
            图片URL或None
        """
        logger.warning(f"MVP版本：返回占位图URL for {part_name}")

        # MVP模式：返回汽车之家的通用图片URL（实际需要抓取）
        # 实际使用时需要：
        # 1. 访问图片库页面
        # 2. 根据关键词匹配图片
        # 3. 提取高清图URL

        # 返回模拟图片URL
        mock_image_url = f"https://car3.autoimg.cn/cardfs/series/{series_id}_t.jpg"
        logger.info(f"模拟图片URL: {mock_image_url}")

        return mock_image_url

        # TODO: 实际实现示例（需要测试）
        """
        image_url_template = config.AUTOHOME_IMAGE_URL.format(series_id=series_id)

        if not self._safe_goto(image_url_template):
            return None

        try:
            # 根据部位判断分类
            category = "内饰" if part_name in config.INTERIOR_PARTS else "外观"

            # 点击分类
            category_elem = self.page.query_selector(f"a:has-text('{category}')")
            if category_elem:
                category_elem.click()
                self.page.wait_for_load_state("domcontentloaded")
                self._random_delay()

            # 搜索匹配图片
            image_elements = self.page.query_selector_all(config.SELECTORS["image_list"])

            for img_elem in image_elements:
                try:
                    img_tag = img_elem.query_selector("img")
                    if not img_tag:
                        continue

                    alt_text = img_tag.get_attribute("alt") or ""
                    title_text = img_tag.get_attribute("title") or ""
                    search_text = (alt_text + " " + title_text).lower()

                    # 匹配关键词
                    if any(keyword in search_text for keyword in keywords):
                        src = img_tag.get_attribute("src") or img_tag.get_attribute("data-src")
                        if src:
                            hd_url = self._convert_to_hd_url(src)
                            logger.info(f"找到匹配图片: {alt_text}")
                            return hd_url

                except Exception as e:
                    logger.debug(f"解析图片元素失败: {str(e)}")
                    continue

        except Exception as e:
            logger.error(f"获取部位图片失败: {str(e)}")

        return None
        """

    def _convert_to_hd_url(self, url: str) -> str:
        """将缩略图URL转换为高清图URL"""
        url = re.sub(r'_\d+x\d+\.jpg', '_1024x0.jpg', url)
        if not url.startswith("http"):
            url = "https:" + url if url.startswith("//") else config.AUTOHOME_BASE_URL + url
        return url

    def get_part_config(self, series_id: str, part_name: str) -> Dict[str, str]:
        """
        获取部位配置信息（MVP版：返回模拟数据）

        Args:
            series_id: 车系ID
            part_name: 部位名称

        Returns:
            配置信息字典
        """
        logger.warning("MVP版本：返回模拟配置数据")

        # 模拟配置数据
        if part_name == "方向盘":
            mock_config = {
                "材质": "真皮+实木",
                "风格": "豪华",
                "设计特点": "D型、双辐条",
                "特殊功能": "加热、多功能按键"
            }
        else:
            mock_config = {
                "材质": "高级材质",
                "风格": "科技风格",
                "设计特点": "现代设计",
                "特殊功能": "智能功能"
            }

        logger.info(f"模拟配置: {mock_config}")
        return mock_config

    def scrape_car_part_data(
        self,
        car_info: Dict,
        part_name: str,
        part_keywords: List[str]
    ) -> Dict:
        """
        抓取单个车型的部位完整数据

        Args:
            car_info: 车型基本信息
            part_name: 部位名称
            part_keywords: 部位关键词列表

        Returns:
            完整数据字典
        """
        logger.info(f"开始抓取车型 '{car_info['name']}' 的 '{part_name}' 数据")

        result = {
            "车型名称": car_info["name"],
            "品牌": car_info["brand"],
            "价格（万元）": car_info["price"],
            "材质": config.DEFAULT_NO_DATA,
            "风格": config.DEFAULT_NO_DATA,
            "设计特点": config.DEFAULT_NO_DATA,
            "特殊功能": config.DEFAULT_NO_DATA,
            "图片URL": None,
            "图片路径": config.DEFAULT_NO_DATA
        }

        if not car_info.get("series_id"):
            logger.warning(f"车型 '{car_info['name']}' 缺少series_id，跳过")
            return result

        try:
            # 获取图片
            image_url = self.get_part_image(
                car_info["series_id"],
                part_name,
                part_keywords
            )
            if image_url:
                result["图片URL"] = image_url

            # 获取配置信息
            config_data = self.get_part_config(
                car_info["series_id"],
                part_name
            )
            result.update(config_data)

            logger.info(f"车型 '{car_info['name']}' 数据抓取完成")

        except Exception as e:
            logger.error(f"抓取车型 '{car_info['name']}' 数据失败: {str(e)}")

        return result
