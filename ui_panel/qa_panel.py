from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton, QHBoxLayout, QProgressBar
from PyQt5.QtGui import QFont
from codora_brains import QAWizard
from generator import Generator

class QAPanel(QWidget):
    def __init__(self, project, main_window):
        super().__init__()
        self.project = project
        self.main_window = main_window
        self.wizard = None
        self.layout = QVBoxLayout(self)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setMaximum(7)
        self.progress_bar.setValue(1)
        self.layout.addWidget(self.progress_bar)
        
        # Question and suggestions
        self.question_label = QLabel("Q&A Wizard: Start a new session")
        self.question_label.setFont(QFont("Arial", 14))
        self.layout.addWidget(self.question_label)
        self.suggestions_label = QLabel("Suggestions: None")
        self.layout.addWidget(self.suggestions_label)
        
        # Input and submit
        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText("Enter answer...")
        self.submit_btn = QPushButton("Submit Answer")
        self.submit_btn.clicked.connect(self.handle_answer)
        input_layout = QHBoxLayout()
        input_layout.addWidget(self.input_field)
        input_layout.addWidget(self.submit_btn)
        self.layout.addWidget(self.input_field)
        self.layout.addWidget(self.submit_btn)
        
        # Navigation buttons
        self.prev_btn = QPushButton("Previous")
        self.prev_btn.clicked.connect(self.prev_step)
        self.next_btn = QPushButton("Next")
        self.next_btn.clicked.connect(self.next_step)
        nav_layout = QHBoxLayout()
        nav_layout.addWidget(self.prev_btn)
        nav_layout.addWidget(self.next_btn)
        self.layout.addLayout(nav_layout)
        
        self.setStyleSheet("""
            QLabel { color: #E2E8F0; }
            QLineEdit { background-color: #4A5568; color: #E2E8F0; padding: 5px; border-radius: 5px; }
            QPushButton { background-color: #00B7EB; color: white; padding: 8px; border-radius: 5px; }
            QPushButton:hover { background-color: #00A3D6; }
            QProgressBar { background-color: #4A5568; color: #00FFD5; }
        """)

    def start_wizard(self):
        self.wizard = QAWizard(self.project)
        self.update_question()

    def update_question(self):
        question = self.wizard.get_next_question() if self.wizard else None
        if question:
            self.question_label.setText(f"Q&A Wizard: {question['text']}")
            self.suggestions_label.setText(f"Suggestions: {', '.join(self.wizard.get_suggestions())}")
            self.progress_bar.setValue(int(question['key'].split('_')[-1]) if 'step' in question['key'] else self.progress_bar.value())
        else:
            self.question_label.setText("Q&A Wizard: Complete")
            self.suggestions_label.setText("Suggestions: None")
            generator = Generator(self.project)
            generator.run()
            self.main_window.preview.web_view.reload()
            self.main_window.preview.code_editor.file_selector.clear()
            self.main_window.preview.code_editor.file_selector.addItem("Select file to edit")
            self.main_window.preview.code_editor.file_selector.addItems(self.project.generated_files)
            self.main_window.show_generate()

    def handle_answer(self):
        try:
            if not self.wizard:
                self.start_wizard()
                return
            answer = self.input_field.text().strip()
            if not answer:
                self.main_window.preview.debug_panel.append("[Error] Q&A input is empty", error=True)
                return
            self.main_window.preview.debug_panel.append(f"[Q&A] Answer: {answer}")
            if self.wizard.process_answer(answer):
                self.update_question()
            else:
                self.wizard.finalize()
                self.wizard = None
                self.update_question()
            self.input_field.clear()
        except Exception as e:
            self.main_window.preview.debug_panel.append(f"[Error] Q&A processing failed: {str(e)}", error=True)

    def prev_step(self):
        if self.progress_bar.value() > 1:
            self.progress_bar.setValue(self.progress_bar.value() - 1)
            self.update_question()

    def next_step(self):
        if self.progress_bar.value() < 7:
            self.progress_bar.setValue(self.progress_bar.value() + 1)
            self.update_question()