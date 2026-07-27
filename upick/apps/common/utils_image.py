from PIL import Image
from django.core.files.uploadedfile import InMemoryUploadedFile
import io

def resize_image(image, max_width=1200, max_height=1200, quality=85):
    img = Image.open(image)

    # Convert mode if necessary
    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")

    # Resize while maintaining aspect ratio
    img.thumbnail((max_width, max_height))

    # Save the image to memory
    img_io = io.BytesIO()
    img.save(img_io, format="JPEG", quality=quality, optimize=True)
    img_io.seek(0)

    return InMemoryUploadedFile(img_io, 'ImageField', image.name, 'image/jpeg', img_io.tell(), None)

# example code useage
    # def save(self, *args, **kwargs):
    #     if self.image:
    #         self.image = resize_image(self.image)
    #     super().save(*args, **kwargs)

def generate_thumbnail(image, size=300, quality=85):
    img = __crop_to_square(image)
    img = img.resize((size, size))

    img_io = io.BytesIO()
    img.save(img_io, format="JPEG", quality=quality, optimize=True)
    img_io.seek(0)

    return InMemoryUploadedFile(img_io, 'ImageField', image.name, 'image/jpeg', img_io.tell(), None)

def __crop_to_square(image):
    img = Image.open(image)

    # Convert mode if necessary
    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")

    width, height = img.size
    min_size = min(width, height)

    # Calculate cropping box (center crop)
    left = (width - min_size) / 2
    top = (height - min_size) / 2
    right = (width + min_size) / 2
    bottom = (height + min_size) / 2

    img = img.crop((left, top, right, bottom))
    return img
