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
#timeの管理
#実際の環境を気にかける
#パラシュート分離は空中で時間がぶれるんじゃないの？要確認
#加速度の向き、imuの向き確認
#実験のlog見て実際の数値とかブレ見ながら調整必須
#LiDARが死んでるのかデータが取れない高さか混同しないようにする　←今のスレッド導入で解決しそう
#スレッド導入したんで中身も変える　とはいえあまり理解できてない
#簡単なスレッド形式で問題がないか確認
#今のLiDAR関数だと正しい値が出せてないときNoneを返すから今のままだと返す値が狂ってるときは生きてる判定になるけど死んでる判定にしてもいいかも
#↑バグはスレッドで受け止めてくれるなら問題がないのでは

#～冗長性を鑑みつつ検討～
#log用print
#SC-31の流れをなぞってるので取捨選択　洗練させたい
#空中分離の判定は出来る限りバグの無い厳格な形にしたい　とはいえ動かないことも怖い
#急な機器の数値ブレはどこまで考えるか　どこまできれいに処理できるか
#time.sleep()使うのLiDARだけならスレッドもLiDARだけでいいかね

   #～stepの構造関連～
   #ある程度stepの統合したい　←概形を作ってからかな
   #どこまでstepとして管理するか要検討

#～欲しいデータ～
#最適な落とす高さは知らないといけないよね
#上がる前でも後でも高さの初期値があったら使えるかも


# 共有変数
lidar_data = None
# 停止用
stop_event = threading.Event()


def lidar_loop(lidar, stop_event):

    global lidar_data
    global lidar_alive

    while not stop_event.is_set():

        try:

            d = LiDAR.read()

            lidar_data = d
            lidar_alive = True

        except Exception as e:

            print(f"LiDAR Error: {e}")

            lidar_alive = False

lidar = TFmini()

lidar_thread = threading.Thread(
    target=lidar_loop,
    args=(lidar, stop_event),
    name="LiDAR_Thread"
)

lidar_thread.start()

def main2():
    PHASE2_START_TIME = time.time()

    #制限時間設定 要調整
    PHASE2_FAIL_SEC = 1800#phase失敗判定までの時間
    STEP2_FAIL_SEC = 180
    STEP3_FAIL_SEC = 180
    STEP4_FAIL_SEC = 180
    STEP5_FAIL_SEC = 180
    STEP6_FAIL_SEC = 180
    STEP7_FAIL_SEC = 180

    cut = False
    step = 2

    while True:#関数がなかったら時限式で分離がしかないかな？パラシュートは空中分離以外でもいいだろうし　←とはいえ空中分離
        #関数が入ってるか確認　待機フェーズ時点と統合したら短くなるかも？
        #関数が入ってなかったら一旦関数を入れなおすみたいなことも検討
        if (not TFmini) or (not ICM) or (not BMP):
            STEP5_START_TIME = time.time()
            step = 5
        #if not GPIOsetup:
            #
        
        STEP2_START_TIME = time.time()

        while step == 2:

            #制限時間内に全機器の動作が確認できなかったため何が死んでるか確認へ
            if time.time() - STEP2_START_TIME >= STEP2_FAIL_SEC:
                STEP5_START_TIME = time.time()
                step = 5
                break

            try:
                h = def_TH.read()
                if h is None:
                    time.sleep(0.5)
                    continue
                
                ax,ay,az,gx,gy,gz = def_6axisIMU.read()
                if if any(v is None for v in [ax, ay, az, gx, gy, gz]):
                    time.sleep(0.5)
                    continue

                d = lidar_data
                if lidar_alive == True:
                    time.sleep(0.5)
                    continue
            except:
                continue

            #全機器動作確認完了
            STEP3_START_TIME = time.time()
            step = 3

        while step == 3:
            if time.time() - STEP3_STRAT_TIME >= STEP3_FAIL_SEC:
                cut = True
                break

            time.sleep(1.0)

            try:
                h =def_TH.read()
                if h is None:
                    continue
                
                ax,ay,az,gx,gy,gz=def_6axisIMU.read()
                if any(v is None for v in [ax,ay,az,gx,gy,gz]):
                    continue

                #落下判定(仮)
                #一定時間加速度が一定値より大きい＋高度変化が丸いかなと思ってます
                g = math.sqrt(ax**2 + ay**2 + az**2)
                if g > 1 and start_h - h > 1:
                    STEP4_START_TIME = time.time()
                    step = 4
                    break
            except:
                continue

        while step==4:
            FALL_TIME_SEC = 1800 #分離までの時間
            if time.time() - STEP4_START_TIME >= STEP4_FAIL_SEC:
                cut = True
                break

            try:#ここも機器のバグでtan(theta)が小さくなったりしかねない？やっぱり落下判定は機体の状況の安定性確保のためいるか
                ax,ay,az,gx,gy,gz=def_6axisIMU.read()
                d=lidar_data

                #船首方向(ax)と重力方向の角度を求める　tan(theta)が小さいときは船首方向が重力方向に近いとき
                theta = math.acos(ax / math.sqrt(ax**2 + ay**2 + az**2))
                
                time.sleep(0.5)
                
                k=math.tan(theta)*d

                if k<=1 and d<=1.3:
                    cut = True
                    break
            except:
                continue

        while step == 5:
            if time.time() - STEP5_START_TIME = STEP5_FAIL_SEC:
                cut = True
                break
            
            #動作していないのはなにか確認
            LiDAR = False
            imu = False
            th = False#消していいかも

            try:
                h = def_TH.read()
                if h is not None:
                    th = True
            except:
                pass
                

            try:
                ax,ay,az,gx,gy,gz = def_6axisIMU.read()
                if all(v is not None for v in [ax,ay,az,gx,gy,gz]):
                    imu = True
            except:
                pass

            try:
                if lidar_alive == True:
                    LiDAR = True
            except:
                pass

            if LiDAR == True and imu == True:
                STEP4_START_TIME = time.time()
                step = 4
                break
            if LiDAR == True:
                STEP6_START_TIME = time.time()
                step = 6
                break
            if th == True:
                STEP7_START_TIME = time.time()
                step = 7
                break

        while step == 6:#LiDARは生きてる時の空中分離判定
        if time.time() - STEP6_START_TIME = STEP6_FAIL_SEC:
                cut = True
                break
        
            try:
                d = def_LiDAR.read()
                if d <1.3:
                    cut = True
                    break
                time.sleep(0.5)
            except:
                continue

        while step == 7:#THは生きてる時の空中分離判定 無茶かも　これを他の空中分離判定に入れるのはいいかもだけど止まりやすくはなるよね
        if time.time() - STEP7_START_TIME = STEP7_FAIL_SEC:
                cut = True
                break
         
            try:
                h = def_TH.read()
                if syokikoudo - h > 1:
                    cut = True
                    break
                time.sleep(0.5)
            except:
                continue

        #切断可能判定
        if cut == True:
            break

    #パラシュート分離
    try:

    except:#ここで切れなかったら何らかの判定をすべきか否か  切れた判定はどうしようかな
        pass



    #姿勢判定　姿勢判定だけして駆動は遠距離に任せたかったり
    try:
        ax,ay,az,gx,gy,gz=def_6axisIMU.read()
        if az>=0:
            step=8#遠距離フェーズの数字をいれるかスタック検知に行かせるか
        if az<0:
            #機体を起こす行動
    except:
        pass

    #ここで姿勢が修正できないならスタック判定を出すのがいいかな？なんかにはまって動けないときの処理は遠距離フェーズにあるのかしら
    #
    #パラシュート色のなにかが至近距離にあればパラシュートから脱出するような動作を入れてもいいかと思ったけど
    #遠距離フェーズの仕事の気がしてきた
