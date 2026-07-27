from django.conf import settings
from PIL import Image
from io import BytesIO
from django.core.files.uploadedfile import InMemoryUploadedFile
import sys

def resize_image(image_file):
    """
    Resize an uploaded image to the dimensions specified in settings.
    
    Args:
        image_file: The uploaded image file object
        
    Returns:
        InMemoryUploadedFile: The resized image file
    """
    # Get the configuration from settings
    max_width = getattr(settings, 'SEED_IMAGE_MAX_WIDTH', 1200)
    max_height = getattr(settings, 'SEED_IMAGE_MAX_HEIGHT', 1200)
    quality = getattr(settings, 'SEED_IMAGE_QUALITY', 85)
    
    # Open the uploaded image
    img = Image.open(image_file)
    
    # Get the original format
    img_format = img.format
    
    # Convert to RGB if image is in RGBA mode (e.g., PNG with transparency)
    if img.mode == 'RGBA':
        img = img.convert('RGB')
    
    # Get the original dimensions
    width, height = img.size
    
    # Only resize if the image is larger than the specified dimensions
    if width > max_width or height > max_height:
        # Calculate the new dimensions while maintaining aspect ratio
        if width > height:
            new_width = max_width
            new_height = int(height * (max_width / width))
        else:
            new_height = max_height
            new_width = int(width * (max_height / height))
        
        # Resize the image
        img = img.resize((new_width, new_height), Image.LANCZOS)
    
    # Save the image to a BytesIO object
    output = BytesIO()
    
    # Determine the format to save as
    save_format = img_format if img_format in ['JPEG', 'PNG'] else 'JPEG'
    
    # Save with appropriate quality for JPEGs
    if save_format == 'JPEG':
        img.save(output, format=save_format, quality=quality, optimize=True)
    else:
        img.save(output, format=save_format, optimize=True)
    
    output.seek(0)
    
    # Create a new InMemoryUploadedFile from the resized image
    return InMemoryUploadedFile(
        output,
        'ImageField',
        f"{image_file.name.split('.')[0]}.{'jpg' if save_format == 'JPEG' else 'png'.lower()}",
        f"image/{'jpeg' if save_format == 'JPEG' else 'png'}",
        sys.getsizeof(output),
        None
    )
