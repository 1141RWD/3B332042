import os
from PIL import Image

# Configuration
IMAGE_EXTENSIONS = ('.png', '.jpg', '.jpeg')
TARGET_EXTENSION = '.webp'
SEARCH_DIRS = ['./image']  # Roots to search for images
CODE_EXTENSIONS = ('.html', '.css', '.js', '.json')
CODE_SEARCH_ROOT = '.' # Root to search for code files
QUALITY = 80
DRY_RUN = False  # Set to False to actually execute changes

def get_all_files(root_dir, extensions):
    matches = []
    for root, dirs, files in os.walk(root_dir):
        for file in files:
            if file.lower().endswith(extensions):
                matches.append(os.path.join(root, file))
    return matches

def compress_image(file_path):
    try:
        if DRY_RUN:
            print(f"[DRY RUN] Would compress: {file_path} -> {TARGET_EXTENSION}")
            return None, None
        
        # Open and convert
        img = Image.open(file_path)
        # Handle transparency for JPG/JPEG if necessary, though mostly we are converting TO webp which supports it.
        # But if source is PNG with RGBA, WebP handles it.
        
        file_root, _ = os.path.splitext(file_path)
        new_file_path = file_root + TARGET_EXTENSION
        
        img.save(new_file_path, 'WEBP', quality=QUALITY)
        print(f"[OK] Compressed: {file_path}")
        
        # Return old name and new name (filenames only) for code replacement
        return os.path.basename(file_path), os.path.basename(new_file_path)
    
    except Exception as e:
        print(f"[ERROR] Failed to compress {file_path}: {e}")
        return None, None

def update_code_references(replacements):
    if not replacements:
        return

    code_files = get_all_files(CODE_SEARCH_ROOT, CODE_EXTENSIONS)
    
    for file_path in code_files:
        if "node_modules" in file_path or ".git" in file_path or "compress_images.py" in file_path:
            continue
            
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            new_content = content
            modified = False
            
            for old_name, new_name in replacements.items():
                if old_name in new_content:
                    # Basic string replacement - assumes filenames are unique enough
                    # To be safer, we mostly rely on the fact these are specific asset names
                    if DRY_RUN:
                         print(f"[DRY RUN] Would replace '{old_name}' with '{new_name}' in {file_path}")
                    else:
                        new_content = new_content.replace(old_name, new_name)
                        modified = True
            
            if modified and not DRY_RUN:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(new_content)
                print(f"[UPDATE] Modified references in: {file_path}")
                
        except Exception as e:
            print(f"[ERROR] processing code file {file_path}: {e}")

def main():
    print(f"Starting Image Compression Script (Dry Run: {DRY_RUN})")
    print("-" * 50)
    
    # 1. Find all images
    all_images = []
    for d in SEARCH_DIRS:
        if os.path.exists(d):
            all_images.extend(get_all_files(d, IMAGE_EXTENSIONS))
    
    print(f"Found {len(all_images)} images to process.")
    
    replacements = {}
    
    # 2. Compress Images
    for img_path in all_images:
        old_name, new_name = compress_image(img_path)
        if old_name and new_name:
            replacements[old_name] = new_name
            # If not dry run, delete old file
            if not DRY_RUN:
                try:
                    os.remove(img_path)
                    print(f"[DELETE] Removed original: {img_path}")
                except Exception as e:
                    print(f"[WARN] Could not delete {img_path}: {e}")

    # 3. Update Code
    # In Dry Run, we traverse code to print what WOULD match
    # Since compress_image returns None in Dry Run, we need to fake the replacements map for Dry Run testing
    if DRY_RUN:
         for img_path in all_images:
            old_base = os.path.basename(img_path)
            new_base = os.path.splitext(old_base)[0] + TARGET_EXTENSION
            replacements[old_base] = new_base

    print("-" * 50)
    print("Updating code references...")
    update_code_references(replacements)
    
    print("-" * 50)
    print("Done.")

if __name__ == "__main__":
    main()
