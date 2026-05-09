from PIL import Image, ImageChops
import os

def crop_image():
    img_path = "company_logo.jpg"
    if not os.path.exists(img_path):
        print("Logo not found")
        return

    try:
        img = Image.open(img_path).convert("RGB")
        bg_color = img.getpixel((0, 0))
        print(f"Background color: {bg_color}")
        
        bg = Image.new(img.mode, img.size, bg_color)
        diff = ImageChops.difference(img, bg)
        # diff = ImageOps.invert(diff) # difference is black where same.
        # We look for non-black pixels in difference.
        
        bbox = diff.getbbox()
        
        if bbox:
            print(f"Cropping to {bbox}")
            cropped = img.crop(bbox)
            cropped.save("company_logo_temp.jpg")
            os.replace("company_logo_temp.jpg", "company_logo.jpg")
            print("Cropped successfully")
        else:
            print("No border detected")

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    crop_image()
