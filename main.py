import os
import sys
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFileDialog, QMessageBox, QFrame, QGridLayout
)
from PyQt5.QtCore import Qt, QPropertyAnimation, QEasingCurve, QSize
from PyQt5.QtGui import QFont, QIcon, QPainter, QLinearGradient, QColor
from converters import (
    WordToPdfConverter,
    PdfToWordConverter,
    WordToMdConverter,
    MdToWordConverter,
    WordToImageConverter,
    ImageToPdfConverter,
)


class GradientFrame(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("gradientFrame")
        self._gradient = QLinearGradient()
    
    def paintEvent(self, event):
        painter = QPainter(self)
        gradient = QLinearGradient(0, 0, self.width(), self.height())
        gradient.setColorAt(0, QColor("#667eea"))
        gradient.setColorAt(1, QColor("#764ba2"))
        painter.fillRect(self.rect(), gradient)


class AnimatedButton(QPushButton):
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setCursor(Qt.PointingHandCursor)
        self._normal_color = "#6366f1"
        self._hover_color = "#4f46e5"
        self._pressed_color = "#4338ca"
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {self._normal_color};
                color: white;
                border: none;
                border-radius: 12px;
                padding: 14px 20px;
                font-size: 14px;
                font-weight: 500;
            }}
            QPushButton:hover {{
                background-color: {self._hover_color};
            }}
            QPushButton:pressed {{
                background-color: {self._pressed_color};
            }}
            QPushButton:disabled {{
                background-color: #cbd5e1;
                color: #94a3b8;
            }}
        """)
        
        self._animation = QPropertyAnimation(self, b"geometry")
        self._animation.setEasingCurve(QEasingCurve.OutCubic)
        self._animation.setDuration(100)
        
    def enterEvent(self, event):
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {self._hover_color};
                color: white;
                border: none;
                border-radius: 12px;
                padding: 14px 20px;
                font-size: 14px;
                font-weight: 500;
            }}
        """)
        super().enterEvent(event)
    
    def leaveEvent(self, event):
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {self._normal_color};
                color: white;
                border: none;
                border-radius: 12px;
                padding: 14px 20px;
                font-size: 14px;
                font-weight: 500;
            }}
            QPushButton:disabled {{
                background-color: #cbd5e1;
                color: #94a3b8;
            }}
        """)
        super().leaveEvent(event)


class IconButton(QPushButton):
    def __init__(self, icon_char, parent=None):
        super().__init__(icon_char, parent)
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedSize(48, 48)
        self.setStyleSheet("""
            QPushButton {
                background-color: #f1f5f9;
                color: #64748b;
                border: none;
                border-radius: 24px;
                font-size: 20px;
            }
            QPushButton:hover {
                background-color: #e2e8f0;
                color: #475569;
            }
        """)


class FileConverterApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("File Format Converter")
        self.setFixedSize(900, 600)
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f8fafc;
            }
        """)
        
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.create_ui()
    
    def create_ui(self):
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        left_panel = QFrame()
        left_panel.setFixedWidth(280)
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(0)
        
        header_frame = QFrame()
        header_frame.setFixedHeight(120)
        header_frame.setStyleSheet("background-color: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #667eea, stop:1 #764ba2);")
        header_layout = QVBoxLayout(header_frame)
        header_layout.setContentsMargins(24, 20, 24, 20)
        
        title_label = QLabel("文件格式转换器")
        title_label.setStyleSheet("color: white; font-size: 22px; font-weight: bold;")
        header_layout.addWidget(title_label)
        
        subtitle_label = QLabel("支持多种文件格式互转")
        subtitle_label.setStyleSheet("color: rgba(255,255,255,0.8); font-size: 13px;")
        header_layout.addWidget(subtitle_label)
        
        header_layout.addStretch()
        left_layout.addWidget(header_frame)
        
        menu_frame = QFrame()
        menu_frame.setStyleSheet("background-color: white;")
        menu_layout = QVBoxLayout(menu_frame)
        menu_layout.setContentsMargins(16, 20, 16, 20)
        menu_layout.setSpacing(8)
        
        func_label = QLabel("转换功能")
        func_label.setStyleSheet("color: #94a3b8; font-size: 12px; font-weight: 600; letter-spacing: 1px;")
        menu_layout.addWidget(func_label)
        
        self.converters = {
            "word_to_pdf": WordToPdfConverter(),
            "pdf_to_word": PdfToWordConverter(),
            "word_to_md": WordToMdConverter(),
            "md_to_word": MdToWordConverter(),
            "word_to_image": WordToImageConverter(),
            "image_to_pdf": ImageToPdfConverter(),
        }
        
        self.func_buttons = [
            ("📄 Word 转 PDF", "word_to_pdf", "#3b82f6"),
            ("📕 PDF 转 Word", "pdf_to_word", "#10b981"),
            ("📝 Word 转 MD", "word_to_md", "#8b5cf6"),
            ("📋 MD 转 Word", "md_to_word", "#f59e0b"),
            ("🖼️ Word 转 图片", "word_to_image", "#ec4899"),
            ("🗂️ 图片 转 PDF", "image_to_pdf", "#14b8a6"),
        ]
        
        self.func_btn_group = {}
        for text, func_name, color in self.func_buttons:
            btn = QPushButton(text)
            btn.setCursor(Qt.PointingHandCursor)
            btn.setFixedHeight(48)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: #f8fafc;
                    color: #334155;
                    border: 1px solid #e2e8f0;
                    border-radius: 10px;
                    padding: 0 16px;
                    font-size: 14px;
                    text-align: left;
                }}
                QPushButton:hover {{
                    background-color: {color}15;
                    border: 1px solid {color};
                    color: {color};
                }}
            """)
            btn.clicked.connect(lambda checked, fn=func_name: self.select_function(fn))
            menu_layout.addWidget(btn)
            self.func_btn_group[func_name] = btn
        
        menu_layout.addStretch()
        left_layout.addWidget(menu_frame)
        
        main_layout.addWidget(left_panel)
        
        right_panel = QFrame()
        right_panel.setStyleSheet("background-color: #f1f5f9;")
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(40, 40, 40, 40)
        right_layout.setSpacing(24)
        
        content_card = QFrame()
        content_card.setStyleSheet("""
            background-color: white;
            border-radius: 16px;
            border: 1px solid #e2e8f0;
        """)
        content_layout = QVBoxLayout(content_card)
        content_layout.setContentsMargins(32, 32, 32, 32)
        content_layout.setSpacing(32)
        
        top_layout = QHBoxLayout()
        top_layout.setSpacing(16)
        
        self.icon_label = QLabel("📁")
        self.icon_label.setStyleSheet("font-size: 48px;")
        top_layout.addWidget(self.icon_label)
        
        info_layout = QVBoxLayout()
        info_layout.setSpacing(8)
        
        self.mode_label = QLabel("选择一个转换功能")
        self.mode_label.setStyleSheet("color: #1e293b; font-size: 24px; font-weight: bold;")
        info_layout.addWidget(self.mode_label)
        
        self.desc_label = QLabel("点击左侧菜单选择要使用的转换功能")
        self.desc_label.setStyleSheet("color: #64748b; font-size: 14px;")
        info_layout.addWidget(self.desc_label)
        
        info_layout.addStretch()
        top_layout.addLayout(info_layout)
        top_layout.addStretch()
        
        content_layout.addLayout(top_layout)
        
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(16)
        
        self.single_btn = QPushButton("📄 文件转换")
        self.single_btn.setCursor(Qt.PointingHandCursor)
        self.single_btn.setFixedHeight(56)
        self.single_btn.setStyleSheet("""
            QPushButton {
                background-color: #6366f1;
                color: white;
                border: none;
                border-radius: 12px;
                padding: 0 32px;
                font-size: 15px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #4f46e5;
            }
            QPushButton:disabled {
                background-color: #cbd5e1;
                color: #94a3b8;
            }
        """)
        self.single_btn.setEnabled(False)
        self.single_btn.clicked.connect(self.single_convert)
        btn_layout.addWidget(self.single_btn)
        
        self.batch_btn = QPushButton("📁 批量转换")
        self.batch_btn.setCursor(Qt.PointingHandCursor)
        self.batch_btn.setFixedHeight(56)
        self.batch_btn.setStyleSheet("""
            QPushButton {
                background-color: white;
                color: #6366f1;
                border: 2px solid #6366f1;
                border-radius: 12px;
                padding: 0 32px;
                font-size: 15px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #6366f1;
                color: white;
            }
            QPushButton:disabled {
                background-color: white;
                color: #cbd5e1;
                border-color: #cbd5e1;
            }
        """)
        self.batch_btn.setEnabled(False)
        self.batch_btn.clicked.connect(self.batch_convert)
        btn_layout.addWidget(self.batch_btn)
        
        content_layout.addLayout(btn_layout)
        
        right_layout.addWidget(content_card)
        right_layout.addStretch()
        
        main_layout.addWidget(right_panel)
        
        self.central_widget.setLayout(main_layout)
        self.current_func = None
    
    def select_function(self, func_name):
        self.current_func = func_name
        
        func_info = {
            "word_to_pdf": ("📄 Word 转 PDF", "将 Word 文档转换为 PDF 格式", "#3b82f6"),
            "pdf_to_word": ("📕 PDF 转 Word", "将 PDF 文档转换为 Word 格式", "#10b981"),
            "word_to_md": ("📝 Word 转 MD", "将 Word 文档转换为 Markdown 格式", "#8b5cf6"),
            "md_to_word": ("📋 MD 转 Word", "将 Markdown 转换为 Word 文档", "#f59e0b"),
            "word_to_image": ("🖼️ Word 转 图片", "将 Word 文档每一页转换为图片", "#ec4899"),
            "image_to_pdf": ("🗂️ 图片 转 PDF", "可选多张图片合并为一个 PDF", "#14b8a6"),
        }
        
        icon, desc, color = func_info[func_name]
        self.mode_label.setText(icon)
        self.desc_label.setText(desc)
        self.single_btn.setEnabled(True)
        self.batch_btn.setEnabled(True)
        
        for name, btn in self.func_btn_group.items():
            if name == func_name:
                btn.setStyleSheet(f"""
                    QPushButton {{
                        background-color: {color}15;
                        border: 1px solid {color};
                        border-radius: 10px;
                        padding: 0 16px;
                        font-size: 14px;
                        text-align: left;
                        color: {color};
                    }}
                """)
            else:
                btn.setStyleSheet("""
                    QPushButton {
                        background-color: #f8fafc;
                        color: #334155;
                        border: 1px solid #e2e8f0;
                        border-radius: 10px;
                        padding: 0 16px;
                        font-size: 14px;
                        text-align: left;
                    }
                    QPushButton:hover {
                        background-color: #f1f5f9;
                        border: 1px solid #cbd5e1;
                    }
                """)
    
    def single_convert(self):
        if self.current_func:
            result = self.converters[self.current_func].convert(single=True)
            if result:
                success, message = result
                self.show_result(success, message)
    
    def batch_convert(self):
        if self.current_func:
            result = self.converters[self.current_func].convert(single=False)
            if result:
                success, message = result
                self.show_result(success, message)
    
    def show_result(self, success, message):
        if success:
            QMessageBox.information(self, "成功", message)
        else:
            QMessageBox.critical(self, "错误", message)


def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    font = QFont()
    font.setFamily("Microsoft YaHei UI")
    app.setFont(font)
    
    window = FileConverterApp()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()