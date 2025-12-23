"""
16bitまたは8bitのカラー画像（TIF, PNG, JPG等）を読み込み、
B, G, Rの各チャネルに個別にCLAHEを適用して、
元の色深度を維持したまま画像として保存するスクリプト。

- 16bit (uint16) 入力 -> 16bit (uint16) PNG 出力
- 8bit (uint8) 入力 -> 8bit (uint8) PNG 出力
"""

import cv2 as cv
import numpy as np
import sys
import os

# ----------- 設定値 -----------
# CLAHEのパラメータ
CLIP_LIMIT = 10.0
TILE_GRID_SIZE = (8, 8)
# ----------------------------

def enhance_image_clahe_bgr(input_path: str, output_path: str):
    """
    カラー画像のB, G, R各チャネルにCLAHEを適用する。
    8bit(uint8)と16bit(uint16)の両方に対応。
    """
    # 1. 色深度とチャネルを維持して読み込む
    img_color = cv.imread(input_path, cv.IMREAD_UNCHANGED)
    
    if img_color is None:
        print(f"警告: 画像を読み込めませんでした: {input_path}")
        return
        
    # --- 変更点: 8bit(uint8) も許可 ---
    if img_color.dtype not in [np.uint8, np.uint16]:
        print(f"警告: 8bitまたは16bit画像ではありません (スキップ): {input_path} (dtype: {img_color.dtype})")
        return
        
    if len(img_color.shape) < 3:
        print(f"警告: カラー画像ではありません (スキップ): {input_path}")
        return

    print(f"処理中: {input_path} (dtype: {img_color.dtype})")

    # 2. CLAHEオブジェクトの作成
    clahe = cv.createCLAHE(
        clipLimit=CLIP_LIMIT, 
        tileGridSize=TILE_GRID_SIZE
    )

    # 3. B, G, Rチャネルに分割 (dtypeは維持される)
    b_channel, g_channel, r_channel = cv.split(img_color)

    # 4. 各チャネル (uint8 or uint16) に個別にCLAHEを適用
    enhanced_b = clahe.apply(b_channel)
    enhanced_g = clahe.apply(g_channel)
    enhanced_r = clahe.apply(r_channel)

    # 5. 強化されたチャネルを結合 (dtypeは維持される)
    enhanced_color = cv.merge([enhanced_b, enhanced_g, enhanced_r])

    # 6. 元の色深度のまま保存 (PNG形式を推奨)
    try:
        cv.imwrite(output_path, enhanced_color)
        print(f"[OK] 出力: {output_path}")
    except Exception as e:
        print(f"[ERROR] 保存に失敗しました: {e}")


def apply_clahe_to_folders(main_folder_path: str):
    """
    指定されたメインフォルダ内の画像にCLAHEを適用する。
    (メインフォルダ直下の画像を処理)
    """
    if not os.path.isdir(main_folder_path):
        print(f"[ERROR] 指定されたフォルダが存在しません: {main_folder_path}")
        return

    norm_path = os.path.normpath(main_folder_path)
    parent_dir = os.path.dirname(norm_path)
    
    # --- 変更点: 出力フォルダ名を変更 ---
    main_output_folder = os.path.join(parent_dir, "CLAHE_Processed")
    
    print(f"[INFO] メイン出力フォルダ: {main_output_folder}")
    os.makedirs(main_output_folder, exist_ok=True)

    try:
        # --- 変更点: 8bit画像形式 (jpgなど) も対象に追加 ---
        image_files = [f.name for f in os.scandir(main_folder_path)
                       if f.is_file() and f.name.lower().endswith(
                           ('.tif', '.tiff', '.png', '.jpg', '.jpeg', '.bmp')
                       )]
        image_files.sort()
        
    except OSError as e:
        print(f"[ERROR] 画像ファイルをリストできませんでした: {e}")
        return

    if not image_files:
        print("[INFO] このフォルダに処理対象の画像はありません。")
        return

    print(f"\n--- 処理中: {main_folder_path} ---")
    for filename in image_files:
        input_filepath = os.path.join(main_folder_path, filename)
        
        # 出力はPNG形式に統一 (16bit/8bit両方をサポートするため)
        name, _ = os.path.splitext(filename)
        output_filename = f"{name}_clahe.png"
        output_filepath = os.path.join(main_output_folder, output_filename)

        try:
            # --- 変更点: 呼び出す関数名を変更 ---
            enhance_image_clahe_bgr(input_filepath, output_filepath)
        except Exception as e:
            print(f"[ERROR] ファイル処理中にエラーが発生しました {filename}: {e}")

if __name__ == '__main__':
    if len(sys.argv) != 2:
        # --- 変更点: スクリプト名を変更 ---
        print("[USAGE] python apply_clahe_bgr.py <source_folder_path>")
        sys.exit(1)

    folder_to_process = sys.argv[1]
    # --- 変更点: 呼び出す関数名を変更 ---
    apply_clahe_to_folders(folder_to_process)