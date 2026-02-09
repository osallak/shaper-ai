/**
 * Shaper-AI Client Library for Three.js
 * 
 * A lightweight client for generating 3D shapes from text prompts
 * and loading them directly into Three.js scenes.
 * 
 * @example
 * ```javascript
 * import * as THREE from 'three';
 * import { ShaperAI } from './shaper-client.js';
 * 
 * const shaper = new ShaperAI('http://localhost:8000');
 * 
 * // Generate and load a point cloud
 * const points = await shaper.generatePoints('dragon', { numPoints: 10000 });
 * scene.add(points);
 * 
 * // Generate and load a mesh
 * const mesh = await shaper.generateMesh('robot');
 * scene.add(mesh);
 * ```
 */

class ShaperAI {
    /**
     * Create a Shaper-AI client
     * @param {string} apiUrl - Base URL of the Shaper-AI API
     */
    constructor(apiUrl = 'http://localhost:8000') {
        this.apiUrl = apiUrl.replace(/\/$/, ''); // Remove trailing slash
    }

    /**
     * Generate a point cloud from a text prompt
     * @param {string} prompt - Text description of the 3D object
     * @param {Object} options - Generation options
     * @param {number} [options.numPoints=10000] - Number of points to generate
     * @param {number} [options.pointSize=0.008] - Size of each point
     * @param {boolean} [options.useVertexColors=true] - Use height-based coloring
     * @param {THREE.Color|number} [options.color=0x00d4ff] - Point color (if not using vertex colors)
     * @returns {Promise<{points: THREE.Points, metadata: Object}>}
     */
    async generatePoints(prompt, options = {}) {
        const {
            numPoints = 10000,
            pointSize = 0.008,
            useVertexColors = true,
            color = 0x00d4ff
        } = options;

        const response = await fetch(`${this.apiUrl}/generate/points/threejs`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ prompt, num_points: numPoints })
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to generate points');
        }

        const data = await response.json();

        // Parse the BufferGeometry
        const loader = new THREE.BufferGeometryLoader();
        const geometry = loader.parse(data.geometry);

        const material = new THREE.PointsMaterial({
            size: pointSize,
            vertexColors: useVertexColors && geometry.attributes.color,
            color: useVertexColors ? undefined : color,
            sizeAttenuation: true
        });

        const points = new THREE.Points(geometry, material);
        points.name = prompt;
        points.userData = { prompt, metadata: data.metadata };

        return { points, metadata: data.metadata };
    }

    /**
     * Generate a mesh from a text prompt
     * @param {string} prompt - Text description of the 3D object
     * @param {Object} options - Generation options
     * @param {THREE.Material} [options.material] - Custom material (optional)
     * @param {number} [options.color=0x00d4ff] - Mesh color
     * @param {number} [options.roughness=0.5] - Material roughness
     * @param {number} [options.metalness=0.3] - Material metalness
     * @param {boolean} [options.normalize=true] - Normalize to [0,1] range
     * @returns {Promise<{mesh: THREE.Mesh, metadata: Object}>}
     */
    async generateMesh(prompt, options = {}) {
        const {
            material,
            color = 0x00d4ff,
            roughness = 0.5,
            metalness = 0.3,
            normalize = true
        } = options;

        const response = await fetch(`${this.apiUrl}/generate/mesh`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ prompt, format: 'buffer_geometry' })
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to generate mesh');
        }

        const data = await response.json();

        const loader = new THREE.BufferGeometryLoader();
        const geometry = loader.parse(data.geometry);

        const meshMaterial = material || new THREE.MeshStandardMaterial({
            color,
            roughness,
            metalness,
            side: THREE.DoubleSide
        });

        const mesh = new THREE.Mesh(geometry, meshMaterial);
        mesh.name = prompt;
        mesh.userData = { prompt, metadata: data.metadata };

        return { mesh, metadata: data.metadata };
    }

    /**
     * Generate and load a GLB model
     * @param {string} prompt - Text description of the 3D object
     * @param {THREE.GLTFLoader} gltfLoader - An instance of GLTFLoader
     * @returns {Promise<{scene: THREE.Group, metadata: Object}>}
     */
    async generateGLB(prompt, gltfLoader) {
        const response = await fetch(`${this.apiUrl}/generate/mesh`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ prompt, format: 'glb' })
        });

        if (!response.ok) {
            throw new Error('Failed to generate GLB');
        }

        const metadata = {
            mesh_vertices: parseInt(response.headers.get('X-Mesh-Vertices')),
            mesh_faces: parseInt(response.headers.get('X-Mesh-Faces')),
            generation_time_ms: parseInt(response.headers.get('X-Generation-Time-Ms'))
        };

        const blob = await response.blob();
        const url = URL.createObjectURL(blob);

        return new Promise((resolve, reject) => {
            gltfLoader.load(
                url,
                (gltf) => {
                    URL.revokeObjectURL(url);
                    gltf.scene.name = prompt;
                    gltf.scene.userData = { prompt, metadata };
                    resolve({ scene: gltf.scene, metadata });
                },
                undefined,
                (error) => {
                    URL.revokeObjectURL(url);
                    reject(error);
                }
            );
        });
    }

    /**
     * Generate raw point data (without Three.js objects)
     * @param {string} prompt - Text description of the 3D object
     * @param {number} [numPoints=10000] - Number of points
     * @returns {Promise<{points: Array<[number,number,number]>, metadata: Object}>}
     */
    async generateRawPoints(prompt, numPoints = 10000) {
        const response = await fetch(`${this.apiUrl}/generate`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ prompt, num_points: numPoints })
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to generate points');
        }

        const data = await response.json();
        return { points: data.points, metadata: data.metadata };
    }

    /**
     * Download GLB file for a prompt
     * @param {string} prompt - Text description of the 3D object
     * @param {string} [filename] - Custom filename
     */
    async downloadGLB(prompt, filename) {
        const response = await fetch(`${this.apiUrl}/generate/mesh`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ prompt, format: 'glb' })
        });

        if (!response.ok) {
            throw new Error('Failed to generate GLB');
        }

        const blob = await response.blob();
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = filename || `${prompt.substring(0, 20)}.glb`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
    }

    /**
     * Check if the API is available
     * @returns {Promise<boolean>}
     */
    async healthCheck() {
        try {
            const response = await fetch(`${this.apiUrl}/health`);
            return response.ok;
        } catch {
            return false;
        }
    }
}

// Export for different module systems
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { ShaperAI };
}

if (typeof window !== 'undefined') {
    window.ShaperAI = ShaperAI;
}

export { ShaperAI };
