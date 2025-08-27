import os
import time
import requests
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from PyQt5.QtWidgets import QApplication
from PyQt5.QtWebEngineWidgets import QWebEngineView
from PyQt5.QtCore import QTimer
from codora_brains import Project
from generator import Generator
from validate import validate_db, validate_ws
from ui_panel import MainWindow, QAPanel, DebugPanel, CodeEditor, ThreeJSView, DeployPanel
import sys
import webbrowser

class PreviewHandler(FileSystemEventHandler):
    def __init__(self, web_view, project, debug_panel, generator):
        self.web_view = web_view
        self.project = project
        self.debug_panel = debug_panel
        self.generator = generator
        self.last_reload = 0
        self.debounce_interval = 1.0

    def on_modified(self, event):
        if not event.is_directory:
            current_time = time.time()
            if current_time - self.last_reload < self.debounce_interval:
                return
            self.last_reload = current_time
            self.debug_panel.append(f"[Preview] Detected change in {event.src_path}. Refreshing...")
            try:
                self.web_view.reload()
                if event.src_path.startswith("./templates"):
                    self.generator.run()
                    self.debug_panel.append(f"[Auto-Rebuild] Regenerated project due to template change: {event.src_path}")
            except Exception as e:
                self.debug_panel.append(f"[Error] Reload failed: {str(e)}", error=True)

class Preview:
    def __init__(self, project):
        self.project = project
        self.app = QApplication(sys.argv)
        self.observer = Observer()
        self.generator = Generator(self.project)
        self.frontend_url = os.getenv("FRONTEND_URL", "https://codora-frontend-<your-repl-id>.replit.app")
        self.backend_url = os.getenv("BACKEND_URL", "https://codora-backend-<your-repl-id>.replit.app")
        self.ws_url = os.getenv("WS_URL", f"{self.backend_url}:5001")
        self.mongodb_uri = os.getenv("MONGODB_URI", "mongodb+srv://<user>:<password>@<cluster>.mongodb.net/codora")
        
        # UI components
        self.web_view = QWebEngineView()
        self.web_view.setMinimumWidth(800)
        self.debug_panel = DebugPanel()
        self.code_editor = CodeEditor(self.project, self)
        self.threejs_view = ThreeJSView(self)
        self.deploy_panel = DeployPanel(self)
        self.main_window = MainWindow(self.project, self)
        
        # File watching
        self.event_handler = PreviewHandler(self.web_view, self.project, self.debug_panel, self.generator)
        
        # Log streaming
        self.log_timer = QTimer()
        self.log_timer.timeout.connect(self.stream_logs)
        self.log_timer.start(1000)

    def check_url(self, url):
        try:
            response = requests.get(url, timeout=5)
            response.raise_for_status()
            return True
        except requests.RequestException as e:
            self.debug_panel.append(f"[Error] URL check failed for {url}: {str(e)}", error=True)
            return False

    def validate_connections(self):
        try:
            if not self.check_url(self.frontend_url):
                raise RuntimeError(f"Frontend unavailable at {self.frontend_url}")
            self.debug_panel.append(f"[Preview] Frontend accessible at {self.frontend_url}")
            
            if not self.check_url(f"{self.backend_url}/api/3d-data"):
                raise RuntimeError(f"Backend unavailable at {self.backend_url}")
            self.debug_panel.append(f"[Preview] Backend accessible at {self.backend_url}")
            
            success, error = validate_ws(self.ws_url)
            if not success:
                self.debug_panel.append(f"[Error] WebSocket validation failed: {error}", error=True)
            else:
                self.debug_panel.append(f"[Preview] WebSocket accessible at {self.ws_url}")
            
            success, error = validate_db(self.mongodb_uri)
            if not success:
                self.debug_panel.append(f"[Error] MongoDB validation failed: {error}", error=True)
            else:
                self.debug_panel.append("[Preview] MongoDB connection validated")
        except Exception as e:
            self.debug_panel.append(f"[Error] Connection validation failed: {str(e)}", error=True)
            raise

    def stream_logs(self):
        # Placeholder for streaming logs from hosted backend (e.g., via API)
        try:
            response = requests.get(f"{self.backend_url}/api/logs", timeout=5)
            if response.status_code == 200:
                logs = response.json().get("logs", [])
                for log in logs:
                    self.debug_panel.append(f"[Log] {log['message']}", error=log.get('error', False))
        except requests.RequestException as e:
            self.debug_panel.append(f"[Error] Failed to stream logs: {str(e)}", error=True)

    def cleanup(self):
        self.observer.stop()
        self.observer.join()

    def start(self):
        try:
            self.validate_connections()
            watch_paths = ["./generated"]
            if os.path.exists("./templates"):
                watch_paths.append("./templates")
            else:
                self.debug_panel.append("[Warning] Templates directory ./templates not found, skipping watch")
            for path in watch_paths:
                self.observer.schedule(self.event_handler, path, recursive=True)
            self.observer.start()
            self.web_view.setUrl(self.frontend_url)
            webbrowser.open(self.frontend_url)
            self.app.aboutToQuit.connect(self.cleanup)
            self.main_window.show()
            self.app.exec_()
        except Exception as e:
            self.debug_panel.append(f"[Error] Preview startup failed: {str(e)}", error=True)

if __name__ == "__main__":
    project = Project("MyProject")
    preview = Preview(project)
    preview.start()