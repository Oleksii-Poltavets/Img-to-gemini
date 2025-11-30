import os
import io
import base64
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
import google.generativeai as genai
from PIL import Image

# Load environment variables
load_dotenv()

class GeminiImageProcessor:
    """Handle image processing with Gemini API"""
    
    def __init__(self):
        """Initialize Gemini API with API key"""
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables")
        
        genai.configure(api_key=api_key)
        # Try using the best available image model
        # Prefer models with better image generation capabilities
        self.generation_model = genai.GenerativeModel('gemini-3-pro-image-preview')  # Better quality
        # Model for analysis
        self.analysis_model = genai.GenerativeModel('gemini-2.5-flash')
    
    def process_image(self, image_path: str, prompt: str) -> dict:
        """
        Generate a modified version of the image based on prompt
        Uses analysis + generation to recreate the image with modifications
        
        Args:
            image_path: Path to the input image
            prompt: Text prompt describing desired changes
            
        Returns:
            Dictionary with generated image data and path
        """
        try:
            # Step 1: Analyze the original image in EXTREME detail
            reference_image = Image.open(image_path)
            
            print("Analyzing original image in detail...")
            analysis_response = self.analysis_model.generate_content([
                """Analyze this image with EXTREME precision and detail. Describe EVERYTHING you see:

1. SUBJECTS: Every person/object - exact positions, poses, angles, facial expressions, eye direction, hand positions
2. PHYSICAL DETAILS: Hair style/color/length, skin tone, age, body type, exact clothing (fabric, color, patterns, fit, wrinkles, accessories)
3. FACIAL FEATURES: Eyes (color, shape, gaze), eyebrows, nose, mouth (expression), facial hair, makeup, distinctive features
4. COMPOSITION: Exact framing, camera angle, perspective, rule of thirds, subject placement, cropping
5. LIGHTING: Direction, intensity, color temperature, shadows (hard/soft), highlights, ambient vs direct light
6. BACKGROUND: Every element, colors, textures, patterns, depth, focus level, spatial relationship to subject
7. COLORS: Exact color palette, saturation, brightness, color harmony, dominant/accent colors
8. STYLE: Photography style (portrait/candid/etc), artistic style, mood, era, professional/casual
9. TECHNICAL: Apparent aperture, depth of field, sharpness, grain/noise, resolution quality
10. SMALL DETAILS: Reflections, text, logos, imperfections, environmental details

Be obsessively detailed. Imagine you're describing it to recreate it exactly.""",
                reference_image
            ])
            image_description = analysis_response.text
            print(f"Analysis complete: {len(image_description)} characters")
            
            # Step 2: Create output directory
            output_dir = Path("output/images")
            output_dir.mkdir(parents=True, exist_ok=True)
            
            # Step 3: Generate new image with modifications using advanced prompting
            print(f"Generating modified image with your changes: {prompt}")
            
            # Use a highly structured prompt for better fidelity
            generation_prompt = f"""Generate a photorealistic image that EXACTLY matches this detailed description, with ONLY the specified modifications applied.

ORIGINAL IMAGE DESCRIPTION (preserve ALL these details):
{image_description}

MODIFICATION TO APPLY (change ONLY this aspect, keep everything else identical):
{prompt}

CRITICAL INSTRUCTIONS:
- Maintain EXACT same composition, framing, and camera angle
- Keep ALL subjects in identical poses, positions, and expressions
- Preserve ALL clothing, accessories, and physical details exactly
- Maintain the same lighting direction, intensity, and quality
- Keep the same photographic style and quality
- Apply ONLY the requested modification: "{prompt}"
- Everything not mentioned in the modification should remain precisely as described above
- Aim for photorealism and accuracy to the original description
- Maintain all small details, textures, and nuances"""

            # Include the reference image to help preserve details
            try:
                result = self.generation_model.generate_content([
                    generation_prompt,
                    "Reference image (match everything except the modification):",
                    reference_image
                ])
            except Exception as e:
                # Fallback to text-only if reference image isn't supported
                print(f"  Note: Using text-only generation (reference image not supported)")
                result = self.generation_model.generate_content(generation_prompt)
            
            # Step 4: Save the generated image
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = output_dir / f"modified_{timestamp}.png"
            analysis_path = output_dir / f"analysis_{timestamp}.txt"
            
            # Save analysis for reference
            with open(analysis_path, 'w', encoding='utf-8') as f:
                f.write(f"Original Image: {image_path}\n")
                f.write(f"Modification Request: {prompt}\n")
                f.write(f"\n{'='*60}\n\n")
                f.write(f"IMAGE ANALYSIS:\n{image_description}\n")
                f.write(f"\n{'='*60}\n\n")
                f.write(f"GENERATION PROMPT:\n{generation_prompt}")
            
            # Extract and save the generated image
            image_saved = False
            if hasattr(result, 'parts') and len(result.parts) > 0:
                for part in result.parts:
                    if hasattr(part, 'inline_data') and part.inline_data:
                        image_data = part.inline_data.data
                        with open(output_path, 'wb') as f:
                            f.write(image_data)
                        
                        generated_image = Image.open(io.BytesIO(image_data))
                        print(f"✓ Modified image saved to: {output_path}")
                        image_saved = True
                        
                        return {
                            'output_path': str(output_path),
                            'image': generated_image,
                            'prompt': prompt,
                            'description': image_description,
                            'analysis_path': str(analysis_path)
                        }
            
            if not image_saved:
                # If no image in response, save the text response for debugging
                error_msg = f"No image generated. Response: {result.text if hasattr(result, 'text') else str(result)}"
                with open(output_dir / f"error_{timestamp}.txt", 'w') as f:
                    f.write(error_msg)
                raise Exception(error_msg)
            
        except Exception as e:
            raise Exception(f"Error generating modified image: {str(e)}")
    
    def analyze_image(self, image_path: str, prompt: str) -> str:
        """
        Analyze an image with Gemini API (text response only)
        
        Args:
            image_path: Path to the input image
            prompt: Text prompt for analysis
            
        Returns:
            Response text from Gemini
        """
        try:
            # Open and prepare the image
            image = Image.open(image_path)
            
            # Create the prompt for Gemini
            full_prompt = f"{prompt}\n\nPlease analyze and describe this image based on the request."
            
            # Generate content with image
            response = self.analysis_model.generate_content([full_prompt, image])
            
            return response.text
            
        except Exception as e:
            raise Exception(f"Error analyzing image with Gemini: {str(e)}")
    
    def generate_image_with_prompt(self, prompt: str) -> dict:
        """
        Generate a brand new image from text prompt only (no reference image)
        
        Args:
            prompt: Text prompt for image generation
            
        Returns:
            Dictionary with generated image data
        """
        try:
            output_dir = Path("output/images")
            output_dir.mkdir(parents=True, exist_ok=True)
            
            print(f"Generating image from prompt: {prompt}")
            
            result = self.generation_model.generate_content(prompt)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = output_dir / f"generated_{timestamp}.png"
            
            # Extract image from response
            if hasattr(result, 'parts') and len(result.parts) > 0:
                for part in result.parts:
                    if hasattr(part, 'inline_data'):
                        image_data = part.inline_data.data
                        with open(output_path, 'wb') as f:
                            f.write(image_data)
                        
                        generated_image = Image.open(io.BytesIO(image_data))
                        print(f"Generated image saved to: {output_path}")
                        
                        return {
                            'output_path': str(output_path),
                            'image': generated_image,
                            'prompt': prompt
                        }
            
            raise Exception("No image was generated in the response")
            
        except Exception as e:
            raise Exception(f"Error generating image: {str(e)}")


if __name__ == "__main__":
    # Example usage
    processor = GeminiImageProcessor()
    
    # Test with an image
    image_path = "test_image.jpg"  # Replace with your image path
    prompt = "Describe this image in detail"
    
    try:
        result = processor.process_image(image_path, prompt)
        print("Gemini Response:")
        print(result)
    except Exception as e:
        print(f"Error: {e}")
