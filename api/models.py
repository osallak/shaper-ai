"""
Pydantic models for the Shaper-AI API.
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Any, Dict, Literal


class GenerateRequest(BaseModel):
    """Request model for point cloud generation."""
    prompt: str = Field(..., description="Text description of the 3D object to generate")
    num_points: int = Field(default=50000, ge=1000, le=500000, description="Number of points to generate")


class MeshExportRequest(BaseModel):
    """Request model for mesh generation with export format."""
    prompt: str = Field(..., description="Text description of the 3D object to generate")
    format: Literal["buffer_geometry", "three_json", "glb", "obj", "ply"] = Field(
        default="buffer_geometry",
        description="Export format: buffer_geometry (Three.js), three_json (Three.js Object), glb (glTF binary), obj, or ply"
    )


class GenerateMetadata(BaseModel):
    """Metadata about the generation process."""
    mesh_vertices: int = Field(..., description="Number of vertices in the extracted mesh")
    mesh_faces: int = Field(..., description="Number of faces in the extracted mesh")
    generation_time_ms: int = Field(..., description="Total generation time in milliseconds")
    coordinate_system: str = Field(default="right-handed", description="Coordinate system (right-handed, Y-up)")


class GenerateResponse(BaseModel):
    """Response model for point cloud generation."""
    prompt: str = Field(..., description="Original prompt used for generation")
    num_points: int = Field(..., description="Actual number of points returned")
    points: List[List[float]] = Field(..., description="Array of [x, y, z] coordinates, normalized to [0,1]")
    metadata: GenerateMetadata = Field(..., description="Generation metadata")


class BufferGeometryResponse(BaseModel):
    """Response model for Three.js BufferGeometry format."""
    prompt: str = Field(..., description="Original prompt used for generation")
    format: str = Field(default="buffer_geometry", description="Export format")
    geometry: Dict[str, Any] = Field(..., description="Three.js BufferGeometry JSON object")
    metadata: GenerateMetadata = Field(..., description="Generation metadata")


class ThreeJSObjectResponse(BaseModel):
    """Response model for Three.js Object3D JSON format."""
    prompt: str = Field(..., description="Original prompt used for generation")
    format: str = Field(default="three_json", description="Export format")
    object: Dict[str, Any] = Field(..., description="Three.js Object3D JSON with geometry and material")
    metadata: GenerateMetadata = Field(..., description="Generation metadata")


class ErrorResponse(BaseModel):
    """Error response model."""
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Detailed error information")
