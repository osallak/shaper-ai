"""
Export utilities for Three.js and web 3D formats.
"""

import json
import base64
import struct
import numpy as np
import trimesh
from typing import List, Dict, Any, Optional
from io import BytesIO


class ThreeJSExporter:
    """
    Export meshes and point clouds to Three.js compatible formats.
    """
    
    @staticmethod
    def points_to_buffer_geometry(points: List[List[float]], colors: Optional[List[List[float]]] = None) -> Dict[str, Any]:
        """
        Convert points to Three.js BufferGeometry JSON format.
        Can be loaded directly with THREE.BufferGeometryLoader.
        
        Args:
            points: List of [x, y, z] coordinates
            colors: Optional list of [r, g, b] colors (0-1 range)
            
        Returns:
            Three.js BufferGeometry JSON object
        """
        positions = []
        for p in points:
            positions.extend(p)
        
        geometry = {
            "metadata": {
                "version": 4.5,
                "type": "BufferGeometry",
                "generator": "Shaper-AI"
            },
            "uuid": None,  # Will be assigned by Three.js
            "type": "BufferGeometry",
            "data": {
                "attributes": {
                    "position": {
                        "itemSize": 3,
                        "type": "Float32Array",
                        "array": positions
                    }
                }
            }
        }
        
        if colors:
            color_array = []
            for c in colors:
                color_array.extend(c)
            geometry["data"]["attributes"]["color"] = {
                "itemSize": 3,
                "type": "Float32Array",
                "array": color_array
            }
        
        return geometry
    
    @staticmethod
    def mesh_to_buffer_geometry(mesh: trimesh.Trimesh, include_normals: bool = True) -> Dict[str, Any]:
        """
        Convert a trimesh to Three.js BufferGeometry JSON format.
        Can be loaded directly with THREE.BufferGeometryLoader.
        
        Args:
            mesh: trimesh.Trimesh object
            include_normals: Include vertex normals
            
        Returns:
            Three.js BufferGeometry JSON object
        """
        if isinstance(mesh, trimesh.Scene):
            mesh = mesh.dump(concatenate=True)
        
        # Flatten vertices for BufferGeometry
        vertices = mesh.vertices.flatten().tolist()
        
        # Get faces as flat array (Three.js expects flat indices)
        indices = mesh.faces.flatten().tolist()
        
        geometry = {
            "metadata": {
                "version": 4.5,
                "type": "BufferGeometry",
                "generator": "Shaper-AI"
            },
            "uuid": None,
            "type": "BufferGeometry",
            "data": {
                "attributes": {
                    "position": {
                        "itemSize": 3,
                        "type": "Float32Array",
                        "array": vertices
                    }
                },
                "index": {
                    "type": "Uint32Array",
                    "array": indices
                }
            }
        }
        
        if include_normals and mesh.vertex_normals is not None:
            normals = mesh.vertex_normals.flatten().tolist()
            geometry["data"]["attributes"]["normal"] = {
                "itemSize": 3,
                "type": "Float32Array",
                "array": normals
            }
        
        # Include vertex colors if available
        if mesh.visual and hasattr(mesh.visual, 'vertex_colors') and mesh.visual.vertex_colors is not None:
            colors = (mesh.visual.vertex_colors[:, :3] / 255.0).flatten().tolist()
            geometry["data"]["attributes"]["color"] = {
                "itemSize": 3,
                "type": "Float32Array",
                "array": colors
            }
        
        return geometry
    
    @staticmethod
    def mesh_to_gltf(mesh: trimesh.Trimesh) -> bytes:
        """
        Export mesh to glTF 2.0 binary format (.glb).
        This is the most widely supported format for web 3D.
        
        Args:
            mesh: trimesh.Trimesh object
            
        Returns:
            GLB file bytes
        """
        if isinstance(mesh, trimesh.Scene):
            scene = mesh
        else:
            scene = trimesh.Scene(geometry=mesh)
        
        return scene.export(file_type='glb')
    
    @staticmethod
    def mesh_to_obj(mesh: trimesh.Trimesh) -> str:
        """
        Export mesh to OBJ format.
        
        Args:
            mesh: trimesh.Trimesh object
            
        Returns:
            OBJ file content as string
        """
        if isinstance(mesh, trimesh.Scene):
            mesh = mesh.dump(concatenate=True)
        
        return mesh.export(file_type='obj')
    
    @staticmethod
    def points_to_ply(points: List[List[float]], colors: Optional[List[List[float]]] = None) -> str:
        """
        Export points to PLY format (ASCII).
        Can be loaded with THREE.PLYLoader.
        
        Args:
            points: List of [x, y, z] coordinates
            colors: Optional list of [r, g, b] colors (0-1 range)
            
        Returns:
            PLY file content as string
        """
        has_colors = colors is not None and len(colors) == len(points)
        
        header = [
            "ply",
            "format ascii 1.0",
            f"element vertex {len(points)}",
            "property float x",
            "property float y", 
            "property float z",
        ]
        
        if has_colors:
            header.extend([
                "property uchar red",
                "property uchar green",
                "property uchar blue"
            ])
        
        header.append("end_header")
        
        lines = header.copy()
        
        for i, p in enumerate(points):
            if has_colors:
                c = colors[i]
                r, g, b = int(c[0] * 255), int(c[1] * 255), int(c[2] * 255)
                lines.append(f"{p[0]} {p[1]} {p[2]} {r} {g} {b}")
            else:
                lines.append(f"{p[0]} {p[1]} {p[2]}")
        
        return "\n".join(lines)
    
    @staticmethod
    def generate_height_colors(points: List[List[float]], 
                               hue_start: float = 0.55, 
                               hue_range: float = 0.3) -> List[List[float]]:
        """
        Generate colors based on Y-height for visualization.
        
        Args:
            points: List of [x, y, z] coordinates
            hue_start: Starting hue value (0-1)
            hue_range: Range of hue variation
            
        Returns:
            List of [r, g, b] colors (0-1 range)
        """
        import colorsys
        
        colors = []
        for p in points:
            h = hue_start + p[1] * hue_range
            s = 0.8
            l = 0.5 + p[1] * 0.2
            r, g, b = colorsys.hls_to_rgb(h, l, s)
            colors.append([r, g, b])
        
        return colors
    
    @staticmethod
    def mesh_to_three_json(mesh: trimesh.Trimesh, name: str = "generated_mesh") -> Dict[str, Any]:
        """
        Export mesh to Three.js Object3D JSON format.
        This format includes both geometry and a basic material.
        Can be loaded with THREE.ObjectLoader.
        
        Args:
            mesh: trimesh.Trimesh object
            name: Name for the object
            
        Returns:
            Three.js Object3D JSON
        """
        if isinstance(mesh, trimesh.Scene):
            mesh = mesh.dump(concatenate=True)
        
        # Normalize mesh to [0, 1] range
        vertices = mesh.vertices.copy()
        min_coords = vertices.min(axis=0)
        max_coords = vertices.max(axis=0)
        center = (min_coords + max_coords) / 2
        scale = (max_coords - min_coords).max()
        if scale == 0:
            scale = 1.0
        vertices = (vertices - center) / scale + 0.5
        
        geometry_uuid = "geometry_" + str(hash(name) % 10000)
        material_uuid = "material_" + str(hash(name) % 10000)
        object_uuid = "object_" + str(hash(name) % 10000)
        
        return {
            "metadata": {
                "version": 4.5,
                "type": "Object",
                "generator": "Shaper-AI"
            },
            "geometries": [{
                "uuid": geometry_uuid,
                "type": "BufferGeometry",
                "data": {
                    "attributes": {
                        "position": {
                            "itemSize": 3,
                            "type": "Float32Array",
                            "array": vertices.flatten().tolist()
                        },
                        "normal": {
                            "itemSize": 3,
                            "type": "Float32Array",
                            "array": mesh.vertex_normals.flatten().tolist()
                        }
                    },
                    "index": {
                        "type": "Uint32Array",
                        "array": mesh.faces.flatten().tolist()
                    }
                }
            }],
            "materials": [{
                "uuid": material_uuid,
                "type": "MeshStandardMaterial",
                "color": 0x00d4ff,
                "roughness": 0.5,
                "metalness": 0.3,
                "side": 2  # DoubleSide
            }],
            "object": {
                "uuid": object_uuid,
                "type": "Mesh",
                "name": name,
                "geometry": geometry_uuid,
                "material": material_uuid,
                "matrix": [1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1]
            }
        }
