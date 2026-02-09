# Shaper-AI Examples

Interactive demos and client library for integrating Shaper-AI with Three.js.

## Running the Examples

1. **Start the API server** (Docker):
   ```bash
   docker compose up -d
   ```

2. **Serve the examples** from the project root:
   ```bash
   python3 -m http.server 8083
   ```

3. **Open in browser**: [http://localhost:8083/examples/](http://localhost:8083/examples/)

## Examples

### [`basic_viewer.html`](basic_viewer.html)
Minimal point cloud viewer. Enter a prompt and see the raw point cloud rendered with Three.js.

### [`threejs_demo.html`](threejs_demo.html)
Full-featured demo showing:
- Points vs Mesh toggle
- Multiple export formats (BufferGeometry, Object3D JSON, GLB, OBJ, PLY)
- JSON and GLB download
- Three.js code snippets

### [`threejs_test.html`](threejs_test.html)
Quick test page with logging to verify all API endpoints:
- Health check
- Point cloud generation
- Mesh generation
- GLB loading

## Client Library

The [`client/`](client/) directory contains a JavaScript client for Three.js:

```javascript
import { ShaperAI } from './client/shaper-client.js';

const shaper = new ShaperAI('http://localhost:8000');

// Generate a point cloud
const { points } = await shaper.generatePoints('dragon', { numPoints: 10000 });
scene.add(points);

// Generate a mesh
const { mesh } = await shaper.generateMesh('robot');
scene.add(mesh);

// Generate and load GLB
const { scene: model } = await shaper.generateGLB('sword', gltfLoader);
scene.add(model);
```

See [`client/shaper-client.d.ts`](client/shaper-client.d.ts) for TypeScript definitions.
