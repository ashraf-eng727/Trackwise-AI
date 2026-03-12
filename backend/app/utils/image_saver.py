import base64
import os

IMG_FOLDER = "product_images"

def save_base64_image(base64_str: str, filename: str) -> str:
    """Saves a base64 string as an image file and returns the path"""
    if not os.path.exists(IMG_FOLDER):
        os.makedirs(IMG_FOLDER)
        
    # Remove data:image/jpeg;base64, prefix if present
    if "," in base64_str:
        base64_str = base64_str.split(",")[1]
        
    img_data = base64.b64decode(base64_str)
    
    # We enforce .jpg for simplicity or we can guess from header. 
    # Let's just use the provided filename which should include the extension.
    filepath = os.path.join(IMG_FOLDER, filename)
    
    with open(filepath, "wb") as f:
        f.write(img_data)
        
    return filepath.replace("\\", "/")
