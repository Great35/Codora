from PyQt5.QtWidgets import QTextEdit
from PyQt5.QtGui import QTextCharFormat, QColor

class DebugPanel(QTextEdit):
    def __init__(self):
        super().__init__()
        self.setReadOnly(True)
        self.setStyleSheet("""
            QTextEdit { 
                background-color: #2D3748; 
                color: #E2E8F0; 
                font-family: Consolas; 
                font-size: 12px; 
                border: 1px solid #4A5568; 
                border-radius: 5px; 
            }
        """)

    def append(self, text, error=False):
        cursor = self.textCursor()
        fmt = QTextCharFormat()
        fmt.setForeground(QColor("red" if error else "#E2E8F0"))
        self.setCurrentCharFormat(fmt)
        self.append(text)
        self.setCurrentCharFormat(QTextCharFormat())