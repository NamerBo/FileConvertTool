# 文件格式转换器

一个基于 PyQt5 的桌面文件格式转换工具，支持多种文件格式互转。

## 功能

- Word 转 PDF
- PDF 转 Word
- Word 转 Markdown
- Markdown 转 Word
- Word 转图片
- 图片 转 PDF

## 安装

```bash
pip install -r requirements.txt
```

## 运行

```bash
python main.py
```

## 依赖

- PyQt5
- python-docx
- PyPDF2
- Pillow
- pymupdf
- reportlab
- comtypes
- pywin32

## 注意

- Word 转 PDF 和 Word 转图片功能如果失败的话需要 Windows 系统并安装 Microsoft Word