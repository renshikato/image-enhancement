import cv2 as cv
import numpy as np
import glob
import sys
import os


def convertAndSort(folder_path):
    if not os.path.isdir(folder_path):
        print(f"Error: Selected folder is not exist: {folder_path}")
        return
    
    # Generate Folder Name
    parent_dir = folder_path.rstrip("/\\") + "_ColorJPG"
    rc_folder = os.path.join(parent_dir, "RC")
    lc_folder = os.path.join(parent_dir, "LC")
    
    # Make Output Folders
    os.makedirs(parent_dir, exist_ok=True)
    os.makedirs(rc_folder, exist_ok=True)
    os.makedirs(lc_folder, exist_ok=True)

    # Supports both uppercase and lowercase file extensions (.tif, .TIF etc.)
    image_files = glob.glob(os.path.join(folder_path, "*.tif")) + glob.glob(os.path.join(folder_path, "*.TIF"))
    image_files.sort()  # Explicitly specify sort order (by name)

    for file_path in image_files:
        bayer_img = cv.imread(file_path, cv.IMREAD_UNCHANGED)

        if bayer_img is None:
            print(f"Failed to load {file_path}")
            continue

        print(f"Processing: {file_path} | shape: {bayer_img.shape}, dtype: {bayer_img.dtype}")

        # convert 16bit → 8bit : Normalization
        # 上位ビットから下位ビットまですべてを圧縮しているため、明るさに偏りがある画像だと本来の見た目から離れた画像に変換される可能性がある
        if bayer_img.dtype == np.uint16:
            bayer_img_8bit = cv.convertScaleAbs(bayer_img, alpha=255.0 / 65535.0)
        else:
            bayer_img_8bit = bayer_img

        # Bayer Demosaicing
        rgb_img = cv.cvtColor(bayer_img_8bit, cv.COLOR_BayerBG2BGR)

        # Set the Save File Name
        filename = os.path.basename(file_path).replace(".tif", ".jpg").replace(".TIF", ".jpg")
        name, ext = os.path.splitext(filename)
        if name.endswith("_RC16"):
            save_path = os.path.join(rc_folder, filename)
        elif name.endswith("_LC16"):
            save_path = os.path.join(lc_folder, filename)

        # Save as JPEG (specify quality)
        cv.imwrite(save_path, rgb_img, [int(cv.IMWRITE_JPEG_QUALITY), 95])
        print(f"Saved: {save_path}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python processingPostDive.py <folder_path>")
    else:
        convertAndSort(sys.argv[1])
