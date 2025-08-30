import matplotlib.pyplot as plt

image_name = "wall"
png_format = ".png"
jpg_format = ".jpg"
image_name_png = image_name + png_format
image_name_jpeg = image_name + jpg_format
changed_image_name = f"{image_name_jpeg}"
image_path = f"assets/{image_name_png}"
changed_image_path = f"assets/{changed_image_name}"
image = plt.imread(image_path)
width = len(image[0])
height = len(image)
alpha = 0.6
action = ("затемнение", "осветление")[alpha > 1]

print(f"Название изображения: {image_path}\n")

for i in range(height):
    for j in range(width):
        for k in range(3):
            image[i, j, k] *= alpha

    percentage = (i + 1) * 100 / height
    print(f"{percentage:.2f}%")

plt.imsave(f"{changed_image_path}", image)
print(f"\nИзображение '{image_name_png}' изменено и сохранено в '{changed_image_name}'")
print(f"Alpha: {alpha} ({action})")