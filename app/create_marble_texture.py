"""
Generate a dark marble texture with gold veins for Greek aesthetic
"""
from PIL import Image, ImageDraw
import random
import math

def create_marble_texture(width=1920, height=1080, filename='marble_bg.png'):
    """Create a dark marble texture with gold veins"""
    
    # Create base dark marble image
    img = Image.new('RGB', (width, height), (20, 20, 20))
    draw = ImageDraw.Draw(img, 'RGBA')
    
    # Add subtle noise/variation to base
    pixels = img.load()
    for y in range(height):
        for x in range(width):
            noise = random.randint(-10, 10)
            base = 20 + noise
            pixels[x, y] = (base, base, base)
    
    # Draw marble veins (gold and subtle white)
    num_veins = 15
    
    for _ in range(num_veins):
        # Random starting point
        start_x = random.randint(-width//2, width)
        start_y = random.randint(-height//2, height)
        
        # Create a wavy vein path
        points = []
        x, y = start_x, start_y
        angle = random.uniform(0, 2 * math.pi)
        
        for step in range(random.randint(80, 150)):
            x += math.cos(angle) * random.randint(8, 15)
            y += math.sin(angle) * random.randint(8, 15)
            
            # Random waviness
            angle += random.uniform(-0.3, 0.3)
            
            points.append((int(x), int(y)))
        
        # Draw vein with varying opacity
        if random.random() > 0.3:
            # Gold veins (most common)
            vein_color = (212, 175, 55, random.randint(20, 60))
        else:
            # Subtle white/gray veins
            vein_color = (100, 100, 100, random.randint(15, 40))
        
        # Draw thick vein
        if len(points) > 1:
            draw.line(points, fill=vein_color, width=random.randint(1, 3))
            
            # Add glow effect
            glow_color = (vein_color[0], vein_color[1], vein_color[2], vein_color[3] // 3)
            draw.line(points, fill=glow_color, width=random.randint(3, 6))
    
    # Add subtle lighter areas (marble variations)
    for _ in range(8):
        center_x = random.randint(0, width)
        center_y = random.randint(0, height)
        radius = random.randint(150, 300)
        
        for r in range(radius, 0, -10):
            alpha = int(15 * (1 - r/radius))
            color = (40, 40, 40, alpha)
            draw.ellipse(
                [center_x - r, center_y - r, center_x + r, center_y + r],
                fill=color
            )
    
    img.save(filename)
    print(f"Marble texture saved as {filename}")
    return img

if __name__ == "__main__":
    create_marble_texture(1920, 1080, 'c:/Users/kriss/stockscanner2.0/app/marble_bg.png')
