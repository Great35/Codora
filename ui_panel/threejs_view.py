from PyQt5.QtWidgets import QWidget, QVBoxLayout, QPushButton
from PyQt5.QtWebEngineWidgets import QWebEngineView
import requests
import json

class ThreeJSView(QWidget):
    def __init__(self, preview):
        super().__init__()
        self.preview = preview
        self.layout = QVBoxLayout(self)
        
        # 3D view
        self.view = QWebEngineView()
        self.view.setMinimumHeight(200)
        self.layout.addWidget(self.view)
        
        # Inspect button
        self.inspect_btn = QPushButton("Inspect 3D Scene")
        self.inspect_btn.clicked.connect(self.inspect_scene)
        self.layout.addWidget(self.inspect_btn)
        
        self.setStyleSheet("""
            QPushButton { 
                background-color: #00B7EB; 
                color: white; 
                padding: 8px; 
                border-radius: 5px; 
            }
            QPushButton:hover { background-color: #00A3D6; }
        """)

    def inspect_scene(self):
        try:
            response = requests.get("http://localhost:5000/api/3d-data", timeout=5)
            response.raise_for_status()
            data = response.json()
            self.preview.debug_panel.append("[3D Scene Debug] Current objects:")
            for item in data:
                self.preview.debug_panel.append(f"ID: {item['id']}, Position: ({item['x']}, {item['y']}, {item['z']}), Color: {item['color']}")
            html = """
            <!DOCTYPE html>
            <html>
            <head>
                <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r165/three.min.js"></script>
            </head>
            <body>
                <div id="three-canvas"></div>
                <script>
                    const scene = new THREE.Scene();
                    const camera = new THREE.PerspectiveCamera(75, window.innerWidth / 200, 0.1, 1000);
                    const renderer = new THREE.WebGLRenderer();
                    renderer.setSize(window.innerWidth, 200);
                    document.getElementById('three-canvas').appendChild(renderer.domElement);
                    const light = new THREE.AmbientLight(0xffffff, 0.5);
                    scene.add(light);
                    const pointLight = new THREE.PointLight(0xffffff, 0.5);
                    pointLight.position.set(10, 10, 10);
                    scene.add(pointLight);
                    const data = """ + json.dumps(data) + """;
                    data.forEach(item => {
                        const geometry = new THREE.SphereGeometry(0.5);
                        const material = new THREE.MeshPhongMaterial({ color: item.color });
                        const sphere = new THREE.Mesh(geometry, material);
                        sphere.position.set(item.x, item.y, item.z);
                        scene.add(sphere);
                    });
                    camera.position.z = 20;
                    const animate = () => {
                        requestAnimationFrame(animate);
                        data.forEach((item, i) => {
                            scene.children[i+2].rotation.y += 0.01;
                        });
                        renderer.render(scene, camera);
                    };
                    animate();
                </script>
            </body>
            </html>
            """
            self.view.setHtml(html)
        except requests.RequestException as e:
            self.preview.debug_panel.append(f"[Error] Failed to fetch 3D scene data: {str(e)}", error=True)