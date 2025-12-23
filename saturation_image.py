import cv2
import numpy as np
import argparse
import sys
import os  # パス操作のために追加

def process_saturation_png(input_path, output_path):
    # 1. 16bit PNGを読み込み
    img_16bit = cv2.imread(input_path, cv2.IMREAD_UNCHANGED)
    
    if img_16bit is None:
        print(f"エラー: 画像ファイルを読み込めませんでした: {input_path}")
        sys.exit(1)

    if len(img_16bit.shape) != 3:
        print(f"エラー: 入力画像が3チャンネル（RGB/BGR）ではありません。")
        sys.exit(1)

    # 2. float32にキャストして正規化
    img_float = img_16bit.astype(np.float32) / 65535.0

    # 3. HSVへ変換
    hsv_float = cv2.cvtColor(img_float, cv2.COLOR_BGR2HSV)

    # 4. S（Saturation）チャンネルを抽出
    _, s_float, _ = cv2.split(hsv_float)

    # 5. 16bitに戻す
    s_16bit = (s_float * 65535.0).astype(np.uint16)

    # 6. 保存
    success = cv2.imwrite(output_path, s_16bit)
    
    if success:
        print(f"保存完了: {output_path}")
    else:
        print(f"エラー: 保存に失敗しました。")

def main():
    parser = argparse.ArgumentParser(description="16bit PNGから彩度を抽出し、同じフォルダに保存します。")
    parser.add_argument("input", help="入力PNGファイルのパス")
    parser.add_argument("-o", "--output", help="出力パスを指定したい場合のみ使用")

    args = parser.parse_args()

    input_path = args.input
    
    # --- 出力パスの自動生成ロジック ---
    if args.output:
        # ユーザーが出力先を直接指定した場合はそれを使う
        output_path = args.output
    else:
        # 入力パスを「ディレクトリ」「ファイル名」「拡張子」に分解
        # 例: data/images/sea.png -> dirname="data/images", basename="sea.png"
        dirname = os.path.dirname(input_path)
        basename = os.path.basename(input_path)
        # 拡張子を除いたファイル名を取得 (例: "sea")
        filename_wo_ext = os.path.splitext(basename)[0]
        
        # 同じディレクトリに "_s.png" を付けて保存パスを作成
        output_filename = f"{filename_wo_ext}_s.png"
        output_path = os.path.join(dirname, output_filename)
    # --------------------------------

    process_saturation_png(input_path, output_path)

if __name__ == "__main__":
    main()