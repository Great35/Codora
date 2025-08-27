from PyQt5.QtWidgets import QWidget, QVBoxLayout, QPushButton
import subprocess
import os

class DeployPanel(QWidget):
    def __init__(self, preview):
        super().__init__()
        self.preview = preview
        self.layout = QVBoxLayout(self)
        
        # Action buttons
        self.preview_btn = QPushButton("Preview Project")
        self.preview_btn.clicked.connect(self.preview_project)
        self.export_btn = QPushButton("Export APK/IPA")
        self.export_btn.clicked.connect(self.export_mobile)
        self.github_btn = QPushButton("Push to GitHub")
        self.github_btn.clicked.connect(self.push_to_github)
        self.edit_btn = QPushButton("Edit Configuration")
        self.edit_btn.clicked.connect(self.edit_config)
        
        self.layout.addWidget(self.preview_btn)
        self.layout.addWidget(self.export_btn)
        self.layout.addWidget(self.github_btn)
        self.layout.addWidget(self.edit_btn)
        
        self.setStyleSheet("""
            QPushButton { 
                background-color: #00B7EB; 
                color: white; 
                padding: 8px; 
                border-radius: 5px; 
            }
            QPushButton:hover { background-color: #00A3D6; }
        """)

    def preview_project(self):
        self.preview.web_view.reload()
        self.preview.debug_panel.append("[Preview] Project preview refreshed")

    def export_mobile(self):
        try:
            if not os.path.exists("./generated/frontend"):
                self.preview.debug_panel.append("[Error] Frontend directory missing for export", error=True)
                raise RuntimeError("Frontend directory missing")
            subprocess.run(["npx", "cap", "init", "CodoraApp", "com.codora.app", "--web-dir", "./generated/frontend"], check=True)
            subprocess.run(["npx", "cap", "add", "android"], cwd="./generated/frontend", check=True)
            subprocess.run(["npx", "cap", "build", "android"], cwd="./generated/frontend", check=True)
            self.preview.debug_panel.append("[Export] APK generated in ./generated/frontend/android")
        except subprocess.CalledProcessError as e:
            self.preview.debug_panel.append(f"[Error] APK export failed: {str(e)}", error=True)

    def push_to_github(self):
        self.preview.debug_panel.append("[Deploy] GitHub push not implemented yet", error=True)

    def edit_config(self):
        self.preview.main_window.show_wizard()
        self.preview.debug_panel.append("[Config] Returned to wizard for editing")