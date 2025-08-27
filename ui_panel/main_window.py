from PyQt5.QtWidgets import QMainWindow, QVBoxLayout, QWidget, QPushButton, QHBoxLayout, QLabel, QDialog, QComboBox, QSlider, QCheckBox
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from ui_panel.qa_panel import QAPanel
from ui_panel.debug_panel import DebugPanel
from ui_panel.code_editor import CodeEditor
from ui_panel.threejs_view import ThreeJSView
from ui_panel.deploy_panel import DeployPanel
import json

class SettingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Settings")
        self.setMinimumSize(400, 300)
        layout = QVBoxLayout()
        
        # Theme selection
        theme_label = QLabel("Theme")
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Dark", "Light", "System"])
        layout.addWidget(theme_label)
        layout.addWidget(self.theme_combo)
        
        # Editor font size
        font_label = QLabel("Editor Font Size")
        self.font_slider = QSlider(Qt.Horizontal)
        self.font_slider.setRange(12, 24)
        self.font_slider.setValue(14)
        layout.addWidget(font_label)
        layout.addWidget(self.font_slider)
        
        # Animations
        self.animations_check = QCheckBox("Enable Animations")
        self.animations_check.setChecked(True)
        layout.addWidget(self.animations_check)
        
        # Auto-save
        self.autosave_check = QCheckBox("Auto-save Projects")
        self.autosave_check.setChecked(True)
        layout.addWidget(self.autosave_check)
        
        # Save button
        save_btn = QPushButton("Save Settings")
        save_btn.clicked.connect(self.accept)
        layout.addWidget(save_btn)
        
        self.setLayout(layout)
        self.setStyleSheet("""
            QDialog { background-color: #2D3748; color: #E2E8F0; }
            QLabel { font-size: 14px; }
            QPushButton { background-color: #00B7EB; color: white; padding: 8px; border-radius: 5px; }
            QPushButton:hover { background-color: #00A3D6; }
            QComboBox, QCheckBox { background-color: #4A5568; color: #E2E8F0; padding: 5px; }
        """)

class MainWindow(QMainWindow):
    def __init__(self, project, preview):
        super().__init__()
        self.project = project
        self.preview = preview
        self.setWindowTitle("Codora - AI-Powered Development Platform")
        self.resize(1280, 720)
        self.current_screen = "dashboard"
        
        # Main widget and layout
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QVBoxLayout(self.central_widget)
        
        # Top bar
        self.top_bar = QHBoxLayout()
        self.logo_label = QLabel("<span style='color: #00FFD5; font-weight: bold;'>C</span>odora")
        self.logo_label.setFont(QFont("Arial", 20, QFont.Bold))
        self.top_bar.addWidget(self.logo_label)
        self.top_bar.addStretch()
        self.settings_btn = QPushButton("⚙")
        self.settings_btn.clicked.connect(self.show_settings)
        self.top_bar.addWidget(self.settings_btn)
        self.main_layout.addLayout(self.top_bar)
        
        # Content area
        self.content_widget = QWidget()
        self.content_layout = QVBoxLayout(self.content_widget)
        self.main_layout.addWidget(self.content_widget)
        
        # Dashboard
        self.dashboard_widget = QWidget()
        self.dashboard_layout = QVBoxLayout(self.dashboard_widget)
        self.new_project_btn = QPushButton("Create New Project")
        self.new_project_btn.clicked.connect(self.show_catalog)
        self.open_project_btn = QPushButton("Open Existing Project")
        self.templates_btn = QPushButton("Templates Marketplace")
        self.dashboard_layout.addWidget(self.new_project_btn)
        self.dashboard_layout.addWidget(self.open_project_btn)
        self.dashboard_layout.addWidget(self.templates_btn)
        recent_label = QLabel("Recent Projects")
        recent_label.setFont(QFont("Arial", 16, QFont.Bold))
        self.dashboard_layout.addWidget(recent_label)
        self.recent_projects = QLabel("E-commerce Store (Web, 2 days ago)\nSmart Home Controller (IoT, 1 week ago)\nFitness Tracker (Mobile, 3 days ago)")
        self.dashboard_layout.addWidget(self.recent_projects)
        self.dashboard_layout.addStretch()
        
        # Software Catalog
        self.catalog_widget = QWidget()
        self.catalog_layout = QVBoxLayout(self.catalog_widget)
        back_to_dashboard = QPushButton("← Back")
        back_to_dashboard.clicked.connect(self.show_dashboard)
        self.catalog_layout.addWidget(back_to_dashboard)
        catalog_label = QLabel("Choose Project Type")
        catalog_label.setFont(QFont("Arial", 20, QFont.Bold))
        self.catalog_layout.addWidget(catalog_label)
        self.category_buttons = {
            "Web": QPushButton("Web Apps (React, Vue, Angular, Node.js)"),
            "Desktop": QPushButton("Desktop Apps (Electron, Qt, JavaFX, .NET)"),
            "Mobile": QPushButton("Mobile Apps (Flutter, React Native, Swift, Kotlin)"),
            "AI": QPushButton("AI Tools (TensorFlow, PyTorch, NLP, Computer Vision)"),
            "Robotics": QPushButton("Robotics/IoT (ROS, Arduino, Raspberry Pi, MQTT)"),
            "Games": QPushButton("Games (Unity, Unreal, Godot, Phaser)")
        }
        for btn in self.category_buttons.values():
            btn.clicked.connect(self.show_wizard)
            self.catalog_layout.addWidget(btn)
        self.catalog_layout.addStretch()
        
        # Wizard and Preview
        self.wizard_widget = QWidget()
        self.wizard_layout = QHBoxLayout(self.wizard_widget)
        self.qa_panel = QAPanel(self.project, self)
        self.wizard_layout.addWidget(self.qa_panel, 2)
        self.preview_panel = QWidget()
        self.preview_layout = QVBoxLayout(self.preview_panel)
        preview_label = QLabel("Live Preview")
        preview_label.setFont(QFont("Arial", 14, QFont.Bold))
        self.preview_layout.addWidget(preview_label)
        self.web_view = self.preview.web_view
        self.preview_layout.addWidget(self.web_view)
        self.wizard_layout.addWidget(self.preview_panel, 1)
        
        # Generate/Preview
        self.generate_widget = QWidget()
        self.generate_layout = QHBoxLayout(self.generate_widget)
        self.code_panel = QWidget()
        self.code_panel_layout = QVBoxLayout(self.code_panel)
        self.code_panel_layout.addWidget(self.preview.code_editor)
        self.generate_layout.addWidget(self.code_panel, 2)
        self.action_panel = QWidget()
        self.action_layout = QVBoxLayout(self.action_panel)
        self.action_layout.addWidget(self.preview.deploy_panel)
        self.action_layout.addWidget(self.preview.debug_panel)
        self.generate_layout.addWidget(self.action_panel, 1)
        
        # Initial screen
        self.content_layout.addWidget(self.dashboard_widget)
        self.catalog_widget.hide()
        self.wizard_widget.hide()
        self.generate_widget.hide()
        
        # Styling
        self.setStyleSheet("""
            QMainWindow { background-color: #1A1A2E; }
            QPushButton { 
                background-color: #00B7EB; 
                color: white; 
                padding: 8px; 
                border-radius: 5px; 
                font-size: 14px;
            }
            QPushButton:hover { background-color: #00A3D6; }
            QLabel { color: #E2E8F0; }
            QWidget { background-color: #2D3748; }
        """)

    def show_dashboard(self):
        self.current_screen = "dashboard"
        self.catalog_widget.hide()
        self.wizard_widget.hide()
        self.generate_widget.hide()
        self.dashboard_widget.show()

    def show_catalog(self):
        self.current_screen = "catalog"
        self.dashboard_widget.hide()
        self.wizard_widget.hide()
        self.generate_widget.hide()
        self.catalog_widget.show()

    def show_wizard(self):
        self.current_screen = "wizard"
        self.dashboard_widget.hide()
        self.catalog_widget.hide()
        self.generate_widget.hide()
        self.wizard_widget.show()
        self.qa_panel.start_wizard()

    def show_generate(self):
        self.current_screen = "generate"
        self.dashboard_widget.hide()
        self.catalog_widget.hide()
        self.wizard_widget.hide()
        self.generate_widget.show()

    def show_settings(self):
        dialog = SettingsDialog(self)
        if dialog.exec_():
            self.preview.debug_panel.append(f"[Settings] Updated: Theme={dialog.theme_combo.currentText()}, FontSize={dialog.font_slider.value()}")