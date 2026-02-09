# Shaper-AI

> Generate 3D meshes and point clouds from text prompts — ready for Three.js and the web.

**Shaper-AI** takes a text prompt like `"dragon"`, generates an AI image, reconstructs a 3D mesh with [TripoSR](https://github.com/VAST-AI-Research/TripoSR), and exports it in formats you can drop straight into Three.js, React Three Fiber, or any WebGL application.

```
"a medieval sword" → 🖼️ AI Image → 🧊 3D Mesh → 📦 GLB / BufferGeometry / Points
```

## Features

- **Text → 3D** pipeline with Gemini or GPT/DALL-E image generation
- **Multiple export formats**: GLB (glTF), Three.js BufferGeometry JSON, Object3D JSON, OBJ, PLY
- **REST API** with FastAPI — call from any language or framework
- **Three.js client** — JavaScript library to load results directly into your scene
- **Docker ready** — one command to run the full stack
- **CPU inference** — no GPU required (GPU supported for faster generation)

## Quick Start

### Docker (Recommended)

```bash
git clone https://github.com/osallak/shaper-ai.git
cd shaper-ai

# Configure your API keys
cp .env.example .env
# Edit .env with your GOOGLE_API_KEY or OPENAI_API_KEY

# Run
docker compose up -d

# Verify
curl http://localhost:8000/health
# → {"status":"healthy"}
```

### Local Setup

```bash
git clone https://github.com/osallak/shaper-ai.git
cd shaper-ai

# Create virtual environment (Python 3.11)
python3.11 -m venv venv
source venv/bin/activate

# Install PyTorch (CPU)
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu

# Install torchmcubes
pip install git+https://github.com/tatsy/torchmcubes.git

# Install dependencies
pip install -r requirements.txt

# Configure
cp .env.example .env
# Edit .env with your API keys

# Run the API
uvicorn api.main:app --port 8000
```

## Usage

### Generate a Point Cloud

```bash
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{"prompt": "dragon", "num_points": 10000}'
```

### Generate a Mesh (GLB)

```bash
curl -X POST http://localhost:8000/generate/mesh \
  -H "Content-Type: application/json" \
  -d '{"prompt": "dragon", "format": "glb"}' \
  --output dragon.glb
```

### Three.js Integration

Use the included JavaScript client:

```javascript
import { ShaperAI } from './examples/client/shaper-client.js';

const shaper = new ShaperAI('http://localhost:8000');

// Load as point cloud
const { points } = await shaper.generatePoints('dragon', { numPoints: 10000 });
scene.add(points);

// Load as mesh
const { mesh } = await shaper.generateMesh('robot');
scene.add(mesh);

// Load as GLB (most compatible)
const { scene: model } = await shaper.generateGLB('sword', gltfLoader);
scene.add(model);
```

Or use the API directly with Three.js loaders:

```javascript
// BufferGeometry (points)
const res = await fetch('/generate/points/threejs', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ prompt: 'dragon', num_points: 10000 })
});
const data = await res.json();
const geometry = new THREE.BufferGeometryLoader().parse(data.geometry);
scene.add(new THREE.Points(geometry, pointsMaterial));

// GLB (mesh)
const glbRes = await fetch('/generate/mesh', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ prompt: 'robot', format: 'glb' })
});
const blob = await glbRes.blob();
new THREE.GLTFLoader().load(URL.createObjectURL(blob), (gltf) => {
    scene.add(gltf.scene);
});
```

## API Reference

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/generate` | POST | Generate point cloud (raw `[x,y,z]` arrays) |
| `/generate/points/threejs` | POST | Point cloud as Three.js BufferGeometry JSON |
| `/generate/mesh` | POST | Mesh in various formats |

### POST `/generate`

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `prompt` | string | *required* | Object description |
| `num_points` | int | 50000 | Points to sample (1K–500K) |

### POST `/generate/mesh`

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `prompt` | string | *required* | Object description |
| `format` | string | `buffer_geometry` | `buffer_geometry` · `three_json` · `glb` · `obj` · `ply` |

### POST `/generate/points/threejs`

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `prompt` | string | *required* | Object description |
| `num_points` | int | 50000 | Points to sample |

## Examples

Interactive demos are in the [`examples/`](examples/) directory:

```bash
# Serve the examples
python3 -m http.server 8083
# Open http://localhost:8083/examples/threejs_test.html
```

| Example | Description |
|---------|-------------|
| [`basic_viewer.html`](examples/basic_viewer.html) | Minimal point cloud viewer |
| [`threejs_demo.html`](examples/threejs_demo.html) | Full Three.js demo with mesh/points toggle and export |
| [`threejs_test.html`](examples/threejs_test.html) | Quick test page with logging |
| [`client/`](examples/client/) | JavaScript client library + TypeScript definitions |

## Architecture

```
Text Prompt
     │
     ▼
┌──────────────────┐
│  Image Generator  │   Gemini 2.5 Flash / DALL-E 3
│  (AI Image Gen)   │   Prompt-engineered for 3D reconstruction
└────────┬─────────┘
         │  RGB Image
         ▼
┌──────────────────┐
│    TripoSR        │   Single-image 3D reconstruction
│  (Image → Mesh)   │   Produces triangulated mesh
└────────┬─────────┘
         │  Trimesh
         ▼
┌──────────────────┐
│    Exporters      │   BufferGeometry, GLB, OBJ, PLY
│  (Mesh → Output)  │   Points extraction & normalization
└────────┬─────────┘
         │
         ▼
    Three.js / Web
```

## Project Structure

```
shaper-ai/
├── api/                        # FastAPI server
│   ├── main.py                 # API endpoints
│   └── models.py               # Request/response schemas
├── pipeline/                   # Core ML pipeline
│   ├── config.py               # Environment & settings
│   ├── image_generator.py      # Gemini / GPT image generation
│   ├── mesh_generator.py       # TripoSR wrapper
│   ├── point_extractor.py      # Mesh → point cloud sampling
│   ├── exporters.py            # Three.js export formats
│   └── pipeline.py             # Orchestrator
├── TripoSR/                    # TripoSR model (vendored)
├── examples/                   # HTML demos & JS client
│   ├── client/                 # JavaScript/TypeScript client
│   ├── basic_viewer.html
│   ├── threejs_demo.html
│   └── threejs_test.html
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
├── LICENSE                     # MIT
└── CONTRIBUTING.md
```

## Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| `GOOGLE_API_KEY` | Google AI API key (for Gemini) | — |
| `OPENAI_API_KEY` | OpenAI API key (for DALL-E) | — |
| `MODEL` | Image generator: `gemini` or `gpt` | `gemini` |
| `TRIPOSR_DEVICE` | `cpu` or `cuda` | `cpu` |

## Contributing

Contributions are welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

Areas where help is appreciated:
- New image generation backends (Stable Diffusion, Flux)
- Additional export formats (USDZ, FBX, STL)
- GPU performance optimization
- React Three Fiber / npm package
- Documentation and tutorials

## Acknowledgments

- [TripoSR](https://github.com/VAST-AI-Research/TripoSR) by Stability AI & Tripo AI — single-image 3D reconstruction
- [Three.js](https://threejs.org/) — 3D rendering for the web

## License

[MIT](LICENSE)
