from PIL import Image

# Convert PNG to ICO
png_path = r"C:\Users\kriss\OneDrive\Pictures\Buisiness logo 2.png"
ico_path = r"C:\Users\kriss\stockscanner2.0\app\icon.ico"

img = Image.open(png_path)
img.save(ico_path, format='ICO', sizes=[(256, 256)])
print(f"Icon created: {ico_path}")
