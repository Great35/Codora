from codora_brains import Project
from generator import Generator
from preview import Preview

class CodoraApp:
    def __init__(self, project_name: str = "CodoraProject"):
        self.project = Project(project_name)
        self.project.load()
        self.generator = Generator(self.project)
        self.preview = Preview(self.project)

    def run(self):
        try:
            self.generator.run()
            self.preview.start()
        except Exception as e:
            print(f"[Error] CodoraApp failed: {str(e)}")
            raise

if __name__ == "__main__":
    app = CodoraApp("MyProject")
    app.run()