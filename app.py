# app.py - 主应用入口（MVP版）

import asyncio
import sys
import platform

# 修复Windows + Python 3.14 + Playwright兼容性问题
if platform.system() == 'Windows':
    if sys.version_info >= (3, 14):
        # Python 3.14在Windows上需要设置WindowsSelectorEventLoopPolicy
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    else:
        # Python 3.8-3.13使用WindowsProactorEventLoopPolicy
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

import streamlit as st
from pathlib import Path
import zipfile
from datetime import datetime
import traceback

from core.scraper import AutoHomeScraper
from core.image_handler import ImageHandler
from core.excel_generator import ExcelGenerator
from core.data_processor import DataProcessor
from ui.filter_section import render_filter_section
from ui.part_selector import render_part_selector, render_result_section
from utils.logger import get_logger
import config

logger = get_logger(__name__)

# 页面配置
st.set_page_config(
    page_title="汽车竞品分析工具",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .mvp-warning {
        background-color: #fff3cd;
        border-left: 4px solid #ffc107;
        padding: 1rem;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# 初始化session_state
if "results" not in st.session_state:
    st.session_state.results = None
if "output_file" not in st.session_state:
    st.session_state.output_file = None


def main():
    """主应用入口"""

    # 标题
    st.markdown('<div class="main-header">🚗 汽车竞品分析工具 (MVP)</div>', unsafe_allow_html=True)

    # MVP提示
    st.markdown("""
    <div class="mvp-warning">
        <strong>⚠️ MVP演示版本提示：</strong><br>
        当前版本使用<b>模拟数据</b>进行演示。实际使用前需要：<br>
        1. 手动访问汽车之家网站并分析页面结构<br>
        2. 更新 config.py 中的 CSS 选择器<br>
        3. 在 core/scraper.py 中取消注释实际爬虫代码<br>
        4. 运行: <code>pip install -r requirements.txt && playwright install chromium</code>
    </div>
    """, unsafe_allow_html=True)

    # 侧边栏：筛选条件和部位选择
    with st.sidebar:
        filters = render_filter_section()
        st.markdown("---")
        selected_parts = render_part_selector()

    # 主区域
    col1, col2 = st.columns([3, 1])

    with col1:
        st.markdown("### 分析操作")

        if selected_parts:
            st.info(f"""
            **当前配置：**
            - 价格：{filters['price']}
            - 车型：{filters['car_type']}
            - 品牌：{filters['brand']}
            - 能源：{filters['energy']}
            - 部位：{selected_parts[0]} (MVP仅分析第一个)
            """)

        # 开始分析按钮
        if st.button("🚀 开始分析", type="primary", use_container_width=True):
            if not selected_parts:
                st.error("请至少选择一个分析部位！")
            else:
                run_analysis(filters, selected_parts)

    with col2:
        st.markdown("### 快速操作")

        if st.button("🔄 重置", use_container_width=True):
            st.session_state.clear()
            st.rerun()

        if st.button("📖 帮助", use_container_width=True):
            st.info("""
            **使用步骤：**
            1. 左侧设置筛选条件
            2. 选择要分析的部位
            3. 点击"开始分析"
            4. 等待完成后下载结果
            """)

    # 结果展示区
    st.markdown("---")
    render_result_section()


def run_analysis(filters: dict, selected_parts: list):
    """
    执行分析流程

    Args:
        filters: 筛选条件
        selected_parts: 选中的部位列表
    """
    # 创建进度条
    progress_bar = st.progress(0)
    status_text = st.empty()

    try:
        # Step 1: 初始化
        status_text.text("正在初始化爬虫...")
        progress_bar.progress(5)

        # Step 2: 获取车型列表
        with AutoHomeScraper() as scraper:
            status_text.text("正在搜索符合条件的车型...")
            search_url = scraper.build_search_url(filters)
            car_list = scraper.get_car_list(
                search_url,
                brand_filter=filters.get('brand'),
                max_count=config.MAX_CARS
            )

            if not car_list:
                st.error("未找到符合条件的车型！")
                progress_bar.empty()
                status_text.empty()
                return

            st.success(f"✅ 找到 {len(car_list)} 款车型")
            progress_bar.progress(20)

            # Step 3: 抓取数据
            part_name = selected_parts[0]  # MVP版本只取第一个
            part_keywords = config.ALL_PARTS.get(part_name, [part_name])

            all_results = []
            total_cars = len(car_list)

            for idx, car_info in enumerate(car_list):
                status_text.text(
                    f"正在抓取 {car_info['name']} 的 {part_name} 数据... ({idx+1}/{total_cars})"
                )

                try:
                    car_data = scraper.scrape_car_part_data(
                        car_info,
                        part_name,
                        part_keywords
                    )
                    all_results.append(car_data)

                except Exception as e:
                    logger.error(f"抓取车型 {car_info['name']} 失败: {str(e)}")
                    # 添加失败记录
                    all_results.append({
                        "车型名称": car_info['name'],
                        "品牌": car_info['brand'],
                        "价格（万元）": car_info['price'],
                        "材质": config.DEFAULT_NO_DATA,
                        "风格": config.DEFAULT_NO_DATA,
                        "设计特点": config.DEFAULT_NO_DATA,
                        "特殊功能": config.DEFAULT_NO_DATA,
                        "图片URL": None,
                        "图片路径": config.DEFAULT_NO_DATA
                    })

                progress_bar.progress(20 + int((idx + 1) / total_cars * 50))

        # Step 4: 下载图片
        status_text.text("正在下载图片...")
        image_handler = ImageHandler()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_dir = config.TEMP_DIR / f"analysis_{timestamp}"
        output_dir.mkdir(exist_ok=True)
        images_dir = output_dir / "images"
        images_dir.mkdir(exist_ok=True)

        for idx, result in enumerate(all_results):
            if result.get("图片URL"):
                try:
                    image_name = config.IMAGE_NAME_FORMAT.format(
                        car_name=result["车型名称"].replace(" ", "_").replace("/", "_"),
                        part_name=part_name
                    )
                    save_path = images_dir / image_name

                    if image_handler.download_image(result["图片URL"], str(save_path)):
                        result["图片路径"] = f"images/{image_name}"
                    else:
                        logger.warning(f"图片下载失败: {result['车型名称']}")

                except Exception as e:
                    logger.error(f"下载图片失败: {str(e)}")

            progress_bar.progress(70 + int((idx + 1) / len(all_results) * 20))

        # Step 5: 数据处理
        status_text.text("正在处理数据...")
        data_processor = DataProcessor()
        df = data_processor.clean_data(all_results)
        df = data_processor.validate_data(df)
        progress_bar.progress(90)

        # Step 6: 生成Excel
        status_text.text("正在生成Excel报告...")
        excel_generator = ExcelGenerator()
        excel_path = output_dir / f"竞品分析_{part_name}_{timestamp}.xlsx"

        excel_generator.create_excel(df, str(excel_path))
        progress_bar.progress(95)

        # Step 7: 打包为ZIP
        status_text.text("正在打包文件...")
        zip_path = config.OUTPUTS_DIR / f"竞品分析_{part_name}_{timestamp}.zip"

        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            zipf.write(excel_path, excel_path.name)
            for img_file in images_dir.glob("*.jpg"):
                zipf.write(img_file, f"images/{img_file.name}")

        progress_bar.progress(100)
        status_text.text("✅ 分析完成！")

        # 保存到session_state
        st.session_state.results = all_results
        st.session_state.output_file = str(zip_path)

        st.success(f"🎉 成功分析 {len(all_results)} 款车型！")
        st.balloons()

    except Exception as e:
        logger.error(f"分析失败: {str(e)}")
        logger.error(traceback.format_exc())
        st.error(f"❌ 分析过程中出现错误: {str(e)}")
        progress_bar.empty()
        status_text.empty()


if __name__ == "__main__":
    main()
