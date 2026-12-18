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
from def_6axisIMU import ICM

LIMIT_DEG = 30.0     # 異常とみなす傾き
ABNORMAL_TIME = 2.0  # 異常継続時間
EXPECTED_Z_SIGN = 1  # 正常時のZ軸加速度の符号（上下逆なら-1）

goal_lat=35.864194 #目標緯度（仮置き）
goal_lon=139.608028 #目標経度（仮置き）

a = 6378137.0 # equatorial radius[m]
e_2 = 0.00669437999014132 #first eccentricity（WGS84）


# OpenCVのHSV範囲: H=0〜179, S=0〜255, V=0〜255
Parachute_color_range = [
    (np.array(["パラシュートの色をHSV表記で入力(下限)"]),np.array(["パラシュートの色をHSV表記で入力(上限)"])),
    (np.array(["パラシュートの色をHSV表記で入力(下限)"]),np.array(["パラシュートの色をHSV表記で入力(上限)"])),
]

_KERNEL = np.ones((5, 5), np.uint8)
cam = camera()

def calc_limit_deg(ax, ay, az):
    accel_total = math.sqrt(ax**2, ay**2, az**2)
    if accel_total <= 0.001:
        return 180.0
    cos_theta = max(-1.0, min(1.0, EXPECTED_Z_SIGN * az / accel_total))
    return math.degrees(math.acos(cos_theta))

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




#Hubeny's Formula
def distance_to_goal(lat1,lon1,lat2,lon2):
    phi_ave = (lat1+lat2)/2
    delta_phi = lat2-lat1
    delta_lambda = lon2-lon1

    M = a*(1-e_2)/(sqrt(1-e_2*sin(phi_ave)**2))**3 #meridian radius of curvature
    N = a/sqrt(1-e_2*sin(phi_ave)**2) #prime vertical radius of curvature

    distance = sqrt((M*delta_phi)**2+(N*cos(phi_ave)*delta_lambda)**2) #[m]
    return distance


def cal_goal_azimuth(lat,lon,goal_lat,goal_lon):
    X = sin(goal_lon-lon)cos(goal_lat)
    Y = cos(lat)sin(goal_lat)-sin(lat)cos(goal_lat)cos(goal_lon-lon)
    theta_goal = atan2(X,Y)
    return theta_goal

#calculate the angle of rotation
def rotate_cansat(telemetry):
    offset,scale = bm.clibrate_mag()
    cansat_azimuth = bm.calculate_heading(telemetry,offset,scale,roll_deg,pitch_deg)

    lat = telemetry["GNSS"]["lat"]
    lon = telemetry["GNSS"]["lon"]
    goal_azimuth = cal_goal_azimuth(lat,lon,goal_lat,goal_lon)

    rot_deg = cansat_azimuth - goal_azimuth

    return rot_deg

def run_long_distance_phase(telemetry):

    lat_now = telemetry["GNSS"]["lat"]
    lon_now = telemetry["GNSS"]["lon"]

    distance = distance_to_goal(lat_now, lon_now, goal_lat, goal_lon)

    if distance <= 10:
        '''Go phase4'''
        pass 

    detect_result = detect_parachute(frame,hsv_ranges,area_ratio_threshold,top_crop_ratio)

    if detect_result["detected"] == True:
        '''avoidance action'''

    

    


    pass

while True:
    now = time.monotonic()
    try:
        with i2c_lock:
            ax, ay, az, gx, gy, gz = imu.read()
    except OSError:
        continue

    limit = calc_limit_deg(ax, ay, az)
    if limit >= LIMIT_THRESHOLD:
        abnormal_start = None
    elif now - abnormal_start >= ABNORMAL_TIME:
        # 2秒以上、異常状態が続いたとき → 復帰動作を開始
        pass
    else:
        abnormal_start = None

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
