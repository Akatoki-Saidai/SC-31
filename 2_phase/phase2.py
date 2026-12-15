#parachuting_phase
import time
import math
import threading
import sys
from pathlib import Path 

sys.path.insert(
    0,
    str(Path(__file__).resolve().parent.parent/"1_definition")
)

from def_6axisIMU import ICM
from ded_LiDAR import TFmini
from def_TH import BMP
from init_GPIO import GPIOsetup

#メモ

#(step1 関数の存在確認)
#step2　機器の動作確認
#step3　落下判定 ←必要か？　吊り下げられてるときどんな状況によるかな？
#step4　空中分離の高さ判定

#(step　分離)
#step　落下状況確認　姿勢修正　出来たらパラシュートに引っかかってるかも判定とそこからの脱出も入れたい

#↓無駄説はある
#step5　何かしらの機器が死んでるとき何が死んでるか判定
#(step6　LiDARだけ生きてる時の空中分離判定)
#(step4　LiDAR IMUは生きてる時の空中分離判定)
#(step7 thは生きてる時の空中分離判定)

#完了した事項のメモは消す
#ある程度完成してから英語のメモにします。英語にしても読めない

#～必須～
#絶対に止まらないように流れは要検討
#想定されてないルートの抜け穴がないか確認　AIでも確認
#フェーズ移行されたとき、するときどんな状況か確認すり合わせ　特に時間周り　ガチ事故起こりかねない
#モーター駆動入れる
#本体の動かし方をいれる
#stepの数字逐一確認
#timeの管理 sleepも必要なものか適切な時間か要検討
#実際の環境を気にかける
#パラシュート分離は空中で時間がぶれるんじゃないの？要確認
#加速度の向き、imuの向き確認
#実験のlog見て実際の数値とかブレ見ながら調整必須
#Lock使ったスレッド形式で問題がないか確認
#今のLiDAR関数だと正しい値が出せてないときNoneを返すから今のままだと返す値が狂ってるときは生きてる判定になるけど死んでる判定にしてもいいかも
#↑バグはスレッドで受け止めてくれるなら問題がないのでは

#～冗長性を鑑みつつ検討～
#log用print
#SC-31の流れをなぞってるので取捨選択　洗練させたい
#空中分離の判定は出来る限りバグの無い厳格な形にしたい　とはいえ動かないことも怖い
#急な機器の数値ブレはどこまで考えるか　どこまできれいに処理できるか
#time.sleep()使うのLiDARだけならスレッドもLiDARだけでいいかね
#落ちたら即分離も作った方がいい

   #～stepの構造関連～
   #ある程度stepの統合したい　←概形を作ってからかな
   #どこまでstepとして管理するか要検討

#～欲しいデータ～
#最適な落とす高さは知らないといけないよね
#上がる前でも後でも高さの初期値があったら使えるかも


def start_lidar_thread(lidar):
    state = {
        "data": None,
        "alive": False,
        "none_count": 0,
    }
    #Lock使用
    lock = threading.Lock()
    stop_event = threading.Event()

    def _loop():
        while not stop_event.is_set():
            try:
                d = lidar.read()
                with lock:
                    state["data"] = d
                    if d is None:
                        state["none_count"] += 1
                        # 連続で取れない場合のみ異常扱い　とはいえ読み取り関数側の待機時間と関係あるから要確認・調整
                        if state["none_count"] >= 20:
                            state["alive"] = False
                    else:
                        state["none_count"] = 0
                        state["alive"] = True
            except Exception as e:
                print(f"LiDAR Error: {e}")
                with lock:
                    state["alive"] = False

    t = threading.Thread(target=_loop, name="LiDAR_Thread", daemon=True)
    t.start()
    return t, stop_event, state, lock


def safe_norm(ax, ay, az):
    return math.sqrt(ax * ax + ay * ay + az * az)


def main2(initial_altitude=None):
    phase_start = time.time()
    phase_timeout_sec = 1800
    step2_timeout_sec = 180
    step3_timeout_sec = 180
    step4_timeout_sec = 180
    step5_timeout_sec = 180
    step6_timeout_sec = 180
    step7_timeout_sec = 180
    #ここはstepごとに変えていきます　要実験

    imu = ICM()
    th = BMP()
    lidar = TFmini()
    gpio = GPIOsetup()

    lidar_thread, stop_event, lidar_state, lidar_lock = start_lidar_thread(lidar)

    start_h = initial_altitude#待機フェーズでとっておけることを期待
    #上手く取れない環境なら高度を基にした判定はやめます。

    step = 2
    step_start = time.time()
    cut = False

    #step変更と開始時間のリセットを行う　よ
    def set_step(next_step):
        nonlocal step, step_start
        step = next_step
        step_start = time.time()

    try:
        while not cut:
            now = time.time()

            #強制カット
            if now - phase_start >= phase_timeout_sec:
                print("Phase timeout -> force cut")
                cut = True
                break

            #ここで距離を取り直し　毎周とるじゃなくてstepの頭に付ける方がCPU負荷が軽いなら変えてもいいかな
            with lidar_lock:
                d = lidar_state["data"]
                lidar_ok = lidar_state["alive"]

            if step == 2:
                if now - step_start >= step2_timeout_sec:
                    set_step(5)
                    continue

                try:
                    h = th.read()
                    imu_val = imu.read()
                    if h is None or imu_val is None or not lidar_ok or d is None:
                        time.sleep(0.2)
                        continue

                    ax, ay, az, gx, gy, gz = imu_val
                    if any(v is None for v in (ax, ay, az, gx, gy, gz)):
                        time.sleep(0.2)
                        continue

                    if start_h is None:
                        start_h = h
                    
                    set_step(3)

                except Exception as e:
                    print(f"Step 2 error: {e}")
                    time.sleep(0.2)

            elif step == 3:
                if now - step_start >= step3_timeout_sec:
                    cut = True
                    continue

                time.sleep(0.5)
                try:
                    h = th.read()
                    imu_val = imu.read()

                    if h is None or imu_val is None:
                        continue

                    ax, ay, az, gx, gy, gz = imu_val
                    if any(v is None for v in (ax, ay, az, gx, gy, gz)):
                        continue

                    #仮置き　初期高度とれなさそうなら消して構造を変えます
                    if start_h is None:
                        start_h = h

                    #センサー単位・軸の向き・落下中の加速度挙動を実機ログで確認して調整する
                    #落下判定の要素も相談しつつ決めたい
                    _ = safe_norm(ax, ay, az)
                    g = math.sqrt(ax**2 + ay**2 + az**2)
                    if (start_h - h) > 1.0 and g > 1:
                        set_step(4)
                except Exception as e:
                    print(f"Step 3 error: {e}")

            elif step == 4:
                if now - step_start >= step4_timeout_sec:
                    cut = True
                    continue

                time.sleep(0.2)
                try:
                    imu_val = imu.read()
                    if imu_val is None or d is None:
                        continue

                    ax, ay, az, gx, gy, gz = imu_val
                    if any(v is None for v in (ax, ay, az, gx, gy, gz)):
                        continue

                    #バグ取り
                    norm = safe_norm(ax, ay, az)
                    if norm < 1e-6:
                        continue

                    #重力方向と船首方向(ax)の角度差を求めます
                    #うっかりkが極大に振ったんだとき分岐するか検討
                    #axのプラスマイナスが狂ってるときの分岐も検討
                    cos_theta = max(-1.0, min(1.0, ax / norm))
                    theta = math.acos(cos_theta)
                    k = math.tan(theta) * d
                    if k <= 1.0 and d <= 1.3:
                        cut = True
                    
                except Exception as e:
                    print(f"Step 4 error: {e}")

            elif step == 5:
                if now - step_start >= step5_timeout_sec:
                    cut = True
                    continue

                th_ok = False
                imu_ok = False
                try:
                    if th.read() is not None:
                        th_ok = True
                except Exception:
                    pass

                try:
                    imu_val = imu.read()
                    if imu_val is not None and all(v is not None for v in imu_val):
                        imu_ok = True
                except Exception:
                    pass

                #それぞれの状況でできる空中分離判定へ
                if lidar_ok and imu_ok:
                    set_step(4)
                elif lidar_ok:
                    set_step(6)
                elif th_ok:
                    set_step(7)
                else:
                    time.sleep(0.5)

            elif step == 6:
                if now - step_start >= step6_timeout_sec:
                    cut = True
                    continue

                time.sleep(0.2)
                try:
                    if lidar_ok and d is not None and d < 1.3:
                        cut = True
                except Exception as e:
                    print(f"Step 6 error: {e}")

            elif step == 7:
                if now - step_start >= step7_timeout_sec:
                    cut = True
                    continue

                time.sleep(0.5)
                try:
                    h = th.read()
                    if h is not None and start_h is not None and (start_h - h) > 1.0:
                        cut = True
                except Exception as e:
                    print(f"Step 7 error: {e}")

        #パラシュート分離処理（GPIO駆動？を入れる）
        #実地で動かして必要時間とかぶれがあるなら調べたい
        #切れるまで周回させてもいいかも　←バッテリーと相談で回数を決めてもいいかな
        #それとカットがどうにもうまくいかないときどうするか検討
        try:
            pass
        except Exception as e:
            print(f"Step cutting error: {e}")
            pass
        

    finally:
        stop_event.set()
        lidar_thread.join(timeout=2.0)

    #分離後の最低限の姿勢確認　駆動・スタック復帰は遠距離フェーズに頼んだ方がはやいかも
    #分離して落ちた瞬間前進させたらさらに絡まりにくいかも
    try:
        imu_val = imu.read()
        if imu_val is not None and imu_val[2] is not None:
            az = imu_val[2]
            attitude_ok = az >= 0
            print(f"Post-cut attitude az={az}, upright={attitude_ok}")
    except Exception as e:
        print(f"Post-cut IMU check error: {e}")

    return #なにか