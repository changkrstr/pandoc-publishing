# -*- coding: utf-8 -*-
"""验证 pandoc 论文产物: docx → PDF(Word COM) → 检查交叉引用/图题/分页。

用法: python verify_docx_pdf.py paper.docx [out.pdf]
依赖: pip install pywin32 pymupdf(仅 Windows 需要 pywin32)
检查项:
  - 未替换的引用残留 @fig/@tbl
  - Undefined cross-reference
  - 英文图题残留 Figure/Table(中文配置缺失 figureTitle/tableTitle)
  - 前缀重复 图图/表表(正文误写 "图 @fig:x")
  - 图题与图体分页(图题所在页无图片)
退出码: 0 = 无问题, 1 = 有问题
"""
import os
import re
import sys

import win32com.client
import pymupdf


def main() -> int:
    docx_path = os.path.abspath(sys.argv[1])
    pdf_path = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else docx_path[:-5] + ".pdf"

    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False
    doc = word.Documents.Open(docx_path)
    doc.SaveAs(pdf_path, FileFormat=17)  # 17 = wdFormatPDF
    doc.Close(False)
    word.Quit()

    pdf = pymupdf.open(pdf_path)
    flat = re.sub(r"\s+", "", "\n".join(p.get_text() for p in pdf))

    issues = []
    if "@fig" in flat or "@tbl" in flat:
        issues.append("未替换的引用残留 @fig/@tbl(检查引用前是否缺空格)")
    if "Undefined" in flat:
        issues.append("Undefined cross-reference")
    if "Figure" in flat or "Table" in flat:
        issues.append("英文图题残留 Figure/Table(检查 figureTitle/tableTitle 配置)")
    if "图图" in flat or "表表" in flat:
        issues.append("前缀重复 图图/表表(正文误写 '图 @fig:x',应写 '(@fig:x)')")

    split = []
    for i, p in enumerate(pdf):
        txt = re.sub(r"\s+", "", p.get_text())
        for c in re.findall(r"图\d+[:：]", txt):
            if len(p.get_images(full=True)) == 0:
                split.append(f"{c} 在第{i+1}页但该页无图片(图体可能在上一页)")

    print(f"pages={pdf.page_count} "
          f"图题数={len(re.findall(r'图\d+[:：]', flat))} "
          f"表题数={len(re.findall(r'表\d+[:：]', flat))}")
    print("问题:", issues if issues else "无")
    print("图题分页:", split if split else "全部同页")
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
