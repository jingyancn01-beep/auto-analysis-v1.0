# core/excel_generator.py - Excel生成模块（MVP版）

import pandas as pd
from pathlib import Path
from openpyxl import load_workbook
from openpyxl.styles import Font, Alignment, PatternFill
from utils.logger import get_logger
import config

logger = get_logger(__name__)


class ExcelGenerator:
    """Excel文件生成器"""

    def create_excel(self, data: pd.DataFrame, output_path: str):
        """
        创建Excel报告

        Args:
            data: 数据DataFrame
            output_path: 输出文件路径
        """
        try:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)

            # 写入Excel
            data.to_excel(output_path, index=False, engine="openpyxl")

            # 格式化
            self._format_excel(output_path)

            logger.info(f"Excel文件已生成: {output_path}")

        except Exception as e:
            logger.error(f"生成Excel失败: {str(e)}")
            raise

    def _format_excel(self, file_path: Path):
        """
        格式化Excel文件

        Args:
            file_path: Excel文件路径
        """
        try:
            wb = load_workbook(file_path)
            ws = wb.active

            # 设置标题行样式
            header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
            header_font = Font(bold=True, color="FFFFFF")

            for cell in ws[1]:
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = Alignment(horizontal="center", vertical="center")

            # 设置列宽
            for col_name, width in config.EXCEL_COLUMN_WIDTH.items():
                col_letter = self._get_column_letter(ws, col_name)
                if col_letter:
                    ws.column_dimensions[col_letter].width = width

            # 设置图片路径为超链接
            img_col_letter = self._get_column_letter(ws, "图片路径")
            if img_col_letter:
                for row in range(2, ws.max_row + 1):
                    cell = ws[f"{img_col_letter}{row}"]
                    if cell.value and cell.value != config.DEFAULT_NO_DATA:
                        cell.hyperlink = cell.value
                        cell.font = Font(color="0563C1", underline="single")

            # 冻结首行
            ws.freeze_panes = "A2"

            wb.save(file_path)
            logger.info(f"Excel格式化完成")

        except Exception as e:
            logger.error(f"格式化Excel失败: {str(e)}")

    def _get_column_letter(self, ws, column_name: str) -> str:
        """
        根据列名获取列字母

        Args:
            ws: 工作表对象
            column_name: 列名

        Returns:
            列字母（如'A', 'B'等）
        """
        for cell in ws[1]:
            if cell.value == column_name:
                return cell.column_letter
        return None
