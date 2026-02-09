"""
Main pipeline orchestrator for Text-to-3D point cloud generation.
"""

from typing import List, Optional, Dict, Any
from PIL import Image
import trimesh

from .image_generator import get_image_generator, ImageGenerator
from .mesh_generator import MeshGenerator
from .point_extractor import PointExtractor
from .config import DEFAULT_NUM_POINTS, DEFAULT_IMAGE_PROVIDER


def generate_3d_mesh(
    prompt: str,
    image_provider: str = DEFAULT_IMAGE_PROVIDER,
    image: Optional[Image.Image] = None,
) -> Dict[str, Any]:
    """
    Generate a 3D mesh from a text prompt.
    
    This returns the raw mesh which can be exported to various formats
    for use in Three.js and other web 3D applications.
    
    Args:
        prompt: Text description of the 3D object to generate
        image_provider: "nano_banana" or "gpt" (default: nano_banana)
        image: Optional pre-generated image (skips image generation step)
        
    Returns:
        Dictionary with:
        - mesh: trimesh.Trimesh object
        - mesh_vertices: Number of vertices
        - mesh_faces: Number of faces
    """
    # Step 1: Generate image (or use provided)
    if image is None:
        generator = get_image_generator(image_provider)
        image = generator.generate(prompt)
    
    # Step 2: Generate mesh with TripoSR
    mesh_gen = MeshGenerator()
    mesh = mesh_gen.generate(image)
    
    # Handle scene objects
    if isinstance(mesh, trimesh.Scene):
        mesh = mesh.dump(concatenate=True)
    
    return {
        "mesh": mesh,
        "mesh_vertices": len(mesh.vertices),
        "mesh_faces": len(mesh.faces),
    }


def generate_3d_points(
    prompt: str,
    num_points: int = DEFAULT_NUM_POINTS,
    image_provider: str = DEFAULT_IMAGE_PROVIDER,
    image: Optional[Image.Image] = None,
) -> Dict[str, Any]:
    """
    Generate 3D point coordinates from a text prompt.
    
    This is the main entry point for the pipeline:
    Text Prompt → Image Generation → TripoSR → Mesh → Point Extraction
    
    Args:
        prompt: Text description of the 3D object to generate
        num_points: Number of points to sample (default: 50,000)
        image_provider: "nano_banana" or "gpt" (default: nano_banana)
        image: Optional pre-generated image (skips image generation step)
        
    Returns:
        Dictionary with:
        - points: List of [x, y, z] coordinates, normalized to [0, 1], right-handed Y-up
        - mesh_vertices: Number of vertices in extracted mesh
        - mesh_faces: Number of faces in extracted mesh
    """
    # Step 1: Generate image (or use provided)
    if image is None:
        generator = get_image_generator(image_provider)
        image = generator.generate(prompt)
    
    # Step 2: Generate mesh with TripoSR
    mesh_gen = MeshGenerator()
    mesh = mesh_gen.generate(image)
    
    mesh_vertices = len(mesh.vertices)
    mesh_faces = len(mesh.faces)
    
    # Step 3: Extract points
    extractor = PointExtractor(num_points=num_points)
    points = extractor.extract(mesh)
    
    return {
        "points": points,
        "mesh_vertices": mesh_vertices,
        "mesh_faces": mesh_faces,
    }


def generate_3d_points_from_image(
    image: Image.Image,
    num_points: int = DEFAULT_NUM_POINTS,
) -> Dict[str, Any]:
    """
    Generate 3D point coordinates from an existing image.
    Skips the text-to-image step.
    
    Args:
        image: PIL Image of the object
        num_points: Number of points to sample
        
    Returns:
        Dictionary with points and metadata
    """
    return generate_3d_points(
        prompt="(from image)",
        num_points=num_points,
        image=image,
    )
