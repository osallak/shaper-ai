#!/usr/bin/env python3
"""
Convert TripoSR mesh output to dense point cloud JSON for WebGPU frontend.
Samples points from mesh surface for high-quality visualization.
"""

import numpy as np
import trimesh
import json
import argparse
import os


def sample_points_from_mesh(mesh_path: str, num_points: int = 50000, include_vertices: bool = True):
    """
    Sample points from a mesh surface.
    
    Args:
        mesh_path: Path to the OBJ mesh file
        num_points: Number of points to sample from surface
        include_vertices: Also include mesh vertices (for exact geometry)
    
    Returns:
        dict with points, colors, and metadata
    """
    print(f"Loading mesh from: {mesh_path}")
    mesh = trimesh.load(mesh_path)
    
    if isinstance(mesh, trimesh.Scene):
        # If it's a scene, get all geometries
        mesh = mesh.dump(concatenate=True)
    
    print(f"Mesh loaded: {len(mesh.vertices)} vertices, {len(mesh.faces)} faces")
    
    # Sample points from surface
    print(f"Sampling {num_points} points from mesh surface...")
    sampled_points, face_indices = mesh.sample(num_points, return_index=True)
    
    # Get colors for sampled points (from vertex colors interpolated)
    if mesh.visual.vertex_colors is not None:
        # Get vertex colors for each face
        face_vertices = mesh.faces[face_indices]
        vertex_colors = mesh.visual.vertex_colors[:, :3] / 255.0  # Normalize to 0-1
        
        # Simple: use average color of face vertices
        sampled_colors = vertex_colors[face_vertices].mean(axis=1)
    else:
        # Default to red if no colors
        sampled_colors = np.ones((len(sampled_points), 3)) * [0.8, 0.2, 0.1]
    
    all_points = sampled_points
    all_colors = sampled_colors
    
    # Optionally include original vertices for exact geometry
    if include_vertices:
        print(f"Including {len(mesh.vertices)} mesh vertices...")
        if mesh.visual.vertex_colors is not None:
            vertex_colors = mesh.visual.vertex_colors[:, :3] / 255.0
        else:
            vertex_colors = np.ones((len(mesh.vertices), 3)) * [0.8, 0.2, 0.1]
        
        all_points = np.vstack([mesh.vertices, sampled_points])
        all_colors = np.vstack([vertex_colors, sampled_colors])
    
    print(f"Total points: {len(all_points)}")
    
    # Normalize to [0, 1] range
    min_coords = all_points.min(axis=0)
    max_coords = all_points.max(axis=0)
    center = (min_coords + max_coords) / 2
    scale = (max_coords - min_coords).max()
    
    normalized_points = (all_points - center) / scale + 0.5  # Center at 0.5
    
    # Create output dictionary
    output = {
        "points": normalized_points.tolist(),
        "colors": all_colors.tolist(),
        "num_points": len(all_points),
        "num_sampled": num_points,
        "num_vertices": len(mesh.vertices) if include_vertices else 0,
        "original_bounds": {
            "min": min_coords.tolist(),
            "max": max_coords.tolist(),
            "center": center.tolist(),
            "scale": float(scale)
        },
        # Flat array for direct Float32Array usage
        "flat_points": normalized_points.flatten().tolist(),
        "flat_colors": all_colors.flatten().tolist()
    }
    
    return output


def main():
    parser = argparse.ArgumentParser(description="Convert mesh to point cloud JSON")
    parser.add_argument("mesh_path", help="Path to OBJ mesh file")
    parser.add_argument("--output", "-o", default="pointcloud.json", help="Output JSON path")
    parser.add_argument("--num-points", "-n", type=int, default=50000, help="Number of surface points to sample")
    parser.add_argument("--no-vertices", action="store_true", help="Don't include mesh vertices")
    
    args = parser.parse_args()
    
    if not os.path.exists(args.mesh_path):
        print(f"Error: Mesh file not found: {args.mesh_path}")
        return
    
    result = sample_points_from_mesh(
        args.mesh_path,
        num_points=args.num_points,
        include_vertices=not args.no_vertices
    )
    
    print(f"\nSaving to: {args.output}")
    with open(args.output, 'w') as f:
        json.dump(result, f)
    
    print(f"\n=== OUTPUT SUMMARY ===")
    print(f"Total points: {result['num_points']:,}")
    print(f"  - Mesh vertices: {result['num_vertices']:,}")
    print(f"  - Surface samples: {result['num_sampled']:,}")
    print(f"Output file: {args.output}")
    print(f"File size: {os.path.getsize(args.output) / 1024 / 1024:.2f} MB")


if __name__ == "__main__":
    main()
