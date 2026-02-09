"""
FastAPI server for Shaper-AI text-to-3D point cloud generation.
"""

import time
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response

from .models import (
    GenerateRequest, GenerateResponse, GenerateMetadata, ErrorResponse,
    MeshExportRequest, BufferGeometryResponse, ThreeJSObjectResponse
)
from pipeline import generate_3d_points, generate_3d_mesh, ThreeJSExporter


app = FastAPI(
    title="Shaper-AI",
    description="Text-to-3D point cloud generation API",
    version="1.0.0",
)

# CORS middleware for cross-origin requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.post("/generate", response_model=GenerateResponse, responses={500: {"model": ErrorResponse}})
async def generate(request: GenerateRequest):
    """
    Generate a 3D point cloud from a text prompt.
    
    - **prompt**: Text description of the 3D object (e.g., "dragon", "medieval sword")
    - **num_points**: Number of points to generate (1,000 - 500,000, default: 50,000)
    
    Returns an array of [x, y, z] coordinates normalized to [0, 1] range,
    using a right-handed coordinate system with Y-up.
    """
    start_time = time.time()
    
    try:
        # Generate points using the pipeline
        result = generate_3d_points(
            prompt=request.prompt,
            num_points=request.num_points,
        )
        
        generation_time_ms = int((time.time() - start_time) * 1000)
        
        return GenerateResponse(
            prompt=request.prompt,
            num_points=len(result["points"]),
            points=result["points"],
            metadata=GenerateMetadata(
                mesh_vertices=result["mesh_vertices"],
                mesh_faces=result["mesh_faces"],
                generation_time_ms=generation_time_ms,
                coordinate_system="right-handed",
            )
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={"error": "Generation failed", "detail": str(e)}
        )


@app.post("/generate/mesh", responses={500: {"model": ErrorResponse}})
async def generate_mesh_endpoint(request: MeshExportRequest):
    """
    Generate a 3D mesh from a text prompt and export to Three.js format.
    
    - **prompt**: Text description of the 3D object
    - **format**: Export format - "buffer_geometry", "three_json", "glb", "obj", or "ply"
    
    Returns the mesh in the requested format, ready for Three.js.
    """
    start_time = time.time()
    
    try:
        result = generate_3d_mesh(prompt=request.prompt)
        mesh = result["mesh"]
        generation_time_ms = int((time.time() - start_time) * 1000)
        
        exporter = ThreeJSExporter()
        
        if request.format == "buffer_geometry":
            geometry = exporter.mesh_to_buffer_geometry(mesh)
            return BufferGeometryResponse(
                prompt=request.prompt,
                format="buffer_geometry",
                geometry=geometry,
                metadata=GenerateMetadata(
                    mesh_vertices=result["mesh_vertices"],
                    mesh_faces=result["mesh_faces"],
                    generation_time_ms=generation_time_ms,
                    coordinate_system="right-handed",
                )
            )
        
        elif request.format == "three_json":
            obj_json = exporter.mesh_to_three_json(mesh, name=request.prompt[:20])
            return ThreeJSObjectResponse(
                prompt=request.prompt,
                format="three_json",
                object=obj_json,
                metadata=GenerateMetadata(
                    mesh_vertices=result["mesh_vertices"],
                    mesh_faces=result["mesh_faces"],
                    generation_time_ms=generation_time_ms,
                    coordinate_system="right-handed",
                )
            )
        
        elif request.format == "glb":
            glb_data = exporter.mesh_to_gltf(mesh)
            return Response(
                content=glb_data,
                media_type="model/gltf-binary",
                headers={
                    "Content-Disposition": f'attachment; filename="{request.prompt[:20]}.glb"',
                    "X-Generation-Time-Ms": str(generation_time_ms),
                    "X-Mesh-Vertices": str(result["mesh_vertices"]),
                    "X-Mesh-Faces": str(result["mesh_faces"]),
                }
            )
        
        elif request.format == "obj":
            obj_data = exporter.mesh_to_obj(mesh)
            return Response(
                content=obj_data,
                media_type="text/plain",
                headers={
                    "Content-Disposition": f'attachment; filename="{request.prompt[:20]}.obj"',
                    "X-Generation-Time-Ms": str(generation_time_ms),
                }
            )
        
        elif request.format == "ply":
            # Extract points from mesh for PLY export
            points = mesh.vertices.tolist()
            ply_data = exporter.points_to_ply(points)
            return Response(
                content=ply_data,
                media_type="text/plain",
                headers={
                    "Content-Disposition": f'attachment; filename="{request.prompt[:20]}.ply"',
                    "X-Generation-Time-Ms": str(generation_time_ms),
                }
            )
        
        else:
            raise HTTPException(status_code=400, detail=f"Unknown format: {request.format}")
            
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={"error": "Mesh generation failed", "detail": str(e)}
        )


@app.post("/generate/points/threejs", response_model=BufferGeometryResponse, responses={500: {"model": ErrorResponse}})
async def generate_points_threejs(request: GenerateRequest):
    """
    Generate a point cloud and return it as Three.js BufferGeometry JSON.
    Can be loaded directly with THREE.BufferGeometryLoader.
    """
    start_time = time.time()
    
    try:
        result = generate_3d_points(
            prompt=request.prompt,
            num_points=request.num_points,
        )
        
        generation_time_ms = int((time.time() - start_time) * 1000)
        
        exporter = ThreeJSExporter()
        colors = exporter.generate_height_colors(result["points"])
        geometry = exporter.points_to_buffer_geometry(result["points"], colors)
        
        return BufferGeometryResponse(
            prompt=request.prompt,
            format="buffer_geometry",
            geometry=geometry,
            metadata=GenerateMetadata(
                mesh_vertices=result["mesh_vertices"],
                mesh_faces=result["mesh_faces"],
                generation_time_ms=generation_time_ms,
                coordinate_system="right-handed",
            )
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={"error": "Generation failed", "detail": str(e)}
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
