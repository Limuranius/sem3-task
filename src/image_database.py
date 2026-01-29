import os
from PIL import Image
from pathlib import Path


class ImageDB:
    def __init__(self, folder_path: str = "/image_db"):
        """
        Initialize the image database.
        
        Args:
            folder_path: Path to the folder where images will be stored
        """
        self.folder_path = Path(folder_path)
        # Create the folder if it doesn't exist
        self.folder_path.mkdir(parents=True, exist_ok=True)
    
    def create(self, image_id: str, image: Image.Image):
        """
        Save an image with the given ID.
        
        Args:
            image_id: Unique identifier for the image
            image: PIL Image object to save
            
        Raises:
            ValueError: If image_id is empty or None
        """
        if not image_id or not image_id.strip():
            raise ValueError("image_id cannot be empty or None")
        
        # Save the image
        # First try to save as PNG, fall back to JPEG for RGB images
        if image.mode in ('RGBA', 'LA', 'P'):
            file_path = self.folder_path / f"{image_id}.png"
            image.save(file_path, 'PNG')
        else:
            file_path = self.folder_path / f"{image_id}.jpg"
            image.save(file_path, 'JPEG')
    
    def get(self, image_id: str) -> Image.Image:
        """
        Retrieve an image by its ID.
        
        Args:
            image_id: The ID of the image to retrieve
            
        Returns:
            PIL Image object
            
        Raises:
            FileNotFoundError: If no image with the given ID exists
        """
        if not image_id or not image_id.strip():
            raise ValueError("image_id cannot be empty or None")
        
        # Try common image formats
        for ext in ['.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tiff', '.webp']:
            file_path = self.folder_path / f"{image_id}{ext}"
            if file_path.exists():
                return Image.open(file_path)
        
        # If we get here, no file was found
        raise FileNotFoundError(f"No image found with ID: {image_id}")
    
    def exists(self, image_id: str) -> bool:
        """
        Check if an image with the given ID exists.
        
        Args:
            image_id: The ID to check
            
        Returns:
            True if image exists, False otherwise
        """
        for ext in ['.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tiff', '.webp']:
            if (self.folder_path / f"{image_id}{ext}").exists():
                return True
        return False
    
    def delete(self, image_id: str):
        """
        Delete an image by its ID.
        
        Args:
            image_id: The ID of the image to delete
            
        Raises:
            FileNotFoundError: If no image with the given ID exists
        """
        found = False
        for ext in ['.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tiff', '.webp']:
            file_path = self.folder_path / f"{image_id}{ext}"
            if file_path.exists():
                file_path.unlink()
                found = True
        
        if not found:
            raise FileNotFoundError(f"No image found with ID: {image_id}")
    
    def list_ids(self) -> list:
        """
        List all image IDs in the database.
        
        Returns:
            List of image IDs (without extensions)
        """
        ids = set()
        for file_path in self.folder_path.iterdir():
            if file_path.is_file():
                # Remove extension
                ids.add(file_path.stem)
        return sorted(list(ids))


# Example usage
if __name__ == "__main__":
    # Create database instance
    db = SimpleImageDB("my_image_database")
    
    # Example 1: Create and save an image
    from PIL import Image
    
    # Create a simple test image
    test_image = Image.new('RGB', (100, 100), color='red')
    
    # Save it with an ID
    db.create("my_first_image", test_image)
    print("Image saved!")
    
    # Example 2: Retrieve the image
    retrieved_image = db.get("my_first_image")
    print(f"Retrieved image size: {retrieved_image.size}")
    
    # Example 3: Check if image exists
    print(f"Exists? {db.exists('my_first_image')}")
    
    # Example 4: List all images
    print(f"All image IDs: {db.list_ids()}")
    
    # Example 5: Delete an image
    # db.delete("my_first_image")