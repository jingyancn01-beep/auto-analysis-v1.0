# core/scraper_real_v2.py - 真实爬虫V2版本（Selenium）
# 策略：使用Selenium渲染JavaScript，从品牌价格页提取车系信息

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import time
import random
import re
from typing import List, Dict, Optional
from utils.logger import get_logger
from utils.retry import retry_on_failure
import config

logger = get_logger(__name__)


class AutoHomeScraperRealV2:
    """汽车之家真实爬虫类V2 - 使用Selenium"""

    def __init__(self):
        """初始化爬虫"""
        self.driver: Optional[webdriver.Chrome] = None

    def __enter__(self):
        """上下文管理器入口"""
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器退出"""
        self.close()

    def start(self):
        """启动Selenium浏览器"""
        try:
            logger.info("启动Selenium Chrome浏览器...")

            # 配置Chrome选项
            chrome_options = Options()
            chrome_options.add_argument('--headless')  # 无头模式
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--window-size=1920,1080')
            chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')

            # 禁用自动化标志
            chrome_options.add_experimental_option('excludeSwitches', ['enable-automation'])
            chrome_options.add_experimental_option('useAutomationExtension', False)

            # 使用webdriver-manager自动管理ChromeDriver
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)

            # 执行CDP命令隐藏webdriver特征
            self.driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
                'source': '''
                    Object.defineProperty(navigator, 'webdriver', {
                        get: () => undefined
                    })
                '''
            })

            logger.info("Selenium浏览器启动成功")

        except Exception as e:
            logger.error(f"启动Selenium失败: {str(e)}")
            raise

    def close(self):
        """关闭浏览器"""
        try:
            if self.driver:
                self.driver.quit()
                logger.info("Selenium浏览器已关闭")
        except Exception as e:
            logger.error(f"关闭浏览器失败: {str(e)}")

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
            self.driver.get(url)

            # 等待页面加载（等待body元素出现）
            WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )

            # 额外等待确保动态内容加载
            time.sleep(2)

            # 获取页面源码
            page_source = self.driver.page_source
            soup = BeautifulSoup(page_source, 'html.parser')

            self._random_delay()
            return soup

        except Exception as e:
            logger.error(f"请求失败: {str(e)}")
            raise

    def build_search_url(self, filters: dict) -> str:
        """构建搜索URL - 使用品牌价格页面"""
        # 使用比亚迪品牌页面作为默认（ID: 75）
        # 这个页面返回该品牌的所有车系，数据较多且稳定
        base_url = "https://car.autohome.com.cn/price/brand-75.html"
        logger.info(f"使用品牌价格页URL: {base_url} (比亚迪)")
        return base_url

    @retry_on_failure(max_retries=config.MAX_RETRY, delay=config.RETRY_DELAY)
    def get_car_list(self, search_url: str, brand_filter: str = None, max_count: int = 15) -> List[Dict]:
        """
        获取车系列表（作为车型）

        新策略：
        1. 使用Selenium访问品牌价格页
        2. 从价格链接周围提取车系信息
        3. 将车系当作"车型"返回

        Args:
            search_url: 搜索URL
            brand_filter: 品牌过滤（暂不支持）
            max_count: 最大数量

        Returns:
            车系信息列表
        """
        logger.info(f"开始获取车系列表，最大数量: {max_count}")

        soup = self._safe_get(search_url)
        if not soup:
            logger.error("无法获取搜索页面")
            return []

        cars = []

        try:
            # 新策略：从价格链接周围提取车系信息
            # 价格链接格式：/price/series-{ID}.html
            price_links = soup.find_all('a', href=re.compile(r'/price/series-\d+\.html'))
            logger.info(f"找到 {len(price_links)} 个价格链接")

            # 去重（同一车系可能有多个链接）
            seen_ids = set()

            for link in price_links:
                if len(cars) >= max_count:
                    break

                # 提取series_id
                href = link.get('href', '')
                series_match = re.search(r'series-(\d+)', href)
                if not series_match:
                    continue

                series_id = series_match.group(1)

                # 去重
                if series_id in seen_ids:
                    continue
                seen_ids.add(series_id)

                # 从父元素(<dd>)直接提取车系名称
                parent = link.parent
                if not parent or parent.name != 'dd':
                    continue

                # 父元素<dd>的文本就是车系名称，格式如："海豹07 EV(1)"
                series_text = parent.get_text(strip=True)

                # 移除括号中的数字，如"(1)", "(21)"
                series_name = re.sub(r'\(\d+\)', '', series_text).strip()

                if not series_name or len(series_name) < 2:
                    logger.debug(f"跳过无效车系名称: {series_name}")
                    continue

                # 跳过非车系链接（品牌链接等）
                if any(keyword in series_name for keyword in ['查看', '更多', '全部', '首页', '比亚迪']):
                    continue

                # 尝试从同级元素或附近找价格信息
                # 价格通常在详情页，这里暂时使用"待查询"
                price = "待查询"

                # 构建车系详情URL
                series_url = f"https://www.autohome.com.cn/series/{series_id}/"

                # 提取品牌（当前在比亚迪品牌页，所以品牌固定为比亚迪）
                brand = "比亚迪"

                car_info = {
                    "name": series_name,
                    "price": price,
                    "brand": brand,
                    "detail_url": series_url,
                    "series_id": series_id
                }

                cars.append(car_info)
                logger.info(f"添加车系 [{len(cars)}/{max_count}]: {series_name} (ID: {series_id}) - {price}")

            logger.info(f"成功获取 {len(cars)} 个车系")
            return cars

        except Exception as e:
            logger.error(f"获取车型列表失败: {str(e)}")
            return []

    @retry_on_failure(max_retries=config.MAX_RETRY, delay=config.RETRY_DELAY)
    def get_part_image(self, series_id: str, part_name: str, keywords: List[str]) -> Optional[str]:
        """获取指定部位的图片URL"""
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
            # 查找包含关键词的图片
            for keyword in keywords:
                images = soup.find_all('img', alt=re.compile(keyword, re.I)) or \
                        soup.find_all('img', title=re.compile(keyword, re.I))

                if images:
                    img_url = images[0].get('src') or images[0].get('data-src')
                    if img_url:
                        if not img_url.startswith('http'):
                            img_url = f"https:{img_url}"

                        # 替换为高清版本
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
        """从配置页面获取部位信息"""
        if not series_id:
            return {
                "材质": config.DEFAULT_NO_DATA,
                "风格": config.DEFAULT_NO_DATA,
                "设计特点": config.DEFAULT_NO_DATA,
                "特殊功能": config.DEFAULT_NO_DATA
            }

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
            config_table = soup.find('table', class_='config-table') or soup.find('div', class_='config-cont')
            if not config_table:
                logger.warning("未找到配置表格")
                return result

            rows = config_table.find_all('tr')
            for row in rows:
                cells = row.find_all(['td', 'th'])
                if len(cells) < 2:
                    continue

                label = cells[0].get_text(strip=True)
                value = cells[1].get_text(strip=True) if len(cells) > 1 else ""

                # 匹配材质
                if any(k in label for k in ['材质', '材料']):
                    if any(kw in label for kw in keywords):
                        result["材质"] = value

                # 匹配功能
                if any(k in label for k in ['功能', '配置']):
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
        """抓取单个车系的指定部位数据"""
        logger.info(f"开始抓取 {car_info['name']} 的 {part_name} 数据")

        try:
            # 尝试从系列页获取汽车主图
            image_url = self._get_car_main_image(car_info.get('series_id'))

            # 整合数据
            result = {
                "车型名称": car_info['name'],
                "品牌": car_info['brand'],
                "价格（万元）": car_info['price'],
                "材质": "[功能开发中] 需访问详情页",
                "风格": "[功能开发中] 需访问详情页",
                "设计特点": "[功能开发中] 需访问详情页",
                "特殊功能": "[功能开发中] 需访问详情页",
                "图片URL": image_url if image_url else f"https://www.autohome.com.cn/series/{car_info.get('series_id')}/",
                "图片路径": "[功能开发中] 图片下载功能"
            }

            logger.info(f"成功获取 {car_info['name']} 的基本信息和图片")
            return result

        except Exception as e:
            logger.error(f"抓取 {car_info['name']} 数据失败: {str(e)}")
            return {
                "车型名称": car_info['name'],
                "品牌": car_info['brand'],
                "价格（万元）": car_info['price'],
                "材质": config.DEFAULT_NO_DATA,
                "风格": config.DEFAULT_NO_DATA,
                "设计特点": config.DEFAULT_NO_DATA,
                "特殊功能": config.DEFAULT_NO_DATA,
                "图片URL": f"https://www.autohome.com.cn/series/{car_info.get('series_id')}/",
                "图片路径": config.DEFAULT_NO_DATA
            }

    def _get_car_main_image(self, series_id: str) -> Optional[str]:
        """从系列页获取汽车主图"""
        if not series_id:
            return None

        series_url = f"https://www.autohome.com.cn/series/{series_id}/"
        logger.info(f"访问系列页获取图片: {series_url}")

        try:
            # 使用Selenium直接访问
            self.driver.get(series_url)
            time.sleep(3)  # 等待页面加载

            # 查找所有图片元素
            from selenium.webdriver.common.by import By
            images = self.driver.find_elements(By.TAG_NAME, 'img')

            # 查找汽车主图（通常是最大的图片）
            main_image_url = None
            max_width = 0

            valid_urls = []
            for img in images:
                src = img.get_attribute('src') or ''
                data_src = img.get_attribute('data-src') or ''
                url = data_src if data_src else src

                if url and url.startswith('http'):
                    # 过滤小图标和无关图片
                    if any(x in url.lower() for x in ['icon', 'logo', 'arrow', 'close', 'question']):
                        continue
                    # 过滤过小的图片
                    if any(x in url for x in ['10x10', '16x16', '20x20', '32x32', '40x40', '50x50']):
                        continue
                    # 只保留autoimg.cn的图片
                    if 'autoimg.cn' in url or 'autohome.com.cn' in url:
                        valid_urls.append(url)

                        # 解析图片尺寸
                        width_match = re.search(r'_(\d+)x\d+', url)
                        if width_match:
                            width = int(width_match.group(1))
                            if width > max_width:
                                max_width = width
                                main_image_url = url

            # 如果没有找到带尺寸标记的图片，使用第一个有效图片
            if not main_image_url and valid_urls:
                # 选择较大的图片（通常在URL中包含宽度信息或520x0等）
                for url in valid_urls:
                    if '520x0' in url or '720x0' in url or '800x600' in url:
                        main_image_url = url
                        break
                if not main_image_url:
                    main_image_url = valid_urls[0]

            if main_image_url:
                # 尝试获取高清版本
                hd_url = re.sub(r'_\d+x\d+\.', '_720x800.', main_image_url)
                hd_url = re.sub(r'_\d+_\d+\.', '_720_800.', hd_url)
                logger.info(f"找到汽车主图: {hd_url[:100]}")
                return hd_url

            return None

        except Exception as e:
            logger.error(f"获取图片失败: {str(e)}")
            return None
