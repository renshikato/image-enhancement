import cv2
import os
import sys

# ----------- 設定値 -----------
alpha = 5  # Contrast coefficient
beta = 0    # Brightness adjustment value 
output_suffix = '_adjusted'  # Suffix to add to output image filenames
# ----------------------------

def adjust_contrast_in_folder(folder_path):
    if not os.path.isdir(folder_path):
        print(f"[ERROR] folder is not exist: {folder_path}")
        return

    image_files = [f for f in os.listdir(folder_path)
                if f.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp'))]

    if not image_files:
        print("[INFO] Target images not found")
        return

    output_folder = os.path.join(folder_path, 'adjusted')
    os.makedirs(output_folder, exist_ok=True)

    for filename in image_files:
        filepath = os.path.join(folder_path, filename)
        image = cv2.imread(filepath)

        if image is None:
            print(f"[WARNING] Unable to load image: {filename}")
            continue

        adjusted = cv2.convertScaleAbs(image, alpha=alpha, beta=beta)

        name, ext = os.path.splitext(filename)
        output_path = os.path.join(output_folder, f"{name}{output_suffix}{ext}")
        cv2.imwrite(output_path, adjusted)
        print(f"[OK] Output: {output_path}")

if __name__ == '__main__':
    if len(sys.argv) != 2:
        print("[USAGE] python contrastAdjust.py <folder_path>")
        sys.exit(1)

    folder = sys.argv[1]
    adjust_contrast_in_folder(folder)
