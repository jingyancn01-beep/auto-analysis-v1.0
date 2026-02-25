# ui/part_selector.py - 部位选择组件（MVP版）

import streamlit as st
import config


def render_part_selector() -> list:
    """
    渲染部位选择区域

    Returns:
        选中的部位列表
    """
    st.markdown("### 部位选择")

    selected_parts = []

    # 使用tabs分组显示
    tab1, tab2, tab3 = st.tabs(["内饰部位", "外饰部位", "自定义"])

    with tab1:
        st.markdown("**选择内饰部位:**")
        cols = st.columns(3)
        for idx, part in enumerate(config.INTERIOR_PARTS.keys()):
            with cols[idx % 3]:
                if st.checkbox(part, key=f"int_{part}"):
                    selected_parts.append(part)

    with tab2:
        st.markdown("**选择外饰部位:**")
        cols = st.columns(3)
        for idx, part in enumerate(config.EXTERIOR_PARTS.keys()):
            with cols[idx % 3]:
                if st.checkbox(part, key=f"ext_{part}"):
                    selected_parts.append(part)

    with tab3:
        st.markdown("**输入自定义部位:**")
        custom_part = st.text_input(
            "自定义部位名称",
            placeholder="例如：换挡拨片、天窗",
            help="输入您想分析的其他部位"
        )
        if custom_part:
            selected_parts.append(custom_part)

    # MVP提示
    if len(selected_parts) > 1:
        st.info("MVP版本当前仅支持单个部位分析，将分析第一个选中的部位。")

    if selected_parts:
        st.success(f"已选择部位: {', '.join(selected_parts[:3])}")

    return selected_parts


def render_result_section():
    """渲染结果展示区域"""
    import pandas as pd

    st.markdown("### 分析结果")

    if "results" in st.session_state and st.session_state.results:
        # 显示数据预览
        df = pd.DataFrame(st.session_state.results)

        # 移除图片URL列（仅用于内部）
        if "图片URL" in df.columns:
            df = df.drop(columns=["图片URL"])

        st.dataframe(df, use_container_width=True)

        # 统计信息
        total = len(df)
        with_image = df[df["图片路径"] != config.DEFAULT_NO_DATA].shape[0]
        st.info(f"共分析 {total} 款车型，其中 {with_image} 款有图片")

        # 下载按钮
        if "output_file" in st.session_state and st.session_state.output_file:
            try:
                with open(st.session_state.output_file, "rb") as f:
                    st.download_button(
                        label="📥 下载完整分析报告（ZIP）",
                        data=f,
                        file_name=st.session_state.output_file.split("\\")[-1].split("/")[-1],
                        mime="application/zip",
                        type="primary",
                        use_container_width=True
                    )
            except Exception as e:
                st.error(f"无法读取输出文件: {str(e)}")
    else:
        st.info("暂无分析结果，请在左侧设置筛选条件并点击\"开始分析\"按钮。")
