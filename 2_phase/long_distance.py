import sys
from pathlib import Path
import queue
import threading
import numpy as np
import cv2
from smbus2 import SMBus

sys.path.insert(
    0,
    str(Path(__file__).resolve().parent.parent/"1_definition")
)
from def_GNSS import GNSS
from def_cameraRead import camera

# OpenCVのHSV範囲: H=0〜179, S=0〜255, V=0〜255
Parachute_color_range = [
    (np.array(["パラシュートの色をHSV表記で入力(下限)"]),np.array(["パラシュートの色をHSV表記で入力(上限)"])),
    (np.array(["パラシュートの色をHSV表記で入力(下限)"]),np.array(["パラシュートの色をHSV表記で入力(上限)"])),
]

_KERNEL = np.ones((5, 5), np.uint8)
cam = camera()

def detect_parachute(
frame,
hsv_ranges=Parachute_color_range,
area_ratio_threshold=0.05,
top_crop_ratio=0.0,
):
    """
    cameraRead()のBGR画像からパラシュートの面積割合と回避方向を返す。

    Args:
        frame: cameraRead()が返すBGR画像 (NumPy配列)
        hsv_ranges: [(lower, upper), ...] のHSVしきい値リスト
        area_ratio_threshold: 回避を発動する面積割合のしきい値 (例: 0.05 = 画面の5%)
        top_crop_ratio: 画面上部を無視する割合 (例: 0.3 で上30%の空を除外)

    Returns:
        dict:
            detected (bool): パラシュート回避が必要か
            area_ratio (float): 検出領域の面積割合 (0.0〜1.0)
            avoid_dir (str): 回避すべき旋回方向 ("right" / "left" / "none")
            error (bool): 処理エラーの有無
    """
    result = {
        "detected": False,
        "area_ratio": 0.0,
        "avoid_dir": "none",
        "error": False,
    }
    try:
    #フレーム取得(BGR形式のNumpy配列、失敗時はNone)
        while True:
            frame = cam.cameraRead()
        if frame is None:
            continue
        h, w = frame.shape[:2]
        roi = frame[:, :]
        #縦の画素数 × 横の画素数
        total_pixels = roi.shape[0] * roi.shape[1] 
        #HSV形式に変換し、パラシュートの色面積を計算する
        hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        mask = np.zeros(hsv.shape[:2], dtype = np.uint8)
        for lower, upper in hsv_ranges:
            mask = cv2.bitwise_or(mask, cv2.inRange(hsv, lower, upper))
        #オープニング処理によるノイズ除去
        mask = cv2.morphologyEx(mask, CV2.MORPH_OPEN, _KERNEL)
        #輪郭を抽出
        contours = cv2.findContours(
        mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )[-2]

        if not contours:
            return result
        #見つかった輪郭から最も面積が大きいものを選択
        largest = max(contours, key=cv2.contourArea)
        area = cv2.contourArea(largest)
        area_ratio = area / total_pixels
        result["area_ratio"] = area_ratio

        #回避動作が必要かの判定
        if area_ratio >= area_ratio_threshold:
            result["detected"] = True
            moments = cv2.moments(largest)
            if moments["m00"] != 0:
                cx = moments["m10"] / moments["m00"]
                result["avoid_dir"] = "right" if cx < (w / 2) else "left"
            else:
                result["avoid_dir"] = "right"
        return result
    
    except Exception:
        result["error"] = True
        return result

def run_long_distance_phase(dictionary):
    pass

if __name__ == "__main__":

    gnss = GNSS()
    gnss_queue= queue.Queue(maxsize=1)
    stop_event = threading.Event()

    gnss_thread = threading.Thread(
        target = gnss.gnss_loop,
        args = (gnss_queue, stop_event),
        name = "GNSS_Thread"
    )

    # ===== Start the GNSS thread =====
    gnss_thread.start()

    # ===== long distance phase =====
    try:
        pass
    #run_long_distance_phase(dictionary)
    finally:
        stop_event.set() 
        gnss_thread.join()
