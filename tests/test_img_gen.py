import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))
from image_generator import ImageGenerator

imgGen=ImageGenerator()
imgGen.generate_image_with_text("TEST")