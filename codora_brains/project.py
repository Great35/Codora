import json
import os
from typing import Dict, List, Any

class Project:
    def __init__(self, name: str):
        self.name = name
        self.pages: Dict[str, Dict[str, Any]] = {}
        self.modules: Dict[str, Dict[str, Any]] = {}
        self.config: Dict[str, Any] = {"backend": "Node.js"}
        self.generated_files: List[str] = []

    def add_page(self, page_name: str, settings: Dict[str, Any]) -> None:
        if page_name in self.pages:
            raise ValueError(f"Page {page_name} already exists")
        self.pages[page_name] = settings
        print(f"[Project] Added page: {page_name} with settings {settings}")

    def add_module(self, module_name: str, settings: Dict[str, Any]) -> None:
        self.modules[module_name] = settings
        print(f"[Project] Added module: {module_name} with settings {settings}")

    def set_config(self, key: str, value: Any) -> None:
        self.config[key] = value
        print(f"[Project] Set config {key}: {value}")

    def save(self, file_path: str = "project.json") -> None:
        try:
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            with open(file_path, "w") as f:
                json.dump({
                    "name": self.name,
                    "pages": self.pages,
                    "modules": self.modules,
                    "config": self.config,
                    "generated_files": self.generated_files
                }, f, indent=2)
            print(f"[Project] Saved to {file_path}")
        except Exception as e:
            print(f"[Error] Failed to save project: {str(e)}")
            raise

    def load(self, file_path: str = "project.json") -> None:
        try:
            if os.path.exists(file_path):
                with open(file_path, "r") as f:
                    data = json.load(f)
                    self.name = data.get("name", self.name)
                    self.pages = data.get("pages", {})
                    self.modules = data.get("modules", {})
                    self.config = data.get("config", {"backend": "Node.js"})
                    self.generated_files = data.get("generated_files", [])
                print(f"[Project] Loaded from {file_path}")
        except Exception as e:
            print(f"[Error] Failed to load project: {str(e)}")
            raise