from PIL import Image, ImageFilter, ImageOps
import numpy as np
import matplotlib.pyplot as plt

# --- parameters ---
file = "handball-2.jpeg"
projection_diameter = 1.0   # [m]
projector_diameter = 0.085  # [m]
center = [0.56, 0.50]       # [m]
h_min = 0.030               # [m]
h_max = 0.080               # [m]
h_light = 0.055             # [m]

# --- open the image and apply filters ---
img = Image.open(file)
print(img.format, img.size, img.mode)
img_grey = ImageOps.grayscale(img)  # grayscale
threshold = 200                     # binarization
img_bin = img_grey.point(lambda p: p > threshold and 255)
contour = img_bin.filter(ImageFilter.CONTOUR)

# --- show the image in matplotlib ---
ax = plt.figure().add_subplot(projection='3d')
# ax.set_aspect('equal')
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

ax.scatter(x, y, zs=0., marker='.', color = 'k', label='input')

# projection cylinder
theta = np.linspace(start=0., stop=2*np.pi, num=50, endpoint=True)
h = np.linspace(start=h_min, stop=h_max, num=50, endpoint=True)
Theta, H = np.meshgrid(theta, h)

X = np.cos(Theta)*projector_diameter/2
Y = np.sin(Theta)*projector_diameter/2
ax.plot_surface(X, Y, H, alpha=0.5, linewidth=0, facecolor='w')
ax.plot(np.cos(theta)*projector_diameter/2, np.sin(theta)*projector_diameter/2, zs=h_min, color = 'b')
ax.plot(np.cos(theta)*projector_diameter/2, np.sin(theta)*projector_diameter/2, zs=h_max, color = 'r')

# light source
ax.scatter(xs=0., ys=0., zs=h_light, color = 'y')

# projected limits
Dp = (projector_diameter * h_light) / (h_light - h_min)
ax.plot(np.cos(theta)*projection_diameter/2, np.sin(theta)*projection_diameter/2, zs=0., color = 'r')
ax.plot(np.cos(theta)*Dp/2, np.sin(theta)*Dp/2, zs=0., color = 'b')

# project contour on cylinder, we consider that the source light is located at h_light
# save them
projected_coords = []

for coord in zip(x, y):
    # 1. transform contour point (cartesian --> polar)
    r = np.sqrt(np.pow(coord[0],2) + np.pow(coord[1], 2))
    theta = np.atan2(coord[1], coord[0])

    # 2. compute projected h on cylinder
    h = h_light * (r-projector_diameter/2) / r

    # 3. plot projected point on cylinder (polar --> cartesian)
    projected_coord = [theta, h]
    projected_coords.append(projected_coord)
    # ax.scatter(xs=(projector_diameter/2)*np.cos(theta), ys=(projector_diameter/2)*np.sin(theta), zs=h, color = 'k')

# re-project on the wall to check the result
resulting_wall_projection_x = []
resulting_wall_projection_y = []
for theta, h in projected_coords:
    rho = (h*h_light) / (h_light-h)
    resulting_wall_projection_x.append(rho*np.cos(theta))
    resulting_wall_projection_y.append(rho*np.sin(theta))
ax.scatter(xs=resulting_wall_projection_x, ys=resulting_wall_projection_y, zs=0., marker='.', color='g', label='output')
ax.legend()


# --- generate the mask to be printed (exported as a pdf file) ---

# dimensions of the figure [inches]
width_inches = (np.pi * projector_diameter) / 0.0254
height_inches = (h_max - h_min) / 0.0254

# create figure at exact physical dimensions
fig = plt.figure(figsize=(width_inches, height_inches))
ax_cyl = fig.add_axes([0, 0, 1, 1])
ax_cyl.set_aspect("equal", adjustable="box")
ax_cyl.set_xlim([-np.pi*(projector_diameter/2), np.pi*(projector_diameter/2)])
ax_cyl.set_ylim([h_min, h_max])

# and plot the projected points
for theta, h in projected_coords:
    ax_cyl.plot(theta*(projector_diameter/2), h, '.k')

fig.savefig(
    f'{file}.pdf',
    format="pdf"
)


plt.show()

