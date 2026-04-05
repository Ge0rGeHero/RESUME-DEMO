import os
import re
from typing import Optional


class PDFParser:
    """PDF简历解析器，提取文本内容"""

    def __init__(self):
        try:
            import pdfplumber
            self.pdfplumber = pdfplumber
        except ImportError:
            raise ImportError("请先安装 pdfplumber: pip install pdfplumber")

    def extract_text(self, pdf_path: str) -> str:
        """
        从PDF文件中提取文本内容

        Args:
            pdf_path: PDF文件路径

        Returns:
            提取的文本内容
        """
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF文件不存在: {pdf_path}")

        text_parts = []

        try:
            with self.pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    # 提取页面文本
                    page_text = page.extract_text()
                    if page_text:
                        text_parts.append(page_text)

        except Exception as e:
            raise RuntimeError(f"PDF解析失败: {e}")

        # 合并所有页面文本
        full_text = "\n".join(text_parts)

        # 清理文本
        full_text = self._clean_text(full_text)

        return full_text

    def _clean_text(self, text: str) -> str:
        """
        清理提取的文本

        Args:
            text: 原始文本

        Returns:
            清理后的文本
        """
        # 移除多余的空白字符
        text = re.sub(r'\n\s*\n', '\n\n', text)

        # 统一中英文之间的空格
        text = re.sub(r'([a-zA-Z])([\u4e00-\u9fff])', r'\1 \2', text)
        text = re.sub(r'([\u4e00-\u9fff])([a-zA-Z])', r'\1 \2', text)

        return text.strip()

    def save_extracted_text(self, text: str, output_path: str):
        """
        保存提取的文本到文件

        Args:
            text: 文本内容
            output_path: 输出文件路径
        """
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(text)


def main():
    """测试函数"""
    import sys

    if len(sys.argv) < 2:
        print("使用方法: python pdf_parser.py <pdf文件路径>")
        return

    pdf_path = sys.argv[1]

    parser = PDFParser()

    print(f"正在解析 PDF: {pdf_path}")
    text = parser.extract_text(pdf_path)

    print("\n=== 提取的文本内容 ===")
    print(text)

    # 保存到文件
    output_dir = "results"
    output_path = os.path.join(output_dir, "resume_extracted.txt")
    parser.save_extracted_text(text, output_path)
    print(f"\n文本已保存至: {output_path}")


if __name__ == "__main__":
    main()
