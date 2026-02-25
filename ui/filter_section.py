# ui/filter_section.py - 筛选区组件（MVP版）

import streamlit as st
import config


def render_filter_section() -> dict:
    """
    渲染筛选条件区域

    Returns:
        筛选条件字典
    """
    st.markdown("### 筛选条件")

    # 基准车型（可选）
    baseline_car = st.text_input(
        "基准车型（可选）",
        placeholder="例如：理想L8",
        help="输入您要对标的车型名称"
    )

    # 使用列布局
    col1, col2 = st.columns(2)

    with col1:
        # 价格范围
        price = st.selectbox(
            "价格范围",
            options=list(config.PRICE_RANGES.keys()),
            index=0
        )

        # 车型类型
        car_type = st.selectbox(
            "车型类型",
            options=list(config.CAR_TYPES.keys()),
            index=0
        )

        # 能源类型
        energy = st.selectbox(
            "能源类型",
            options=list(config.ENERGY_TYPES.keys()),
            index=0
        )

    with col2:
        # 品牌
        brand = st.selectbox(
            "品牌",
            options=config.BRAND_LIST,
            index=0
        )

        # 上市时间
        time_range = st.selectbox(
            "上市时间",
            options=list(config.TIME_RANGES.keys()),
            index=0
        )

    return {
        "baseline_car": baseline_car,
        "price": price,
        "car_type": car_type,
        "brand": brand,
        "energy": energy,
        "time_range": time_range
    }
