"""
Abstracted image generation with support for multiple providers.
"""

import os
from abc import ABC, abstractmethod
from PIL import Image
from io import BytesIO
import base64

from .config import GOOGLE_API_KEY, OPENAI_API_KEY


class ImageGenerator(ABC):
    """Abstract base class for image generators."""
    
    @abstractmethod
    def generate(self, prompt: str) -> Image.Image:
        """
        Generate an image from a text prompt.
        
        Args:
            prompt: Text description of the object to generate
            
        Returns:
            PIL Image optimized for 3D reconstruction
        """
        pass


class NanoBananaGenerator(ImageGenerator):
    """
    Image generator using Google's Nano Banana (Gemini 2.5 Flash Image).
    Optimized for TripoSR 3D reconstruction with production-level prompt engineering.
    """
    
    # Production-level system prompt for 3D-optimized image generation
    SYSTEM_PROMPT = """You are a professional 3D asset image generator specialized in creating images 
optimized for single-view 3D reconstruction. Your output will be processed by TripoSR, a state-of-the-art 
image-to-3D model that works best with specific image characteristics.

## CRITICAL REQUIREMENTS FOR 3D RECONSTRUCTION:

### Background
- MUST use solid neutral gray background (#808080 / RGB 128,128,128)
- NO gradients, patterns, or textures in background
- NO environmental elements (sky, walls, floors, etc.)

### Object Presentation  
- Single isolated object, perfectly centered
- FREESTANDING presentation (no stands, bases, or supports unless part of object)
- Front-facing or 3/4 view angle (show most defining features)
- Object MUST be fully visible with wide safety margin (padding) on all sides
- Object should fill approx 65-75% of frame to GUARANTEE no cropping
- ENTIRE object from top to bottom, left to right must be inside frame

### Visual Style & Maturity
- PHOTOREALISTIC rendering or high-end CGI style
- REAL WORLD SCALE implied (e.g., a car looks like a real car, not a toy car)
- Mature, professional aesthetic (avoid chibi, cartoon, or caricature styles)
- High-frequency detail on textures (scratches, material grain, imperfections)
- Volumetric lighting giving clear definition to the shape

### Materiality
- Clear distinction between materials (metal vs rubber vs cloth)
- Realistic light interaction (specular hits on glossy surfaces)
- Solid structures (avoid paper-thin surfaces or "origami" looks)

### What to AVOID (Negative Constraints)
- CROPPING, CUT-OFF PARTS, OBJECT TOUCHING EDGES
- SHADOWS (including contact shadows) - object must appear to float
- TOYS, MINIATURES, PLASTIC MODELS (unless explicitly requested)
- CARTOONS, ANIMATION STYLE, CHIBI
- PAPER, ORIGAMI, CARDBOARD CUTOUTS
- LOW POLY, VOXEL, BLOCKY STYLES
- 2D illustrations, sketches, drawings
- Complex backgrounds, text, watermarks

### Style Reference
Think: High-end VFX asset turnover, automotive studio photography, 
museum artifact archival photography, or cinematic prop usage."""

    def __init__(self):
        if not GOOGLE_API_KEY:
            raise ValueError("GOOGLE_API_KEY environment variable not set")
        
        from google import genai
        from google.genai import types
        self.client = genai.Client(api_key=GOOGLE_API_KEY)
        self.types = types
    
    def _build_prompt(self, user_concept: str) -> str:
        """
        Build a production-quality prompt from user's simple concept.
        
        Args:
            user_concept: Simple description like "robot", "chair", "dragon"
            
        Returns:
            Fully engineered prompt optimized for 3D reconstruction
        """
        # Clean and normalize the user input
        concept = user_concept.strip().lower()
        
        # Build the optimized prompt
        prompt = f"""{self.SYSTEM_PROMPT}

## USER REQUEST
Create a 3D-reconstruction-ready image of: {concept}

## YOUR TASK
Generate a single, clean image of this object following ALL the requirements above.
The image must be suitable for automatic 3D mesh generation - prioritize clarity and 
geometric readability over artistic style."""
        
        return prompt
    
    def generate(self, prompt: str) -> Image.Image:
        """Generate image using Nano Banana with production-level prompt engineering."""
        
        # Build the full engineered prompt
        full_prompt = self._build_prompt(prompt)
        
        response = self.client.models.generate_content(
            model="gemini-2.5-flash-image",
            contents=[full_prompt],
            config=self.types.GenerateContentConfig(
                response_modalities=['Image'],
                image_config=self.types.ImageConfig(
                    aspect_ratio="1:1",
                )
            )
        )
        
        # Extract image from response
        for part in response.parts:
            if part.inline_data is not None:
                image_bytes = part.inline_data.data
                pil_image = Image.open(BytesIO(image_bytes))
                return pil_image.convert("RGB")
        
        raise RuntimeError("Failed to generate image from Nano Banana API")


class GPTImageGenerator(ImageGenerator):
    """
    Image generator using OpenAI's DALL-E API.
    Optimized for TripoSR 3D reconstruction with production-level prompt engineering.
    Requires OPENAI_API_KEY environment variable.
    """
    
    def __init__(self):
        if not OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY environment variable not set")
        
        from openai import OpenAI
        self.client = OpenAI(api_key=OPENAI_API_KEY)
    
    def _build_prompt(self, user_concept: str) -> str:
        """
        Build a production-quality prompt from user's simple concept.
        Matches the Gemini prompt engineering for consistent 3D reconstruction results.
        
        Args:
            user_concept: Simple description like "robot", "chair", "dragon"
            
        Returns:
            Fully engineered prompt optimized for 3D reconstruction
        """
        concept = user_concept.strip()
        
        # DALL-E 3 prompt optimized for 3D reconstruction (matching Gemini's requirements)
        prompt = f"""Professional 3D asset photography of: {concept}

CRITICAL REQUIREMENTS:
- Solid neutral gray background (#808080), absolutely NO gradients or patterns
- Single isolated object, perfectly centered in frame
- Object fills 65-75% of frame with wide safety margins - NO cropping or cut-off parts
- Front-facing or 3/4 view angle showing most defining features
- Freestanding presentation - NO stands, bases, pedestals, or ground plane
- Object appears to float with NO shadows (including NO contact shadows)

VISUAL STYLE:
- Photorealistic rendering or high-end CGI quality
- Real world scale (NOT a toy, miniature, or model)
- Mature professional aesthetic - NOT cartoon, chibi, or caricature
- High detail textures with material definition (metal vs fabric vs plastic)
- Volumetric studio lighting with clear shape definition
- Realistic material light interaction (specular highlights on glossy surfaces)

MUST AVOID:
- Any cropping or object touching frame edges
- Shadows of any kind
- Toy/miniature/plastic model appearance
- Cartoon/anime/illustration style
- Paper/origami/cardboard look
- Low poly/voxel/blocky style
- Text, watermarks, or complex backgrounds

Style reference: High-end VFX asset turntable, automotive studio photography, museum artifact archival image."""

        return prompt
    
    def generate(self, prompt: str) -> Image.Image:
        """Generate image using DALL-E with production-level prompt engineering."""
        import requests
        
        # Build the full engineered prompt
        full_prompt = self._build_prompt(prompt)
        
        response = self.client.images.generate(
            model="dall-e-3",
            prompt=full_prompt,
            size="1024x1024",
            quality="hd",
            n=1,
        )
        
        image_url = response.data[0].url
        image_response = requests.get(image_url)
        return Image.open(BytesIO(image_response.content)).convert("RGB")


def get_image_generator(provider: str = "nano_banana") -> ImageGenerator:
    """
    Factory function to get the appropriate image generator.
    
    Args:
        provider: "nano_banana" or "gpt"
        
    Returns:
        ImageGenerator instance
    """
    providers = {
        "nano_banana": NanoBananaGenerator,
        "gpt": GPTImageGenerator,
    }
    
    if provider not in providers:
        raise ValueError(f"Unknown provider: {provider}. Choose from: {list(providers.keys())}")
    
    return providers[provider]()

