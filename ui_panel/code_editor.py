from PyQt5.QtWidgets import QWidget, QVBoxLayout, QComboBox, QPlainTextEdit, QPushButton
import os

class CodeEditor(QWidget):
    def __init__(self, project, preview):
        super().__init__()
        self.project = project
        self.preview = preview
        self.layout = QVBoxLayout(self)
        
        # File selector
        self.file_selector = QComboBox()
        self.file_selector.addItem("Select file to edit")
        self.file_selector.addItems(self.project.generated_files)
        self.file_selector.currentIndexChanged.connect(self.load_file)
        self.layout.addWidget(self.file_selector)
        
        # Code editor
        self.editor = QPlainTextEdit()
        self.editor.setPlaceholderText("Edit generated code here...")
        self.layout.addWidget(self.editor)
        
        # Save button
        self.save_btn = QPushButton("Save Code Changes")
        self.save_btn.clicked.connect(self.save_changes)
        self.layout.addWidget(self.save_btn)
        
        self.setStyleSheet("""
            QComboBox, QPlainTextEdit { 
                background-color: #4A5568; 
                color: #E2E8F0; 
                padding: 5px; 
                border-radius: 5px; 
            }
            QPushButton { 
                background-color: #00B7EB; 
                color: white; 
                padding: 8px; 
                border-radius: 5px; 
            }
            QPushButton:hover { background-color: #00A3D6; }
        """)

    def load_file(self):
        try:
            file_path = self.file_selector.currentText()
            if file_path and file_path != "Select file to edit" and os.path.exists(file_path):
                with open(file_path, "r") as f:
                    self.editor.setPlainText(f.read())
                self.preview.debug_panel.append(f"[Editor] Loaded file: {file_path}")
            else:
                self.preview.debug_panel.append("[Warning] No valid file selected for editing")
        except Exception as e:
            self.preview.debug_panel.append(f"[Error] Failed to load file: {str(e)}", error=True)

    def save_changes(self):
        try:
            file_path = self.file_selector.currentText()
            if file_path == "Select file to edit":
                self.preview.debug_panel.append("[Error] No file selected for editing", error=True)
                return
            content = self.editor.toPlainText()
            if not content:
                self.preview.debug_panel.append("[Error] Code editor is empty", error=True)
                return
            with open(file_path, "w") as f:
                f.write(content)
            self.preview.debug_panel.append(f"[Editor] Saved changes to {file_path}")
            self.preview.generator.run()
            self.preview.web_view.reload()
            self.file_selector.clear()
            self.file_selector.addItem("Select file to edit")
            self.file_selector.addItems(self.project.generated_files)
        except Exception as e:
            self.preview.debug_panel.append(f"[Error] Failed to save code changes: {str(e)}", error=True)