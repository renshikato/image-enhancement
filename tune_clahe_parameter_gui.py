# ----------- ライブラリのインポート -----------
# ★★★ tkinter関連をcv2より先にインポート ★★★
import tkinter as tk
from tkinter import filedialog, ttk
import cv2
import os
import sys
import datetime
from PIL import Image, ImageTk

# ----------- 設定値 -----------
# CLAHEのパラメータ
CLIP_LIMIT = 2.0
TILE_GRID_SIZE = (8, 8)
# ----------------------------

# GUIアプリケーションのクラス
class ClaheGUI:
    def __init__(self, master):
        self.master = master
        self.master.title("CLAHE パラメータ調整 GUI")

        # --- 変数の初期化 ---
        self.image_path = None
        self.original_cv_image = None
        self.clip_limit = tk.DoubleVar(value=CLIP_LIMIT)
        self.tile_size = tk.IntVar(value=TILE_GRID_SIZE[0])

        # --- GUIウィジェットの作成と配置 ---
        
        # 1. 上部フレーム (ファイル選択ボタン)
        top_frame = ttk.Frame(self.master)
        top_frame.pack(pady=10)
        
        ttk.Button(top_frame, text="画像を開く", command=self.open_image).pack()

        # 2. 中央フレーム (画像表示エリア)
        image_frame = ttk.Frame(self.master)
        image_frame.pack(padx=10, pady=10)

        self.original_label = ttk.Label(image_frame, text="元画像")
        self.original_label.pack(side=tk.LEFT, padx=10)

        self.clahe_label = ttk.Label(image_frame, text="CLAHE適用後")
        self.clahe_label.pack(side=tk.LEFT, padx=10)

        # 3. 下部フレーム (スライダーコントロール)
        control_frame = ttk.Frame(self.master, padding=10)
        control_frame.pack(fill=tk.X, padx=10, pady=5)

        # clipLimit スライダー
        ttk.Label(control_frame, text="clipLimit:").grid(row=0, column=0, sticky="w")
        self.clip_slider = ttk.Scale(control_frame, from_=1.0, to=40.0, orient=tk.HORIZONTAL, variable=self.clip_limit, command=self.update_image)
        self.clip_slider.grid(row=0, column=1, sticky="ew")
        self.clip_value_label = ttk.Label(control_frame, text=f"{self.clip_limit.get():.1f}")
        self.clip_value_label.grid(row=0, column=2, padx=5)

        # tileGridSize スライダー
        ttk.Label(control_frame, text="tileGridSize:").grid(row=1, column=0, sticky="w")
        self.tile_slider = ttk.Scale(control_frame, from_=2, to=32, orient=tk.HORIZONTAL, variable=self.tile_size, command=self.update_image)
        self.tile_slider.grid(row=1, column=1, sticky="ew")
        self.tile_value_label = ttk.Label(control_frame, text=f"{self.tile_size.get()}x{self.tile_size.get()}")
        self.tile_value_label.grid(row=1, column=2, padx=5)
        
        control_frame.columnconfigure(1, weight=1)

    def open_image(self):
        """ファイルダイアログを開き、画像を選択して表示する"""
        path = filedialog.askopenfilename()
        if not path:
            return
        
        self.image_path = path
        self.original_cv_image = cv2.imread(self.image_path)
        
        self.display_image(self.original_cv_image, self.original_label)
        self.update_image()

    def update_image(self, event=None):
        """スライダーの値に基づいてCLAHEを適用し、画像を更新する"""
        if self.original_cv_image is None:
            return

        clip_val = self.clip_limit.get()
        tile_val = self.tile_size.get()

        try:
            lab = cv2.cvtColor(self.original_cv_image, cv2.COLOR_BGR2LAB)
            l_channel, a_channel, b_channel = cv2.split(lab)
            
            clahe = cv2.createCLAHE(clipLimit=clip_val, tileGridSize=(tile_val, tile_val))
            enhanced_l_channel = clahe.apply(l_channel)
            
            enhanced_lab = cv2.merge([enhanced_l_channel, a_channel, b_channel])
            processed_image = cv2.cvtColor(enhanced_lab, cv2.COLOR_LAB2BGR)

            self.display_image(processed_image, self.clahe_label)
            
            self.clip_value_label.config(text=f"{clip_val:.1f}")
            self.tile_value_label.config(text=f"{tile_val}x{tile_val}")

        except Exception as e:
            print(f"エラーが発生しました: {e}")

    def display_image(self, cv_image, label_widget):
        """OpenCV画像をTkinterで表示できる形式に変換して表示する"""
        h, w = cv_image.shape[:2]
        max_h, max_w = 400, 400
        scale = min(max_w/w, max_h/h)
        if scale < 1:
            w, h = int(w * scale), int(h * scale)
            resized_image = cv2.resize(cv_image, (w, h))
        else:
            resized_image = cv_image

        rgb_image = cv2.cvtColor(resized_image, cv2.COLOR_BGR2RGB)
        pil_image = Image.fromarray(rgb_image)
        tk_photo = ImageTk.PhotoImage(image=pil_image)
        
        label_widget.config(image=tk_photo)
        label_widget.image = tk_photo


if __name__ == "__main__":
    root = tk.Tk()
    app = ClaheGUI(root)
    root.mainloop()