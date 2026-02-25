# config.py - 汽车竞品分析工具配置文件

import os
from pathlib import Path

# ==================== 项目路径配置 ====================
BASE_DIR = Path(__file__).parent.absolute()
LOGS_DIR = BASE_DIR / "logs"
OUTPUTS_DIR = BASE_DIR / "outputs"
TEMP_DIR = BASE_DIR / "temp"

# 确保目录存在
for dir_path in [LOGS_DIR, OUTPUTS_DIR, TEMP_DIR]:
    dir_path.mkdir(exist_ok=True)

# ==================== 汽车之家网站配置 ====================
AUTOHOME_BASE_URL = "https://www.autohome.com.cn"

# 注意: 以下URL模板和选择器需要根据实际网站结构调整
# 这些是示例格式，实际使用前需要手动分析汽车之家网站
AUTOHOME_SEARCH_URL = "https://car.autohome.com.cn/price/list.html"
AUTOHOME_CAR_DETAIL_URL = "https://www.autohome.com.cn/spec/{series_id}/"
AUTOHOME_IMAGE_URL = "https://car.autohome.com.cn/pic/series/{series_id}.html"
AUTOHOME_CONFIG_URL = "https://car.autohome.com.cn/config/series/{series_id}.html"

# ==================== 筛选条件配置 ====================
# 价格区间
PRICE_RANGES = {
    "不限": "",
    "5万以下": "0-5",
    "5-10万": "5-10",
    "10-15万": "10-15",
    "15-20万": "15-20",
    "20-30万": "20-30",
    "30-50万": "30-50",
    "50-80万": "50-80",
    "80万以上": "80-0"
}

# 车型类型
CAR_TYPES = {
    "不限": "",
    "轿车": "sedan",
    "SUV": "suv",
    "MPV": "mpv",
    "跨界车": "crossover"
}

# 品牌类型（造车新势力示例）
BRAND_TYPES = {
    "不限": "",
    "造车新势力": ["蔚来", "理想", "小鹏", "问界", "零跑", "哪吒"],
    "传统车企": ["比亚迪", "吉利", "长安", "长城", "奇瑞", "广汽", "上汽"]
}

# 品牌列表（热门品牌）
BRAND_LIST = [
    "不限", "蔚来", "理想", "小鹏", "问界", "比亚迪", "特斯拉",
    "吉利", "长安", "长城", "奇瑞", "广汽", "上汽", "奥迪", "宝马",
    "奔驰", "保时捷", "丰田", "本田", "大众", "福特"
]

# 能源类型
ENERGY_TYPES = {
    "不限": "",
    "纯电": "ev",
    "插混": "phev",
    "增程": "reev",
    "燃油": "fuel"
}

# 上市时间
TIME_RANGES = {
    "不限": "",
    "近1年": "1year",
    "近2年": "2year"
}

# ==================== 车身部位配置 ====================
# 外饰部位及其关键词
EXTERIOR_PARTS = {
    "前保险杠": ["前保险杠", "前杠", "前脸"],
    "大灯": ["大灯", "前大灯", "头灯", "前照灯"],
    "后保险杠": ["后保险杠", "后杠", "尾杠"],
    "侧裙": ["侧裙", "车身侧裙", "侧包围"],
    "后视镜": ["后视镜", "外后视镜", "倒车镜"],
    "轮毂": ["轮毂", "轮圈", "车轮"],
    "尾灯": ["尾灯", "后尾灯", "后灯", "后组合灯"]
}

# 内饰部位及其关键词
INTERIOR_PARTS = {
    "方向盘": ["方向盘", "转向盘", "多功能方向盘"],
    "仪表盘(IP)": ["仪表盘", "仪表", "液晶仪表", "数字仪表"],
    "中控台(CNSL)": ["中控台", "中控", "控制台"],
    "一排座椅": ["前排座椅", "驾驶座", "主驾座椅", "一排座椅"],
    "二排座椅": ["后排座椅", "二排座椅", "后座"],
    "三排座椅": ["三排座椅", "第三排"],
    "后备箱": ["后备箱", "行李箱", "尾箱"],
    "照地灯": ["照地灯", "迎宾灯", "氛围灯"],
    "中控屏": ["中控屏", "中控大屏", "液晶屏", "显示屏"]
}

# 所有部位
ALL_PARTS = {**EXTERIOR_PARTS, **INTERIOR_PARTS}

# ==================== 爬虫配置 ====================
# Playwright浏览器配置
PLAYWRIGHT_CONFIG = {
    "headless": True,  # 无头模式
    "timeout": 30000,  # 超时时间（毫秒）
    "viewport": {"width": 1920, "height": 1080},
    "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

# 反爬虫策略
REQUEST_DELAY = (2, 3)  # 请求间隔（秒），随机范围
MAX_RETRY = 3  # 最大重试次数
RETRY_DELAY = 5  # 重试延迟（秒）
PAGE_LOAD_TIMEOUT = 30  # 页面加载超时（秒）

# 下载配置
MAX_CONCURRENT_DOWNLOADS = 3  # 最大并发下载数
IMAGE_TIMEOUT = 10  # 图片下载超时（秒）
IMAGE_MAX_SIZE = 5 * 1024 * 1024  # 图片最大大小（5MB）

# ==================== CSS选择器配置 ====================
# 重要: 这些选择器是示例，需要根据汽车之家实际网站结构调整
# 建议使用Chrome DevTools手动分析页面后更新这些选择器

SELECTORS = {
    # 搜索结果页
    "car_list": "ul.list-photo li",  # 车型列表
    "car_name": "h3 a",  # 车型名称
    "car_price": "span.price-num",  # 价格
    "car_link": "h3 a",  # 详情链接

    # 详情页
    "series_id": "div.subnav-title-name",  # 系列ID（从data属性提取）
    "brand_name": "div.subnav-title-name a",  # 品牌名称

    # 图片库页
    "image_categories": "div.athm-sub-nav__channel a",  # 图片分类
    "image_list": "ul.pic-list li",  # 图片列表
    "image_src": "img",  # 图片元素
    "image_title": "a",  # 图片标题

    # 配置页
    "config_table": "div.config-table",  # 配置表格
    "config_row": "tr",  # 表格行
    "config_key": "th",  # 配置项名称
    "config_value": "td"  # 配置项值
}

# 配置信息关键词映射
CONFIG_KEYWORDS = {
    "材质": ["材质", "材料", "皮质", "真皮", "仿皮", "织物", "塑料", "金属", "铝合金", "碳纤维", "Nappa", "翻毛皮"],
    "风格": ["风格", "设计风格", "运动", "豪华", "简约", "科技", "复古", "家族式"],
    "设计特点": ["设计", "造型", "线条", "曲面", "平底", "D型", "平面", "立体", "镀铬", "装饰", "双辐", "三辐", "四辐"],
    "特殊功能": ["功能", "加热", "通风", "按摩", "记忆", "电动", "自动", "感应", "氛围灯", "LED", "多功能", "换挡", "触控"]
}

# ==================== 输出配置 ====================
# Excel列配置
EXCEL_COLUMNS = [
    "车型名称",
    "品牌",
    "价格（万元）",
    "材质",
    "风格",
    "设计特点",
    "特殊功能",
    "图片路径"
]

# Excel列宽设置
EXCEL_COLUMN_WIDTH = {
    "车型名称": 25,
    "品牌": 15,
    "价格（万元）": 12,
    "材质": 20,
    "风格": 20,
    "设计特点": 30,
    "特殊功能": 30,
    "图片路径": 40
}

# 图片命名格式
IMAGE_NAME_FORMAT = "{car_name}_{part_name}.jpg"

# 默认值
DEFAULT_NO_DATA = "无数据"
DEFAULT_IMAGE_PLACEHOLDER = "images/placeholder.jpg"

# ==================== 限制配置 ====================
MAX_CARS = 15  # 最多抓取车型数
MIN_CARS = 1  # 最少需要的车型数
MAX_CUSTOM_PARTS = 5  # 最多自定义部位数

# ==================== 日志配置 ====================
LOG_FORMAT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
LOG_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
LOG_FILE = str(LOGS_DIR / "scraper.log")
LOG_LEVEL = "INFO"
LOG_MAX_BYTES = 10 * 1024 * 1024  # 10MB
LOG_BACKUP_COUNT = 5  # 保留5个备份日志
