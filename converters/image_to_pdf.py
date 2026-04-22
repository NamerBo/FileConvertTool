import os
import tempfile
from pathlib import Path
from PyQt5.QtWidgets import QFileDialog
from PIL import Image
import fitz


class ImageToPdfConverter:
    @staticmethod
    def select_files(title="选择图片文件"):
        return QFileDialog.getOpenFileNames(None, title, "", "Images (*.png *.jpg *.jpeg *.bmp *.gif);;All Files (*)")[0]
    
    @staticmethod
    def select_folder(title="选择文件夹"):
        return QFileDialog.getExistingDirectory(None, title)
    
    def convert(self, single=True):
        if single:
            file_paths = self.select_files("选择图片文件")
            if not file_paths:
                return
            output_path = os.path.join(os.path.dirname(file_paths[0]), "output.pdf")
        else:
            folder_path = self.select_folder("选择包含图片文件的文件夹")
            if not folder_path:
                return
        
        try:
            exts = ('.png', '.jpg', '.jpeg', '.bmp', '.gif')
            if single:
                images = file_paths
            else:
                images = [os.path.join(folder_path, f) for f in os.listdir(folder_path) 
                        if f.lower().endswith(exts)]
            
            if single:
                doc = fitz.open()
                for img_path in images:
                    img = Image.open(img_path)
                    if img.mode == 'RGBA':
                        img = img.convert('RGB')
                    elif img.mode != 'RGB':
                        img = img.convert('RGB')
                    
                    temp_img = tempfile.NamedTemporaryFile(suffix='.png', delete=False)
                    temp_img.close()
                    img.save(temp_img.name)
                    
                    page = doc.new_page(width=img.width / 72 * 96, height=img.height / 72 * 96)
                    page.insert_image(page.rect, filename=temp_img.name)
                    
                    os.unlink(temp_img.name)
                
                doc.save(output_path)
                doc.close()
                return os.path.exists(output_path), "图片转PDF完成！"
            else:
                count = 0
                for img_path in images:
                    try:
                        img = Image.open(img_path)
                        if img.mode == 'RGBA':
                            img = img.convert('RGB')
                        elif img.mode != 'RGB':
                            img = img.convert('RGB')
                        
                        temp_img = tempfile.NamedTemporaryFile(suffix='.png', delete=False)
                        temp_img.close()
                        img.save(temp_img.name)
                        
                        doc = fitz.open()
                        page = doc.new_page(width=img.width / 72 * 96, height=img.height / 72 * 96)
                        page.insert_image(page.rect, filename=temp_img.name)
                        
                        out_pdf = os.path.join(folder_path, Path(img_path).stem + '.pdf')
                        doc.save(out_pdf)
                        doc.close()
                        os.unlink(temp_img.name)
                        
                        if os.path.exists(out_pdf):
                            count += 1
                    except:
                        continue
                return count > 0, f"已转换 {count} 个文件"
        except Exception as e:
            return False, f"转换失败: {str(e)}"