import os
from jinja2 import Environment, FileSystemLoader
from codora_brains import Project, ensure_directory

class Generator:
    def __init__(self, project: Project):
        self.project = project
        self.env = Environment(loader=FileSystemLoader("./templates"))
        self.generated_files = []

    def ensure_directories(self):
        """Ensure generated directories exist"""
        ensure_directory("./generated/frontend/src/pages")
        ensure_directory("./generated/frontend/src/components")
        ensure_directory("./generated/backend/routes")

    def render_template(self, template_name: str, output_path: str, context: dict):
        """Render a Jinja2 template to a file"""
        try:
            template = self.env.get_template(template_name)
            with open(output_path, "w") as f:
                f.write(template.render(**context))
            self.generated_files.append(output_path)
            print(f"[Generator] Generated {output_path}")
        except Exception as e:
            print(f"[Error] Failed to render {template_name}: {str(e)}")
            raise

    def generate_frontend(self):
        """Generate React frontend files"""
        for page_name, settings in self.project.pages.items():
            layout = settings.get("layout", "Dashboard")
            template_name = f"{layout.lower()}.html" if layout in ["Dashboard", "Feed"] else "page.html"
            context = {
                "page_name": page_name,
                "layout": layout,
                "use_3d": settings.get("3d_placement") != "None",
                "modules": [m for m, s in self.project.modules.items() if s.get("placement") == "Component"]
            }
            self.render_template(template_name, f"./generated/frontend/src/pages/{page_name}.jsx", context)
        app_context = {
            "pages": list(self.project.pages.keys()),
            "use_websocket": any("ThreeJS" in m for m in self.project.modules),
            "ws_url": self.project.config.get("ws_url", "ws://localhost:5001")
        }
        self.render_template("page.html", "./generated/frontend/src/App.jsx", app_context)
        # Generate package.json
        self.render_template("package.json.j2", "./generated/frontend/package.json", {})

    def generate_backend(self):
        """Generate Node.js/Express or FastAPI backend"""
        backend_type = self.project.config.get("backend", "Node.js")
        context = {
            "pages": list(self.project.pages.keys()),
            "modules": self.project.modules,
            "db_url": self.project.config.get("db_url", ""),
            "ws_url": self.project.config.get("ws_url", "ws://localhost:5001")
        }
        if backend_type == "Node.js":
            self.render_template("server.js.j2", "./generated/backend/server.js", context)
        else:
            self.render_template("main.py.j2", "./generated/backend/main.py", context)

    def generate_templates(self):
        """Create default templates if missing"""
        ensure_directory("./templates")
        templates = {
            "page.html": """
import React, { useEffect } from 'react';
{% if use_3d %}
import * as THREE from 'three';
{% endif %}

const {{ page_name }} = () => {
  {% if use_3d %}
  useEffect(() => {
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
    const renderer = new THREE.WebGLRenderer();
    renderer.setSize(window.innerWidth, window.innerHeight);
    document.getElementById('three-canvas').appendChild(renderer.domElement);
    const geometry = new THREE.SphereGeometry(0.5);
    const material = new THREE.MeshBasicMaterial({ color: 0x00ff00 });
    const sphere = new THREE.Mesh(geometry, material);
    scene.add(sphere);
    camera.position.z = 5;
    const animate = () => {
      requestAnimationFrame(animate);
      sphere.rotation.y += 0.01;
      renderer.render(scene, camera);
    };
    animate();
  }, []);
  {% endif %}
  return (
    <div>
      <h1>{{ page_name }} Page</h1>
      {% if use_3d %}
      <div id="three-canvas"></div>
      {% endif %}
      {% for module in modules %}
      <div>{% if module == 'ThreeJS' %}3D Module: {{ modules[module].type }}{% elif module == 'VideoCall' %}Video Call Module{% endif %}</div>
      {% endfor %}
    </div>
  );
};

export default {{ page_name }};
""",
            "dashboard.html": """
import React, { useEffect } from 'react';
{% if use_3d %}
import * as THREE from 'three';
{% endif %}

const {{ page_name }} = () => {
  {% if use_3d %}
  useEffect(() => {
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
    const renderer = new THREE.WebGLRenderer();
    renderer.setSize(window.innerWidth, window.innerHeight);
    document.getElementById('three-canvas').appendChild(renderer.domElement);
    const geometry = new THREE.BoxGeometry(1, 1, 1);
    const material = new THREE.MeshBasicMaterial({ color: 0x00ff00 });
    const cube = new THREE.Mesh(geometry, material);
    scene.add(cube);
    camera.position.z = 5;
    const animate = () => {
      requestAnimationFrame(animate);
      cube.rotation.x += 0.01;
      cube.rotation.y += 0.01;
      renderer.render(scene, camera);
    };
    animate();
  }, []);
  {% endif %}
  return (
    <div>
      <h1>{{ page_name }} Dashboard</h1>
      {% if use_3d %}
      <div id="three-canvas"></div>
      {% endif %}
      {% for module in modules %}
      <div>{% if module == 'ThreeJS' %}3D Module: {{ modules[module].type }}{% elif module == 'VideoCall' %}Video Call Module{% endif %}</div>
      {% endfor %}
    </div>
  );
};

export default {{ page_name }};
""",
            "feed.html": """
import React from 'react';
{% if use_3d %}
import * as THREE from 'three';
{% endif %}

const {{ page_name }} = () => {
  {% if use_3d %}
  useEffect(() => {
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
    const renderer = new THREE.WebGLRenderer();
    renderer.setSize(window.innerWidth, window.innerHeight);
    document.getElementById('three-canvas').appendChild(renderer.domElement);
    const geometry = new THREE.SphereGeometry(0.5);
    const material = new THREE.MeshBasicMaterial({ color: 0x00ff00 });
    const sphere = new THREE.Mesh(geometry, material);
    scene.add(sphere);
    camera.position.z = 5;
    const animate = () => {
      requestAnimationFrame(animate);
      sphere.rotation.y += 0.01;
      renderer.render(scene, camera);
    };
    animate();
  }, []);
  {% endif %}
  return (
    <div>
      <h1>{{ page_name }} Feed</h1>
      {% if use_3d %}
      <div id="three-canvas"></div>
      {% endif %}
      {% for module in modules %}
      <div>{% if module == 'ThreeJS' %}3D Module: {{ modules[module].type }}{% elif module == 'VideoCall' %}Video Call Module{% endif %}</div>
      {% endfor %}
    </div>
  );
};

export default {{ page_name }};
""",
            "3d_component.html": """
import React, { useEffect } from 'react';
import * as THREE from 'three';

const ThreeDComponent = ({ type }) => {
  useEffect(() => {
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
    const renderer = new THREE.WebGLRenderer();
    renderer.setSize(window.innerWidth, window.innerHeight);
    document.getElementById('three-canvas').appendChild(renderer.domElement);
    const geometry = type === '3D Chart' ? new THREE.SphereGeometry(0.5) : new THREE.BoxGeometry(1, 1, 1);
    const material = new THREE.MeshBasicMaterial({ color: 0x00ff00 });
    const mesh = new THREE.Mesh(geometry, material);
    scene.add(mesh);
    camera.position.z = 5;
    const animate = () => {
      requestAnimationFrame(animate);
      mesh.rotation.y += 0.01;
      renderer.render(scene, camera);
    };
    animate();
  }, [type]);
  return <div id="three-canvas"></div>;
};

export default ThreeDComponent;
""",
            "package.json.j2": """
{
  "name": "codora-frontend",
  "version": "1.0.0",
  "scripts": {
    "dev": "vite"
  },
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-router-dom": "^6.3.0",
    "three": "^0.165.0"
  },
  "devDependencies": {
    "vite": "^4.0.0"
  }
}
""",
            "server.js.j2": """
const express = require('express');
const { MongoClient } = require('mongodb');
const WebSocket = require('ws');
const app = express();
const port = 5000;
const wss = new WebSocket.Server({ port: 5001 });

app.use(express.json());
{% if db_url %}
const url = '{{ db_url }}';
const client = new MongoClient(url);
{% endif %}
const data = [
  { id: 'sphere1', x: 0, y: 0, z: 0, color: '0x00ff00' }
];

app.get('/api/3d-data', async (req, res) => {
  res.json(data);
});

wss.on('connection', (ws) => {
  ws.send(JSON.stringify(data));
});

app.listen(port, () => console.log(`Server running on http://localhost:${port}`));
""",
            "main.py.j2": """
from fastapi import FastAPI
from pydantic import BaseModel
app = FastAPI()

@app.get("/api/3d-data")
async def get_3d_data():
    return [
        {"id": "sphere1", "x": 0, "y": 0, "z": 0, "color": "0x00ff00"}
    ]
"""
        }
        for name, content in templates.items():
            if not os.path.exists(f"./templates/{name}"):
                with open(f"./templates/{name}", "w") as f:
                    f.write(content)
                print(f"[Generator] Created template: {name}")

    def run(self):
        """Generate all project files"""
        try:
            self.ensure_directories()
            self.generate_templates()
            self.generate_frontend()
            self.generate_backend()
            self.project.generated_files = self.generated_files
            self.project.save()
            print("[Generator] Project files generated successfully")
        except Exception as e:
            print(f"[Error] Generation failed: {str(e)}")
            raise