import cv2
import os
import sys

# ----------- 設定値 -----------
alpha = 1.5  # コントラストの係数
beta = 0.0   # 明るさの調整値
# ----------------------------

def process_subfolders(main_folder_path):
    """
    指定されたメインフォルダ内の各サブフォルダにある画像を処理する。
    """
    # 1. メインフォルダの存在チェック
    if not os.path.isdir(main_folder_path):
        print(f"[ERROR] 指定されたフォルダが存在しません: {main_folder_path}")
        return

    # 2. メイン出力フォルダのパスを生成
    #    （指定されたフォルダと同じ階層に'ADJUSTED'フォルダを作成）
    norm_path = os.path.normpath(main_folder_path)
    parent_dir = os.path.dirname(norm_path)
    # 親ディレクトリがない場合（カレントディレクトリ直下）も考慮
    main_output_folder = os.path.join(parent_dir, "ADJUSTED")
    
    print(f"[INFO] メイン出力フォルダ: {main_output_folder}")

    # 3. メインフォルダ内のサブフォルダをスキャン
    try:
        # os.scandirを使用して効率的にディレクトリのみをリストアップ
        subfolders = [entry for entry in os.scandir(main_folder_path) if entry.is_dir()]
    except OSError as e:
        print(f"[ERROR] フォルダをスキャンできませんでした: {e}")
        return

    if not subfolders:
        print(f"[INFO] 処理対象のサブフォルダが見つかりませんでした: {main_folder_path}")
        return

    # 4. 各サブフォルダをループ処理
    for subfolder_entry in subfolders:
        input_subfolder_path = subfolder_entry.path
        subfolder_name = subfolder_entry.name
        print(f"\n--- 処理中: {subfolder_name} ---")

        # 5. 対応する出力サブフォルダを作成
        output_subfolder_path = os.path.join(main_output_folder, subfolder_name)
        os.makedirs(output_subfolder_path, exist_ok=True)

        # 6. サブフォルダ内の画像ファイルを処理
        try:
            image_files = [f for f in os.listdir(input_subfolder_path)
                           if f.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp'))]
            
            # ファイルリストを名前の昇順でソート
            image_files.sort()
            
        except OSError as e:
            print(f"[ERROR] 画像ファイルをリストできませんでした: {e}")
            continue  # 次のサブフォルダへ

        if not image_files:
            print("[INFO] このフォルダに処理対象の画像はありません。")
            continue

        for filename in image_files:
            input_filepath = os.path.join(input_subfolder_path, filename)
            output_filepath = os.path.join(output_subfolder_path, filename)

            try:
                image = cv2.imread(input_filepath)
                if image is None:
                    print(f"[WARNING] 画像を読み込めませんでした (スキップ): {filename}")
                    continue

                # コントラスト調整を実行
                adjusted = cv2.convertScaleAbs(image, alpha=alpha, beta=beta)
                
                # 処理後の画像を保存
                cv2.imwrite(output_filepath, adjusted)
                print(f"[OK] 出力: {output_filepath}")

            except Exception as e:
                print(f"[ERROR] ファイル処理中にエラーが発生しました {filename}: {e}")

if __name__ == '__main__':
    if len(sys.argv) != 2:
        print("[USAGE] python contrastAdjust.py <source_folder_path>")
        sys.exit(1)

    folder_to_process = sys.argv[1]
    process_subfolders(folder_to_process)