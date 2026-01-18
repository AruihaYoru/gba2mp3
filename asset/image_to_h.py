import os
import sys
from tqdm import tqdm

def check_dependencies():
    try:
        from PIL import Image
        return Image
    except ImportError:
        print("Error: Required library 'Pillow' is not installed.")
        print("Please install it using: pip install Pillow")
        sys.exit(1)

Image = check_dependencies()

def rgb_to_gba_color(r, g, b):
    r_5bit = r >> 3
    g_5bit = g >> 3
    b_5bit = b >> 3
    return (b_5bit << 10) | (g_5bit << 5) | r_5bit

def image_to_gba_header(input_path, output_path, width, height):
    base_name = os.path.splitext(os.path.basename(output_path))[0]
    
    print("\nLoading image file...")
    img = Image.open(input_path)

    print(f"Resizing image to fit within {width}x{height} (maintaining aspect ratio)...")
    
    original_width, original_height = img.size
    original_aspect = original_width / original_height
    target_aspect = width / height
    
    if original_aspect > target_aspect:
        new_width = width
        new_height = round(new_width / original_aspect)
    else:
        new_height = height
        new_width = round(new_height * original_aspect)
        
    resized_img = img.resize((new_width, new_height), Image.LANCZOS)
    
    background = Image.new('RGB', (width, height), (0, 0, 0))
    
    paste_x = (width - new_width) // 2
    paste_y = (height - new_height) // 2
    background.paste(resized_img, (paste_x, paste_y))

    print("Converting image to 256-color palette mode...")
    img_p = background.convert("P", palette=Image.ADAPTIVE, colors=256)

    print("Converting palette to GBA format...")
    palette_raw = img_p.getpalette()
    palette_gba = []
    num_colors = (len(palette_raw) // 3) if palette_raw else 0
    for i in tqdm(range(num_colors), desc="Converting Palette"):
        r, g, b = palette_raw[i*3], palette_raw[i*3+1], palette_raw[i*3+2]
        palette_gba.append(str(rgb_to_gba_color(r, g, b)))
    
    while len(palette_gba) < 256:
        palette_gba.append("0")

    print("Extracting pixel data...")
    pixel_indices = [str(p) for p in tqdm(list(img_p.getdata()), desc="Extracting Pixels ")]

    print(f"\nWriting to header file: {output_path}...")
    try:
        with open(output_path, "w") as f:
            f.write(f"// GBA Image Data generated from {os.path.basename(input_path)}\n\n")
            header_guard = f"{base_name.upper()}_H"
            f.write(f"#ifndef {header_guard}\n#define {header_guard}\n\n")
            
            f.write(f"#define {base_name}Width {width}\n")
            f.write(f"#define {base_name}Height {height}\n\n")

            f.write(f"const unsigned short {base_name}Pal[256] = {{\n")
            f.write(", ".join(palette_gba))
            f.write("\n};\n\n")

            f.write(f"const unsigned char {base_name}Bitmap[{len(pixel_indices)}] = {{\n")
            f.write(", ".join(pixel_indices))
            f.write("\n};\n\n")

            f.write(f"#endif // {header_guard}\n")

        print(f"Successfully created header file: {output_path}")
        print(f"Image dimensions: {width}x{height}")
        print(f"Total pixels: {len(pixel_indices)}")
        print(f"File size: {os.path.getsize(output_path) / 1024:.2f} KB")

    except IOError as e:
        print(f"Error writing to output file {output_path}: {e}")
    except Exception as e:
        print(f"An unexpected error occurred during file writing: {e}")

if __name__ == "__main__":
    input_image_file = "input.png"
    output_header_file = "image_data.h"
    gba_width = 240
    gba_height = 160

    print("--- Image to GBA Header Converter ---")
    print(f"Input file:  {input_image_file} (fixed)")
    print(f"Output file: {output_header_file} (fixed)")
    print("-" * 40)

    if not os.path.exists(input_image_file):
        print(f"Error: Input file '{input_image_file}' not found!")
        print(f"Please place an image file named '{input_image_file}' in the same directory as this script.")
        sys.exit(1)
        
    try:
        image_to_gba_header(
            input_image_file, 
            output_header_file, 
            gba_width, 
            gba_height
        )
        print("\nConversion process finished successfully.")
    except Exception as e:
        print(f"\nAn unexpected error occurred during the main process: {e}")