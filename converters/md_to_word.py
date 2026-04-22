import os
import re
from pathlib import Path
from PyQt5.QtWidgets import QFileDialog
from docx import Document


class MdToWordConverter:
    @staticmethod
    def select_file(title="选择MD文件"):
        return QFileDialog.getOpenFileName(None, title, "", "MD Files (*.md);;All Files (*)")[0]
    
    @staticmethod
    def select_folder(title="选择文件夹"):
        return QFileDialog.getExistingDirectory(None, title)
    
    def convert(self, single=True):
        if single:
            file_path = self.select_file("选择MD文件")
            if not file_path:
                return
            output_path = os.path.join(os.path.dirname(file_path), Path(file_path).stem + '.docx')
        else:
            folder_path = self.select_folder("选择包含MD文件的文件夹")
            if not folder_path:
                return
            output_path = folder_path
        
        try:
            if not single:
                files = [f for f in os.listdir(folder_path) if f.lower().endswith('.md')]
                count = 0
                for f in files:
                    try:
                        doc = Document()
                        with open(os.path.join(folder_path, f), "r", encoding="utf-8") as inp:
                            md_content = inp.read()
                        lines = md_content.split("\n")
                        for line in lines:
                            line = line.strip()
                            if not line:
                                continue
                            if line.startswith("#"):
                                match = re.match(r"(#+)\s+(.*)", line)
                                if match:
                                    level = len(match.group(1))
                                    text = match.group(2)
                                    p = doc.add_paragraph(text)
                                    p.style = f"Heading {level}"
                                else:
                                    doc.add_paragraph(line)
                            else:
                                doc.add_paragraph(line)
                        out_path = os.path.join(output_path, Path(f).stem + '.docx')
                        doc.save(out_path)
                        if os.path.exists(out_path):
                            count += 1
                    except:
                        continue
                return count > 0, f"已转换 {count} 个文件"
            else:
                doc = Document()
                with open(file_path, "r", encoding="utf-8") as f:
                    md_content = f.read()
                lines = md_content.split("\n")
                for line in lines:
                    line = line.strip()
                    if not line:
                        continue
                    if line.startswith("#"):
                        match = re.match(r"(#+)\s+(.*)", line)
                        if match:
                            level = len(match.group(1))
                            text = match.group(2)
                            p = doc.add_paragraph(text)
                            p.style = f"Heading {level}"
                        else:
                            doc.add_paragraph(line)
                    else:
                        doc.add_paragraph(line)
                doc.save(output_path)
                return os.path.exists(output_path), "MD转Word完成！"
        except Exception as e:
            return False, f"转换失败: {str(e)}"