import os
import sys
from pathlib import Path
from PyQt5.QtWidgets import QFileDialog, QMessageBox


def _init_word_com():
    import pythoncom
    pythoncom.CoInitialize()
    from comtypes.client import CreateObject
    return CreateObject("Word.Application")


def _quit_word_com(word):
    import pythoncom
    word.Quit()
    pythoncom.CoUninitialize()


class WordToPdfConverter:
    @staticmethod
    def select_file(title="选择Word文件"):
        return QFileDialog.getOpenFileName(None, title, "", "Word Files (*.docx *.doc);;All Files (*)")[0]
    
    @staticmethod
    def select_folder(title="选择文件夹"):
        return QFileDialog.getExistingDirectory(None, title)
    
    def convert(self, single=True):
        if single:
            file_path = self.select_file("选择Word文件")
            if not file_path:
                return
            output_path = os.path.join(os.path.dirname(file_path), Path(file_path).stem + '.pdf')
        else:
            folder_path = self.select_folder("选择包含Word文件的文件夹")
            if not folder_path:
                return
        
        try:
            if not single:
                files = [f for f in os.listdir(folder_path) if f.lower().endswith(('.docx', '.doc')) and not f.startswith('~$')]
                count = 0
                for f in files:
                    try:
                        word = _init_word_com()
                        word.Visible = False
                        
                        abs_path = os.path.join(folder_path, f)
                        doc_w = word.Documents.Open(os.path.abspath(abs_path))
                        out_path = os.path.join(folder_path, Path(f).stem + '.pdf')
                        wdFormatPDF = 17
                        doc_w.SaveAs(out_path, FileFormat=wdFormatPDF)
                        doc_w.Close()
                        _quit_word_com(word)
                        
                        if os.path.exists(out_path):
                            count += 1
                    except Exception:
                        continue
                return count > 0, f"已转换 {count} 个文件"
            else:
                word = _init_word_com()
                word.Visible = False
                
                doc_w = word.Documents.Open(os.path.abspath(file_path))
                wdFormatPDF = 17
                doc_w.SaveAs(output_path, FileFormat=wdFormatPDF)
                doc_w.Close()
                _quit_word_com(word)
                
                return os.path.exists(output_path), "Word转PDF完成！"
        except Exception as e:
            return False, f"转换失败: {str(e)}"