import os
import re
from pathlib import Path
from PyQt5.QtWidgets import QFileDialog
from docx import Document


class WordToMdConverter:
    @staticmethod
    def select_file(title="选择Word文件"):
        return QFileDialog.getOpenFileName(None, title, "", "Word Files (*.docx);;All Files (*)")[0]
    
    @staticmethod
    def select_folder(title="选择文件夹"):
        return QFileDialog.getExistingDirectory(None, title)
    
    def convert(self, single=True):
        if single:
            file_path = self.select_file("选择Word文件")
            if not file_path:
                return
            output_path = os.path.join(os.path.dirname(file_path), Path(file_path).stem + '.md')
        else:
            folder_path = self.select_folder("选择包含Word文件的文件夹")
            if not folder_path:
                return
            output_path = folder_path
        
        try:
            if not single:
                files = [f for f in os.listdir(folder_path) if f.lower().endswith('.docx')]
                count = 0
                for f in files:
                    try:
                        doc = Document(os.path.join(folder_path, f))
                        md_content = ""
                        for paragraph in doc.paragraphs:
                            text = paragraph.text.strip()
                            if not text:
                                continue
                            style_name = paragraph.style.name if paragraph.style else ""
                            if style_name and "Heading" in style_name:
                                parts = style_name.replace("Heading", "")
                                level = int(parts) if parts.isdigit() else 1
                                md_content += "#" * level + " " + text + "\n\n"
                            else:
                                md_content += text + "\n\n"
                        out_path = os.path.join(output_path, Path(f).stem + '.md')
                        with open(out_path, "w", encoding="utf-8") as out:
                            out.write(md_content)
                        if os.path.exists(out_path):
                            count += 1
                    except:
                        continue
                return count > 0, f"已转换 {count} 个文件"
            else:
                doc = Document(file_path)
                md_content = ""
                for paragraph in doc.paragraphs:
                    text = paragraph.text.strip()
                    if not text:
                        continue
                    style_name = paragraph.style.name if paragraph.style else ""
                    if style_name and "Heading" in style_name:
                        parts = style_name.replace("Heading", "")
                        level = int(parts) if parts.isdigit() else 1
                        md_content += "#" * level + " " + text + "\n\n"
                    else:
                        md_content += text + "\n\n"
                with open(output_path, "w", encoding="utf-8") as f:
                    f.write(md_content)
                return os.path.exists(output_path), "Word转MD完成！"
        except Exception as e:
            return False, f"转换失败: {str(e)}"