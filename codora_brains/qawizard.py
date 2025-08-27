from codora_brains.project import Project
from typing import Dict, List, Any
from validate import validate_db, validate_ws

class QAWizard:
    def __init__(self, project: Project):
        self.project = project
        self.questions = [
            {"key": "page_name", "text": "Name the next page (e.g., Profile, Dashboard)", "type": "text", "suggestions": ["Profile", "Dashboard", "Home"]},
            {"key": "layout", "text": "Choose layout type: [Dashboard, Feed, Custom]", "type": "choice", "options": ["Dashboard", "Feed", "Custom"], "suggestions": ["Dashboard"]},
            {"key": "use_3d", "text": "Do you want 3D/Three.js integration? [Yes, No]", "type": "choice", "options": ["Yes", "No"], "suggestions": ["Yes"]},
            {"key": "3d_type", "text": "What type of 3D feature? [3D Chart, Leaderboard, Avatar, Custom]", "type": "choice", "options": ["3D Chart", "Leaderboard", "Avatar", "Custom"], "condition": lambda answers: answers.get("use_3d") == "Yes", "suggestions": ["3D Chart"]},
            {"key": "use_video", "text": "Enable video calls? [Yes, No]", "type": "choice", "options": ["Yes", "No"], "suggestions": ["No"]},
            {"key": "api_key_db_url", "text": "Enter API key or database URL (or skip)", "type": "text", "suggestions": ["mongodb://localhost:27017", "ws://localhost:5001"]},
            {"key": "add_another", "text": "Add another page? [Yes, No]", "type": "choice", "options": ["Yes", "No"], "suggestions": ["No"]}
        ]
        self.current_question_index = 0
        self.answers = {}
        self.current_page_name = None

    def get_next_question(self) -> Dict[str, Any]:
        while self.current_question_index < len(self.questions):
            question = self.questions[self.current_question_index]
            if "condition" not in question or question["condition"](self.answers):
                return question
            self.current_question_index += 1
        return None

    def process_answer(self, answer: str) -> bool:
        try:
            question = self.get_next_question()
            if not question:
                self.finalize()
                return False
            key = question["key"]
            if question["type"] == "choice" and answer not in question.get("options", []):
                raise ValueError(f"Invalid choice: {answer}. Options: {question['options']}")
            self.answers[key] = answer

            if key == "page_name":
                self.current_page_name = answer
                self.project.add_page(answer, {"layout": "Dashboard", "3d_placement": "None"})
            elif key == "layout":
                self.project.pages[self.current_page_name]["layout"] = answer
            elif key == "use_3d" and answer == "Yes":
                self.project.pages[self.current_page_name]["3d_placement"] = "Component"
            elif key == "3d_type":
                self.project.add_module("ThreeJS", {"type": answer, "placement": "Component"})
            elif key == "use_video" and answer == "Yes":
                self.project.add_module("VideoCall", {"service": "WebRTC", "max_users": 5})
            elif key == "api_key_db_url" and answer.lower() != "skip":
                if "mongodb" in answer.lower():
                    success, error = validate_db(answer)
                    if not success:
                        raise ValueError(f"Database validation failed: {error}")
                    self.project.set_config("db_url", answer)
                    print("[QAWizard] Database connection validated")
                elif "ws://" in answer.lower():
                    success, error = validate_ws(answer)
                    if not success:
                        raise ValueError(f"WebSocket validation failed: {error}")
                    self.project.set_config("ws_url", answer)
                    print("[QAWizard] WebSocket connection validated")
                else:
                    self.project.set_config("api_key", answer)
            elif key == "add_another" and answer == "Yes":
                self.current_question_index = 0
                self.answers = {}
                self.current_page_name = None
                return True
            self.current_question_index += 1
            return self.get_next_question() is not None
        except Exception as e:
            print(f"[Error] QAWizard failed: {str(e)}")
            raise

    def get_suggestions(self) -> List[str]:
        question = self.get_next_question()
        return question.get("suggestions", []) if question else []

    def finalize(self) -> None:
        try:
            self.project.save()
            print("[QAWizard] Wizard complete, project saved")
        except Exception as e:
            print(f"[Error] Failed to finalize wizard: {str(e)}")
            raise