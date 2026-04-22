import os
import tempfile
from pathlib import Path
from PyQt5.QtWidgets import QFileDialog
from PIL import Image
import fitz


def _init_word_com():
    import pythoncom
    pythoncom.CoInitialize()
    from comtypes.client import CreateObject
    return CreateObject("Word.Application")


def _quit_word_com(word):
    import pythoncom
    word.Quit()
    pythoncom.CoUninitialize()


class WordToImageConverter:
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
            output_folder = os.path.dirname(file_path)
        else:
            folder_path = self.select_folder("选择包含Word文件的文件夹")
            if not folder_path:
                return
            output_folder = folder_path
        
        try:
            if not single:
                files = [f for f in os.listdir(folder_path) if f.lower().endswith(('.docx', '.doc')) and not f.startswith('~$')]
                count = 0
                for f in files:
                    try:
                        temp_pdf = tempfile.NamedTemporaryFile(suffix='.pdf', delete=False)
                        temp_pdf.close()
                        temp_pdf_path = temp_pdf.name
                        
                        word = _init_word_com()
                        word.Visible = False
                        
                        abs_path = os.path.join(folder_path, f)
                        doc_w = word.Documents.Open(os.path.abspath(abs_path))
                        wdFormatPDF = 17
                        doc_w.SaveAs(temp_pdf_path, FileFormat=wdFormatPDF)
                        doc_w.Close()
                        _quit_word_com(word)
                        
                        pdf_doc = fitz.open(temp_pdf_path)
                        stem = Path(f).stem
                        for page_num in range(len(pdf_doc)):
                            page = pdf_doc[page_num]
                            pix = page.get_pixmap(dpi=200)
                            img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
                            img.save(os.path.join(output_folder, f"{stem}_page_{page_num + 1}.png"), dpi=(200, 200))
                        pdf_doc.close()
                        os.unlink(temp_pdf_path)
                        count += 1
                    except Exception:
                        continue
                return count > 0, f"已转换 {count} 个文件"
            else:
                temp_pdf = tempfile.NamedTemporaryFile(suffix='.pdf', delete=False)
                temp_pdf.close()
                temp_pdf_path = temp_pdf.name
                
                word = _init_word_com()
                word.Visible = False
                
                abs_path = os.path.abspath(file_path)
                doc_w = word.Documents.Open(abs_path)
                wdFormatPDF = 17
                doc_w.SaveAs(temp_pdf_path, FileFormat=wdFormatPDF)
                doc_w.Close()
                _quit_word_com(word)
                
                pdf_doc = fitz.open(temp_pdf_path)
                stem = Path(file_path).stem
                for page_num in range(len(pdf_doc)):
                    page = pdf_doc[page_num]
                    pix = page.get_pixmap(dpi=200)
                    img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
                    img.save(os.path.join(output_folder, f"{stem}_page_{page_num + 1}.png"), dpi=(200, 200))
                
                total_pages = len(pdf_doc)
                pdf_doc.close()
                os.unlink(temp_pdf_path)
                return total_pages > 0, f"已导出 {total_pages} 张图片"
        except Exception as e:
            return False, f"转换失败: {str(e)}"