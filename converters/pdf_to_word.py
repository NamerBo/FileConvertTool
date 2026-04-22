import os
from pathlib import Path
from PyQt5.QtWidgets import QFileDialog, QMessageBox
from docx import Document
from docx.shared import Pt
import fitz


class PdfToWordConverter:
    @staticmethod
    def select_file(title="选择PDF文件"):
        return QFileDialog.getOpenFileName(None, title, "", "PDF Files (*.pdf);;All Files (*)")[0]
    
    @staticmethod
    def select_folder(title="选择文件夹"):
        return QFileDialog.getExistingDirectory(None, title)
    
    def convert(self, single=True):
        if single:
            file_path = self.select_file("选择PDF文件")
            if not file_path:
                return
            output_path = os.path.join(os.path.dirname(file_path), Path(file_path).stem + '.docx')
        else:
            folder_path = self.select_folder("选择包含PDF文件的文件夹")
            if not folder_path:
                return
            output_path = folder_path
        
        try:
            if not single:
                files = [f for f in os.listdir(folder_path) if f.lower().endswith('.pdf')]
                count = 0
                for f in files:
                    try:
                        pdf_doc = fitz.open(os.path.join(folder_path, f))
                        doc = Document()
                        for page_num in range(len(pdf_doc)):
                            page = pdf_doc[page_num]
                            text = page.get_text("text")
                            lines = text.split('\n')
                            for line in lines:
                                if line.strip():
                                    p = doc.add_paragraph(line)
                                    for run in p.runs:
                                        run.font.size = Pt(12)
                        out_path = os.path.join(output_path, Path(f).stem + '.docx')
                        pdf_doc.close()
                        doc.save(out_path)
                        if os.path.exists(out_path):
                            count += 1
                    except:
                        continue
                return count > 0, f"已转换 {count} 个文件"
            else:
                doc = Document()
                pdf_doc = fitz.open(file_path)
                
                for page_num in range(len(pdf_doc)):
                    page = pdf_doc[page_num]
                    text = page.get_text("text")
                    lines = text.split('\n')
                    for line in lines:
                        if line.strip():
                            p = doc.add_paragraph(line)
                            for run in p.runs:
                                run.font.size = Pt(12)
                
                pdf_doc.close()
                doc.save(output_path)
                return os.path.exists(output_path), "PDF转Word完成！"
        except Exception as e:
            return False, f"转换失败: {str(e)}"