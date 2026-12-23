from PIL import Image, ImageFilter, ImageOps
import numpy as np
import matplotlib.pyplot as plt

# --- parameters ---
file = "handball.jpeg"
projection_diameter = 1     # [m]
projector_diameter = 0.075  # [m]
center = [0.55, 0.6]         # [m]

# --- open the image and apply filters ---
img = Image.open(file)
print(img.format, img.size, img.mode)
img_grey = ImageOps.grayscale(img)  # grayscale
threshold = 200                     # binarization
img_bin = img_grey.point(lambda p: p > threshold and 255)
contour = img_bin.filter(ImageFilter.CONTOUR)

# --- show the image in matplotlib ---
fig, ax = plt.subplots()
ax.set_aspect('equal')
ax.set_title('projection')

# contour
x, y = [], []
width, height = contour.size
ratio =  projection_diameter / max(width, height)

for i in range(width):
    for j in range(height):
        if contour.getpixel([i,j]) != 255:
            x.append(i*ratio - center[0])
            y.append((height - j)*ratio - center[1])

ax.plot(x, y, 'k.')

# projection circles
theta = np.linspace(start=0., stop=2*np.pi, num=50, endpoint=True)
ax.plot(np.cos(theta)*projector_diameter/2, np.sin(theta)*projector_diameter/2, 'r')
ax.plot(np.cos(theta)*projection_diameter/2, np.sin(theta)*projection_diameter/2, 'r')


plt.show()

