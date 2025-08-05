import cv2
import glob
import os
import sys
import numpy as np

# --- 1. 引数のチェックと設定 ---
# スクリプト実行時の引数が3つ（スクリプト名、入力フォルダ、形式）であるかを確認
if len(sys.argv) != 3:
    print("使い方: python convert.py <入力フォルダ> <フォーマット (jpg または png)>")
    sys.exit(1)

# 引数を変数に格納
INPUT_FOLDER = sys.argv[1]
OUTPUT_FORMAT = sys.argv[2].lower()  # jpg/pngの指定を小文字に統一

# --- 2. 入力フォルダの存在確認 ---
if not os.path.isdir(INPUT_FOLDER):
    print(f"エラー: 指定されたフォルダが存在しません: {INPUT_FOLDER}")
    sys.exit(1)

# --- 3. 出力形式に応じた設定 ---
# 出力形式（'jpg'または'png'）に応じて、出力フォルダ名と拡張子を決定
if OUTPUT_FORMAT == 'jpg':
    OUTPUT_FOLDER = INPUT_FOLDER.rstrip('/\\') + "_ColorJPG"
    output_ext = ".jpg"
elif OUTPUT_FORMAT == 'png':
    OUTPUT_FOLDER = INPUT_FOLDER.rstrip('/\\') + "_ColorPNG"
    output_ext = ".png"
else:
    print(f"エラー: 無効なフォーマットです: {sys.argv[2]}")
    print("'jpg' または 'png' を指定してください。")
    sys.exit(1)

# 出力フォルダを作成（既に存在する場合は何もしない）
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# --- 4. 対象画像のリストを取得 ---
# 拡張子の大文字・小文字（.tif, .TIF）両方に対応
image_files = glob.glob(os.path.join(INPUT_FOLDER, "*.tif")) + glob.glob(
    os.path.join(INPUT_FOLDER, "*.TIF")
)
image_files.sort()  # ファイル名でソートして処理順を一定にする

# --- 5. 画像処理のループ ---
for file_path in image_files:
    # IMREAD_UNCHANGEDで元のビット深度のまま読み込む
    bayer_img = cv2.imread(file_path, cv2.IMREAD_UNCHANGED)

    if bayer_img is None:
        print(f"画像の読み込みに失敗しました: {file_path}")
        continue

    print(
        f"処理中: {file_path} | サイズ: {bayer_img.shape}, データ型: {bayer_img.dtype}"
    )

    # JPG形式で保存する場合のみ、16bit画像を8bit画像に変換
    if OUTPUT_FORMAT == 'jpg' and bayer_img.dtype == np.uint16:
        # 0-65535の範囲を0-255の範囲に正規化して変換
        processed_bayer = cv2.convertScaleAbs(bayer_img, alpha=(255.0/65535.0))
    else:
        # PNGの場合や、元の画像が8bitの場合はそのまま使用
        processed_bayer = bayer_img

    # Bayerデモザイキング処理（Bayer BGパターンをBGRカラーに変換）
    rgb_img = cv2.cvtColor(processed_bayer, cv2.COLOR_BayerBG2BGR)

    # 出力ファイル名の作成
    base_filename = os.path.basename(file_path)
    filename_without_ext = os.path.splitext(base_filename)[0]
    output_filename = filename_without_ext + output_ext
    save_path = os.path.join(OUTPUT_FOLDER, output_filename)

    # --- 6. 形式に応じて画像を保存 ---
    if OUTPUT_FORMAT == 'jpg':
        # 品質95でJPEG保存
        cv2.imwrite(save_path, rgb_img, [int(cv2.IMWRITE_JPEG_QUALITY), 95])
    elif OUTPUT_FORMAT == 'png':
        # PNGで保存（16bit画像は16bit PNGとして保存される）
        cv2.imwrite(save_path, rgb_img)

    print(f"保存完了: {save_path}")

print("\nすべての処理が完了しました。")