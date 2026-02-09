"""
Extract XYZ points from a 3D mesh.
"""

import numpy as np
import trimesh
from typing import List

from .config import DEFAULT_NUM_POINTS, NORMALIZE_RANGE


class PointExtractor:
    """
    Extracts point coordinates from a 3D mesh.
    Outputs only XYZ values (no colors) normalized to [0, 1].
    """
    
    def __init__(self, num_points: int = DEFAULT_NUM_POINTS, include_vertices: bool = True):
        """
        Args:
            num_points: Number of points to sample from mesh surface
            include_vertices: Also include mesh vertices for exact geometry
        """
        self.num_points = num_points
        self.include_vertices = include_vertices
    
    def extract(self, mesh: trimesh.Trimesh) -> List[List[float]]:
        """
        Extract point coordinates from mesh.
        
        Args:
            mesh: trimesh.Trimesh object
            
        Returns:
            List of [x, y, z] coordinates, normalized to [0, 1]
            Returns exactly num_points points.
        """
        # Handle scene objects
        if isinstance(mesh, trimesh.Scene):
            mesh = mesh.dump(concatenate=True)
        
        
        num_vertices = len(mesh.vertices)
        
        if self.include_vertices and num_vertices <= self.num_points:
            # Use all vertices + sample the rest from surface
            vertices = mesh.vertices
            remaining = self.num_points - num_vertices
            
            if remaining > 0:
                sampled_points, _ = mesh.sample(remaining, return_index=True)
                all_points = np.vstack([vertices, sampled_points])
            else:
                all_points = vertices
        else:
            # Just sample from surface
            all_points, _ = mesh.sample(self.num_points, return_index=True)
        
        # Normalize to [0, 1] range
        all_points = self._normalize(all_points)
        
        # Ensure exactly num_points (truncate if needed)
        all_points = all_points[:self.num_points]
        
        
        # Convert to list of [x, y, z]
        return all_points.tolist()
    
    def _normalize(self, points: np.ndarray) -> np.ndarray:
        """Normalize points to [0, 1] range, centered."""
        min_coords = points.min(axis=0)
        max_coords = points.max(axis=0)
        center = (min_coords + max_coords) / 2
        scale = (max_coords - min_coords).max()
        
        if scale == 0:
            scale = 1.0  # Prevent division by zero
        
        # Center at 0.5 in the [0, 1] range
        normalized = (points - center) / scale + 0.5
        
        # Clip to ensure we're in [0, 1]
        normalized = np.clip(normalized, NORMALIZE_RANGE[0], NORMALIZE_RANGE[1])
        
        return normalized
