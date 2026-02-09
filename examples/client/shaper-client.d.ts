/**
 * TypeScript type definitions for Shaper-AI Client
 */

import * as THREE from 'three';
import { GLTFLoader, GLTF } from 'three/examples/jsm/loaders/GLTFLoader';

export interface GenerateMetadata {
    mesh_vertices: number;
    mesh_faces: number;
    generation_time_ms: number;
    coordinate_system: string;
}

export interface PointsOptions {
    /** Number of points to generate (default: 10000) */
    numPoints?: number;
    /** Size of each point (default: 0.008) */
    pointSize?: number;
    /** Use height-based vertex coloring (default: true) */
    useVertexColors?: boolean;
    /** Point color when not using vertex colors (default: 0x00d4ff) */
    color?: THREE.ColorRepresentation;
}

export interface MeshOptions {
    /** Custom material to use */
    material?: THREE.Material;
    /** Mesh color (default: 0x00d4ff) */
    color?: THREE.ColorRepresentation;
    /** Material roughness (default: 0.5) */
    roughness?: number;
    /** Material metalness (default: 0.3) */
    metalness?: number;
    /** Normalize mesh to [0,1] range (default: true) */
    normalize?: boolean;
}

export interface PointsResult {
    points: THREE.Points;
    metadata: GenerateMetadata;
}

export interface MeshResult {
    mesh: THREE.Mesh;
    metadata: GenerateMetadata;
}

export interface GLBResult {
    scene: THREE.Group;
    metadata: GenerateMetadata;
}

export interface RawPointsResult {
    points: [number, number, number][];
    metadata: GenerateMetadata;
}

export declare class ShaperAI {
    /**
     * Create a Shaper-AI client
     * @param apiUrl - Base URL of the Shaper-AI API (default: 'http://localhost:8000')
     */
    constructor(apiUrl?: string);

    /**
     * Generate a point cloud from a text prompt
     * @param prompt - Text description of the 3D object
     * @param options - Generation options
     */
    generatePoints(prompt: string, options?: PointsOptions): Promise<PointsResult>;

    /**
     * Generate a mesh from a text prompt
     * @param prompt - Text description of the 3D object
     * @param options - Generation options
     */
    generateMesh(prompt: string, options?: MeshOptions): Promise<MeshResult>;

    /**
     * Generate and load a GLB model
     * @param prompt - Text description of the 3D object
     * @param gltfLoader - An instance of GLTFLoader
     */
    generateGLB(prompt: string, gltfLoader: GLTFLoader): Promise<GLBResult>;

    /**
     * Generate raw point data (without Three.js objects)
     * @param prompt - Text description of the 3D object
     * @param numPoints - Number of points (default: 10000)
     */
    generateRawPoints(prompt: string, numPoints?: number): Promise<RawPointsResult>;

    /**
     * Download GLB file for a prompt
     * @param prompt - Text description of the 3D object
     * @param filename - Custom filename
     */
    downloadGLB(prompt: string, filename?: string): Promise<void>;

    /**
     * Check if the API is available
     */
    healthCheck(): Promise<boolean>;
}
