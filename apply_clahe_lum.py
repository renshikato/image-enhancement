import cv2
import os
import sys
import datetime

# ----------- 設定値 -----------
# CLAHEのパラメータ
CLIP_LIMIT = 10.0
TILE_GRID_SIZE = (8, 8)
# ----------------------------

def enhance_image_clahe_color(input_path: str, output_path: str):
    """
    CLAHEを適用してカラー画像のコントラストを向上させる関数
    """
    img = cv2.imread(input_path, cv2.IMREAD_COLOR)
    if img is None:
        print(f"警告: 画像を読み込めませんでした: {input_path}")
        return

    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
    l_channel, a_channel, b_channel = cv2.split(lab)

    clahe = cv2.createCLAHE(clipLimit=CLIP_LIMIT, tileGridSize=TILE_GRID_SIZE)
    enhanced_l_channel = clahe.apply(l_channel)

    enhanced_lab = cv2.merge([enhanced_l_channel, a_channel, b_channel])
    enhanced_img_color = cv2.cvtColor(enhanced_lab, cv2.COLOR_LAB2BGR)

    cv2.imwrite(output_path, enhanced_img_color)

def save_parameters(folder_path: str):
    """
    パラメータをテキストファイルに保存する関数
    """
    # パラメータを辞書として定義
    params = {
        "datetime": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "clip_limit": CLIP_LIMIT,
        "tile_grid_size": TILE_GRID_SIZE
    }
    
    # 保存するファイルパスを生成
    filepath = os.path.join(folder_path, "parameters.txt")
    
    try:
        with open(filepath, "w", encoding="utf-8") as f:
            for key, value in params.items():
                f.write(f"{key}: {value}\n")
        print(f"[INFO] パラメータを保存しました: {filepath}")
    except IOError as e:
        print(f"[ERROR] パラメータファイルの保存に失敗しました: {e}")


def apply_clahe_to_folders(main_folder_path: str):
    """
    指定されたメインフォルダ内の画像を処理する。
    サブフォルダがあればサブフォルダ単位で、なければメインフォルダ直下を処理する。
    """
    if not os.path.isdir(main_folder_path):
        print(f"[ERROR] 指定されたフォルダが存在しません: {main_folder_path}")
        return

    norm_path = os.path.normpath(main_folder_path)
    parent_dir = os.path.dirname(norm_path)
    main_output_folder = os.path.join(parent_dir, "CLAHE")
    
    print(f"[INFO] メイン出力フォルダ: {main_output_folder}")
    
    # フォルダ作成とパラメータ保存を先に行う
    os.makedirs(main_output_folder, exist_ok=True)
    save_parameters(main_output_folder)

    # (入力パス, 出力パス, ログ用フォルダ名) のタプルを格納するリスト
    process_targets = []

    try:
        entries = list(os.scandir(main_folder_path))
        subfolders = [entry for entry in entries if entry.is_dir()]
    except OSError as e:
        print(f"[ERROR] フォルダをスキャンできませんでした: {e}")
        return

    if subfolders:
        # --- (変更前と同じ) サブフォルダが存在する場合 ---
        print(f"[INFO] {len(subfolders)}個のサブフォルダを処理します。")
        for subfolder_entry in subfolders:
            input_path = subfolder_entry.path
            output_path = os.path.join(main_output_folder, subfolder_entry.name)
            process_targets.append((input_path, output_path, subfolder_entry.name))
    
    else:
        # --- (変更点) サブフォルダが存在しない場合 ---
        print(f"[INFO] サブフォルダが見つかりません。メインフォルダを直接処理します。")
        log_name = f"{os.path.basename(norm_path)} (メインフォルダ)"
        # メインフォルダ自身を入力とし、CLAHEフォルダを出力先とする
        process_targets.append((main_folder_path, main_output_folder, log_name))


    # --- 共通の画像処理ループ ---
    for input_folder, output_folder, log_name in process_targets:
        
        # 出力フォルダがまだ作られていなければ作成
        os.makedirs(output_folder, exist_ok=True)
        
        print(f"\n--- 処理中: {log_name} ---")

        try:
            # 入力フォルダ内の画像ファイルのみをリストアップ (os.scandirを使用)
            image_files = [f.name for f in os.scandir(input_folder)
                           if f.is_file() and f.name.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp'))]
            image_files.sort()
            
        except OSError as e:
            print(f"[ERROR] 画像ファイルをリストできませんでした: {e}")
            continue

        if not image_files:
            print("[INFO] このフォルダに処理対象の画像はありません。")
            continue

        for filename in image_files:
            input_filepath = os.path.join(input_folder, filename)
            output_filepath = os.path.join(output_folder, filename)

            try:
                # CLAHE処理関数を呼び出す
                enhance_image_clahe_color(input_filepath, output_filepath)
                print(f"[OK] 出力: {output_filepath}")
            except Exception as e:
                print(f"[ERROR] ファイル処理中にエラーが発生しました {filename}: {e}")

if __name__ == '__main__':
    if len(sys.argv) != 2:
        print("[USAGE] python clahe_images.py <source_folder_path>")
        sys.exit(1)

    folder_to_process = sys.argv[1]
    # (変更点) 呼び出す関数名を変更
    apply_clahe_to_folders(folder_to_process)