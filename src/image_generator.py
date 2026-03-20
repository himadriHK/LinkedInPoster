"""Generate images for LinkedIn posts using OpenAI or fetch from news articles"""
import requests
import logging
import os
from typing import Optional, Tuple
from datetime import datetime
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO
import hashlib

logger = logging.getLogger(__name__)


class ImageGenerator:
    """Generate or fetch images for LinkedIn posts"""
    
    def __init__(self, output_dir: str = 'generated_images'):
        """
        Initialize the image generator
        
        Args:
            output_dir: Directory to save generated images
        """
        self.output_dir = output_dir
        self.width = 1200
        self.height = 630
        
        # Create output directory if it doesn't exist
        Path(self.output_dir).mkdir(parents=True, exist_ok=True)
    
    def generate_image_with_text(
        self,
        title: str,
        subtitle: str = "AI & Technology Updates",
        background_color: Tuple[int, int, int] = (20, 40, 80),
        text_color: Tuple[int, int, int] = (255, 255, 255)
    ) -> str:
        """
        Generate a simple image with text overlay
        
        Args:
            title: Main title text
            subtitle: Subtitle text
            background_color: RGB color tuple for background
            text_color: RGB color tuple for text
            
        Returns:
            Path to generated image
        """
        try:
            # Create a new image with gradient background
            img = Image.new('RGB', (self.width, self.height), background_color)
            draw = ImageDraw.Draw(img)
            
            # Try to use a nice font, fall back to default if not available
            try:
                title_font = ImageFont.truetype("arial.ttf", 60)
                subtitle_font = ImageFont.truetype("arial.ttf", 40)
            except:
                title_font = ImageFont.load_default()
                subtitle_font = ImageFont.load_default()
            
            # Add gradient effect (simplified)
            self._add_gradient_overlay(img, background_color)
            
            # Calculate text position (center)
            title_bbox = draw.textbbox((0, 0), title, font=title_font)
            title_width = title_bbox[2] - title_bbox[0]
            title_x = (self.width - title_width) // 2
            title_y = self.height // 3
            
            # Draw text with shadow effect
            shadow_offset = 3
            draw.text(
                (title_x + shadow_offset, title_y + shadow_offset),
                title,
                font=title_font,
                fill=(0, 0, 0, 128)
            )
            draw.text(
                (title_x, title_y),
                title,
                font=title_font,
                fill=text_color
            )
            
            # Draw subtitle
            subtitle_bbox = draw.textbbox((0, 0), subtitle, font=subtitle_font)
            subtitle_width = subtitle_bbox[2] - subtitle_bbox[0]
            subtitle_x = (self.width - subtitle_width) // 2
            subtitle_y = title_y + 120
            
            draw.text(
                (subtitle_x, subtitle_y),
                subtitle,
                font=subtitle_font,
                fill=text_color
            )
            
            # Save image
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"ai_post_{timestamp}.png"
            filepath = os.path.join(self.output_dir, filename)
            
            img.save(filepath, 'PNG')
            logger.info(f"Generated image: {filepath}")
            return filepath
        
        except Exception as e:
            logger.error(f"Error generating image: {str(e)}")
            raise
    
    def fetch_and_save_image(
        self,
        image_url: str,
        filename: Optional[str] = None
    ) -> Optional[str]:
        """
        Fetch an image from URL and save locally
        
        Args:
            image_url: URL of the image
            filename: Optional custom filename
            
        Returns:
            Path to saved image or None if failed
        """
        try:
            response = requests.get(image_url, timeout=10,verify=False)
            response.raise_for_status()
            
            # Open image and resize if necessary
            img = Image.open(BytesIO(response.content))
            
            # Resize to LinkedIn dimensions
            img = img.resize((self.width, self.height), Image.Resampling.LANCZOS)
            
            # Generate filename if not provided
            if not filename:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"ai_post_{timestamp}.png"
            
            filepath = os.path.join(self.output_dir, filename)
            img.save(filepath, 'PNG')
            
            logger.info(f"Saved image from {image_url} to {filepath}")
            return filepath
        
        except Exception as e:
            logger.error(f"Error fetching image from {image_url}: {str(e)}")
            return None
    
    def add_watermark(
        self,
        image_path: str,
        watermark_text: str = "AI Today"
    ) -> str:
        """
        Add a watermark to an image
        
        Args:
            image_path: Path to the image
            watermark_text: Watermark text
            
        Returns:
            Path to watermarked image
        """
        try:
            img = Image.open(image_path)
            draw = ImageDraw.Draw(img, 'RGBA')
            
            try:
                font = ImageFont.truetype("arial.ttf", 40)
            except:
                font = ImageFont.load_default()
            
            # Position watermark at bottom right
            text_bbox = draw.textbbox((0, 0), watermark_text, font=font)
            text_width = text_bbox[2] - text_bbox[0]
            text_height = text_bbox[3] - text_bbox[1]
            
            x = self.width - text_width - 20
            y = self.height - text_height - 20
            
            # Draw semi-transparent watermark
            draw.text(
                (x, y),
                watermark_text,
                font=font,
                fill=(255, 255, 255, 100)
            )
            
            img.save(image_path)
            logger.info(f"Added watermark to {image_path}")
            return image_path
        
        except Exception as e:
            logger.error(f"Error adding watermark: {str(e)}")
            return image_path
    
    def _add_gradient_overlay(self, img: Image.Image, base_color: Tuple[int, int, int]):
        """Add a subtle gradient overlay to an image"""
        try:
            gradient = Image.new('RGB', (self.width, self.height))
            draw = ImageDraw.Draw(gradient)
            
            # Create a simple gradient
            for y in range(self.height):
                ratio = y / self.height
                r = int(base_color[0] * (1 - ratio * 0.3))
                g = int(base_color[1] * (1 - ratio * 0.3))
                b = int(base_color[2] * (1 - ratio * 0.3))
                draw.line([(0, y), (self.width, y)], fill=(r, g, b))
            
            # This is just for future reference; actual compositing would go here
        except Exception as e:
            logger.debug(f"Gradient overlay skipped: {str(e)}")
