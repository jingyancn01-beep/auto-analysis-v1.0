# core/data_processor.py - 数据处理模块（MVP版）

import pandas as pd
from typing import List, Dict
from utils.logger import get_logger
import config

logger = get_logger(__name__)


class DataProcessor:
    """数据处理和清洗类"""

    def clean_data(self, raw_data: List[Dict]) -> pd.DataFrame:
        """
        清洗原始数据

        Args:
            raw_data: 原始数据列表

        Returns:
            清洗后的DataFrame
        """
        if not raw_data:
            logger.warning("没有数据需要清洗")
            return pd.DataFrame(columns=config.EXCEL_COLUMNS)

        df = pd.DataFrame(raw_data)

        # 确保所有必需列存在
        for col in config.EXCEL_COLUMNS:
            if col not in df.columns:
                df[col] = config.DEFAULT_NO_DATA

        # 重新排序列
        df = df[config.EXCEL_COLUMNS]

        # 数据清洗
        df = df.fillna(config.DEFAULT_NO_DATA)  # 填充缺失值
        df = df.drop_duplicates(subset=["车型名称"], keep="first")  # 去重

        logger.info(f"数据清洗完成: {len(df)} 条记录")
        return df

    def validate_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        验证数据完整性

        Args:
            df: 待验证的DataFrame

        Returns:
            验证后的DataFrame
        """
        if df.empty:
            logger.warning("数据为空")
            return df

        # 验证必填字段
        required_fields = ["车型名称", "品牌", "价格（万元）"]
        for field in required_fields:
            if field not in df.columns:
                logger.error(f"缺少必填字段: {field}")
                raise ValueError(f"缺少必填字段: {field}")

        # 统计数据完整性
        total_records = len(df)
        complete_records = df[df["图片路径"] != config.DEFAULT_NO_DATA].shape[0]
        logger.info(f"数据验证完成: 总计{total_records}条, 有图片{complete_records}条")

        return df
