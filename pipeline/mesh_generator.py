"""
TripoSR mesh generation wrapper.
"""

import sys
import os
from PIL import Image
import trimesh
import numpy as np

from .config import TRIPOSR_PATH, TRIPOSR_DEVICE


class MeshGenerator:
    """
    Wrapper around TripoSR for generating 3D meshes from images.
    Uses singleton pattern to load model only once.
    """
    
    _instance = None
    _model = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if MeshGenerator._model is None:
            self._load_model()
    
    def _load_model(self):
        """Load the TripoSR model."""
        # Add TripoSR to path
        if TRIPOSR_PATH not in sys.path:
            sys.path.insert(0, TRIPOSR_PATH)
        
        import torch
        from tsr.system import TSR
        
        MeshGenerator._model = TSR.from_pretrained(
            "stabilityai/TripoSR",
            config_name="config.yaml",
            weight_name="model.ckpt",
        )
        MeshGenerator._model.renderer.set_chunk_size(8192)
        MeshGenerator._model.to(TRIPOSR_DEVICE)
    
    def generate(self, image: Image.Image, remove_background: bool = True) -> trimesh.Trimesh:
        """
        Generate a 3D mesh from an image.
        
        Args:
            image: PIL Image of the object
            remove_background: Whether to remove background (recommended)
            
        Returns:
            trimesh.Trimesh object
        """
        import torch
        from tsr.utils import remove_background as rembg_remove, resize_foreground
        
        # Ensure RGB first for rembg
        if image.mode != "RGB":
            image = image.convert("RGB")
        
        # Remove background (returns RGBA with transparent bg)
        if remove_background:
            image = rembg_remove(image)
        
        # Resize and center (requires RGBA)
        if image.mode != "RGBA":
            image = image.convert("RGBA")
        image = resize_foreground(image, ratio=0.85)
        
        # Composite onto GRAY background (0.5) - matches TripoSR's run.py exactly
        img_array = np.array(image).astype(np.float32) / 255.0
        alpha = img_array[:, :, 3:4]
        rgb = img_array[:, :, :3]
        
        # Use soft alpha, composite onto gray background (0.5)
        composited = rgb * alpha + (1 - alpha) * 0.5
        image = Image.fromarray((composited * 255).astype(np.uint8))
        
        # Run model
        with torch.no_grad():
            scene_codes = MeshGenerator._model([image], device=TRIPOSR_DEVICE)
        
        # Extract mesh
        meshes = MeshGenerator._model.extract_mesh(
            scene_codes, 
            has_vertex_color=True,
            resolution=256,
            threshold=25.0
        )
        
        if not meshes:
            raise RuntimeError("Failed to extract mesh from TripoSR")
        
        return meshes[0]

