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

#(phase1 関数の存在確認)
#phase2　機器の動作確認
#phase3　落下判定 ←必要か？　吊り下げられてるときどんな状況によるかな？
#phase4　空中分離の高さ判定

#(phase　分離)
#phase　落下状況確認　姿勢修正　出来たらパラシュートに引っかかってるかも判定とそこからの脱出も入れたい

#↓無駄説はある
#phase5　何かしらの機器が死んでるとき何が死んでるか判定
#(phase6　LiDARだけ生きてる時の空中分離判定)
#(phase4　LiDAR IMUは生きてる時の空中分離判定)
#(phase7 thは生きてる時の空中分離判定)

#完了した事項のメモは消す
#ある程度完成してから英語のメモにします。英語にしても読めない

#～必須～
#絶対に止まらないように流れは要検討
#フェーズ移行されたとき、するときどんな状況か確認すり合わせ　特に時間周り　ガチ事故起こりかねない
#ニクロム線の切り方入れる
#本体の動かし方をいれる
#phaseの数字も他のフェーズみて後でちゃんと管理します　周回させるならまじで気を付けないといけない
#timeの管理　FALL_STARTじゃなくてphase_STARTを逐一作るようにします。　それとフェーズ全体の制限時間も作ります
#実際の環境を気にかける
#そもそもニクロム線？の切断にどのくらいの時間がかかるのか分からないし空中で時間がぶれるんじゃないの？要確認
#落下判定要ります？空中分離強行と一緒に冗長化のもと二大巨頭と化してる　←機体の状況の安定性確保のためいるかも　降下時の状況あんまわかってないです
#加速度の向き、imuの向き確認
#実験のlog見て実際の数値とかブレ見ながら調整必須
#LiDARが死んでるのかデータが取れない高さか混同しないようにする　←今のスレッド導入で解決しそう
#スレッド導入したんで中身も変える　とはいえあまり理解できてない
#簡単なスレッド形式で問題がないか確認

#～冗長性を鑑みつつ検討～
#log用print
#while Trueで周回させる必要はないかも　とはいえ何かしらに使えるかも使いたい
#SC-31の流れをなぞってるので取捨選択　洗練させたい
#空中分離の判定は出来る限りバグの無い厳格な形にしたい　とはいえ動かないことも怖い
#急な機器の数値ブレはどこまで考えるか　どこまできれいに処理できるか
#時間はフラグ管理？
#time.sleep()使うのLiDARだけならスレッドもLiDARだけでいいかね

   #～phaseの構造関連～
   #ある程度phaseの統合したい　←概形を作ってからかな
   #どこまでphaseとして管理するか要検討
   #ある程度phaseを制限時間で管理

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

            d = lidar.read()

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
    while True:#関数がなかったら時限式で分離がしかないかな？パラシュートは空中分離以外でもいいだろうし　←とはいえ空中分離
        cut = False
        phase = 2

        #関数が入ってるか確認　待機フェーズ時点と統合したら短くなるかも？
        #関数が入ってなかったら一旦関数を入れなおすみたいな
        if not TFmini:
            phase = 5
        if not ICM:
            phase = 5
        if not BMP:
            phase = 5
        #if not GPIOsetup:
            #
        
        FALL_TIME_SEC = 1800#関数が見つからない時用の分離までの時間
        fall_start_time = time.time()

        while phase == 2:

            #制限時間内に全機器の動作が確認できなかったため何が死んでるか確認へ
            FALL_TIME_SEC = 180
            if time.time() - fall_start_time >= FALL_TIME_SEC:
                phase = 5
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

                #サブキャリアとの距離が測れるかで動作確認
                d = def_LiDAR.read()
                if d is None:
                    time.sleep(0.5)
                    continue
            except:
                continue

            #全機器動作確認完了
            phase = 3

        while phase == 3:
            FALL_TIME_SEC = 1800 #分離までの時間 ここでphase4にいくのもありか？
            if time.time() - fall_start_time >= FALL_TIME_SEC:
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
                    phase = 4
                    break
            except:
                continue

        while phase==4:
            FALL_TIME_SEC = 1800 #分離までの時間
            if time.time() - fall_start_time >= FALL_TIME_SEC:
                cut = True
                break

            try:#ここも機器のバグでtan(theta)が小さくなったりしかねない？やっぱり落下判定は機体の状況の安定性確保のためいるか
                ax,ay,az,gx,gy,gz=def_6axisIMU.read()
                d=def_LiDAR.read()

                #船首方向(ax)と重力方向の角度を求める　tan(theta)が小さいときは船首方向が重力方向に近いとき
                theta = math.acos(ax / math.sqrt(ax**2 + ay**2 + az**2))
                
                time.sleep(0.5)
                
                k=math.tan(theta)*d

                if k<=1 and d<=1.3:
                    cut = True
                    break
            except:
                continue

        while phase == 5:#制限時間いる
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
                d = def_LiDAR.read()
                if d is not None:
                    LiDAR = True
            except:
                pass

            if LiDAR == True and imu == True:
                phase = 4
                break
            if LiDAR == True:
                phase = 6
                break
            if th == True:
                phase = 7
                break

        while phase == 6:#LiDARは生きてる時の空中分離判定
            try:
                d = def_LiDAR.read()
                if d <1.3:
                    cut = True
                    break
                time.sleep(0.5)
            except:
                continue

        while phase == 7:#THは生きてる時の空中分離判定 無茶かも　これを他の空中分離判定に入れるのはいいかもだけど止まりやすくはなるよね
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

    #ニクロム線カットの処理をする よ
    try:
        GPIO.output(NICHROME_PIN, 1)#sc31から余裕のコピペ
        time.sleep(15)
        GPIO.output(NICHROME_PIN, 0)
    except:#ここで切れなかったら終わりの判定をすべきか否か  切れた判定はどうしようかな
        pass



    #姿勢判定
    try:
        ax,ay,az,gx,gy,gz=def_6axisIMU.read()
        if az>=0:
            phase=7#遠距離フェーズの数字をいれるかスタック検知に行かせるか
        if az<0:
            #機体を起こす行動
    except:
        pass

    #ここで姿勢が修正できないならスタック判定を出すのがいいかな？なんかにはまって動けないときの処理は遠距離フェーズにあるのかしら
    #
    #パラシュート色のなにかが至近距離にあればパラシュートから脱出するような動作を入れてもいいかと思ったけど
    #遠距離フェーズの仕事の気がしてきた
