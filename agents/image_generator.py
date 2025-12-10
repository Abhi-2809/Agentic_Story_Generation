"""
Image Generator Agent for LLMStoryTeller.
Generates images for story sections and cover using Google Gemini.
"""

import os
import logging
from typing import Dict, Any, Optional
from dotenv import load_dotenv
from google import genai
from google.genai import types
from PIL import Image
import io
import base64
from pathlib import Path
import time
from utils.prompts import get_cover_prompt, get_chapter_prompt

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ImageGeneratorAgent:
    """
    Agent responsible for generating images for story sections and covers.
    Uses Google Gemini API for image generation.
    """
    
    def __init__(self, model_name: str = "gemini-2.5-flash-image"):
        """
        Initialize the image generator agent.
        
        Args:
            model_name: Google Gemini model to use for image generation
        """
        load_dotenv(override=True)
        api_key = os.getenv('GOOGLE_API_KEY')
        
        if not api_key:
            raise ValueError("No GOOGLE_API_KEY found. Please set GOOGLE_API_KEY in your .env file.")
        
        os.environ['GOOGLE_API_KEY'] = api_key
        
        self.client = genai.Client(api_key=api_key)
        self.model_name = model_name
        
        # Create images directory
        self.images_dir = Path("generated_images")
        self.images_dir.mkdir(exist_ok=True)
        
        # Current story folder (will be set when generating a story)
        self.current_story_folder = None
        
        logger.info(f"ImageGeneratorAgent initialized with model: {model_name}")
        logger.info(f"Images will be saved to: {self.images_dir.absolute()}")
    
    def create_story_folder(self, story_title: str) -> Path:
        """
        Create a folder for the current story's images.
        
        Args:
            story_title: Title of the story
            
        Returns:
            Path to the story folder
        """
        # Create a safe folder name from the title
        safe_title = "".join(c for c in story_title if c.isalnum() or c in (' ', '-', '_')).strip()
        safe_title = safe_title.replace(' ', '_')[:50]  # Limit length
        
        # Add timestamp to make it unique
        timestamp = int(time.time())
        folder_name = f"{safe_title}_{timestamp}"
        
        story_folder = self.images_dir / folder_name
        story_folder.mkdir(exist_ok=True)
        
        self.current_story_folder = story_folder
        logger.info(f"Created story folder: {story_folder}")
        
        return story_folder
    
    def generate_cover_image(self, title: str, category: str, story_summary: str) -> Optional[Image.Image]:
        """
        Generate a cover image for the story.
        
        Args:
            title: Story title
            category: Story category (Adventure, Funny, Fantasy, Moral)
            story_summary: Brief summary of the story
            
        Returns:
            PIL Image object or None if generation fails
        """
        logger.info(f"Generating cover image for: {title}")
        
        # Create story folder if not already created
        if self.current_story_folder is None:
            self.create_story_folder(title)
        
        # Get prompt from prompts.py
        prompt = get_cover_prompt(title, category, story_summary)
        
        try:
            return self._generate_image(prompt, "cover")
        except Exception as e:
            logger.error(f"Failed to generate cover image: {str(e)}")
            return None
    
    def generate_chapter_image(
        self, 
        chapter_title: str, 
        chapter_content: str, 
        category: str,
        chapter_number: int,
        previous_content_summary: str = ""
    ) -> Optional[Image.Image]:
        """
        Generate an image for a specific chapter.
        
        Args:
            chapter_title: Title of the chapter
            chapter_content: Content of the chapter
            category: Story category (Adventure, Funny, Fantasy, Moral)
            chapter_number: Chapter number (1-4)
            previous_content_summary: Summary of previous chapters for visual consistency
            
        Returns:
            PIL Image object or None if generation fails
        """
        logger.info(f"Generating image for Chapter {chapter_number}: {chapter_title}")
        
        # Get prompt from prompts.py
        prompt = get_chapter_prompt(
            chapter_title, 
            chapter_content, 
            category, 
            chapter_number,
            previous_content_summary
        )
        
        try:
            return self._generate_image(prompt, f"chapter_{chapter_number}")
        except Exception as e:
            logger.error(f"Failed to generate Chapter {chapter_number} image: {str(e)}")
            return None
    
    def _generate_image(self, prompt: str, image_type: str) -> Optional[Image.Image]:
        """
        Internal method to generate image from prompt.
        
        Args:
            prompt: Image generation prompt
            image_type: Type of image (cover, chapter_1, etc.)
            
        Returns:
            PIL Image object or None if generation fails
        """
        try:
            logger.info(f"Calling Google Gemini API for {image_type}...")
            
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=[prompt],
            )
            
            # Process response - handle new API structure
            # The response might be directly iterable or have a .candidates attribute
            parts = None
            if hasattr(response, 'candidates') and response.candidates:
                # New API structure: response.candidates[0].content.parts
                if response.candidates[0].content and hasattr(response.candidates[0].content, 'parts'):
                    parts = response.candidates[0].content.parts
            elif hasattr(response, 'parts'):
                # Old API structure: response.parts
                parts = response.parts
            else:
                # Try direct iteration
                parts = response if hasattr(response, '__iter__') else None
            
            if not parts:
                logger.warning(f"No parts found in response for {image_type}")
                return None
            
            # Process parts
            for part in parts:
                # Check for inline_data (image data)
                if hasattr(part, 'inline_data') and part.inline_data is not None:
                    logger.info(f"✅ Successfully generated {image_type} image")
                    
                    # Get the raw image data from inline_data
                    image_data = part.inline_data.data
                    mime_type = part.inline_data.mime_type
                    
                    logger.info(f"📷 Image MIME type: {mime_type}")
                    
                    # Convert bytes to PIL Image
                    image_bytes = io.BytesIO(image_data)
                    image = Image.open(image_bytes)
                    
                    logger.info(f"📐 Image mode: {image.mode}, Size: {image.size}")
                    
                    # Convert to RGB if necessary (some images might be RGBA or other formats)
                    if image.mode == 'RGBA':
                        # Create a white background
                        background = Image.new('RGB', image.size, (255, 255, 255))
                        background.paste(image, mask=image.split()[3])  # Use alpha channel as mask
                        image = background
                        logger.info(f"✅ Converted RGBA to RGB")
                    elif image.mode != 'RGB':
                        image = image.convert('RGB')
                        logger.info(f"✅ Converted {image.mode} to RGB")
                    
                    # Save the image to disk
                    if self.current_story_folder:
                        image_path = self.current_story_folder / f"{image_type}.png"
                        image.save(image_path, format='PNG')
                        logger.info(f"💾 Saved image to: {image_path}")
                    
                    return image
                    
                # Check for text response (for debugging)
                elif hasattr(part, 'text') and part.text is not None:
                    logger.info(f"Text response: {part.text}")
            
            logger.warning(f"No image data found in response for {image_type}")
            return None
            
        except Exception as e:
            logger.error(f"Error generating {image_type} image: {str(e)}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
            return None
    
    def image_to_base64(self, image: Image.Image) -> str:
        """
        Convert PIL Image to base64 string for display in Streamlit.
        
        Args:
            image: PIL Image object
            
        Returns:
            Base64 encoded string
        """
        buffered = io.BytesIO()
        image.save(buffered, format="PNG")
        img_str = base64.b64encode(buffered.getvalue()).decode()
        return img_str


# Factory function
def create_image_generator(model_name: str = "gemini-2.5-flash-image") -> ImageGeneratorAgent:
    """
    Factory function to create an ImageGeneratorAgent.
    
    Args:
        model_name: Google Gemini model name to use
        
    Returns:
        Configured ImageGeneratorAgent instance
    """
    return ImageGeneratorAgent(model_name=model_name)

