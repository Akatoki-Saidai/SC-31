import cv2
#from picamera2 import Picamera2
import time
from IPython.display import Image
from IPython.display import display

# とりあえず実行時ブロッキング前提 -n秒毎のdig出す感じで
def calculate_turning_angle():
    '''
    camera = Picamera2()
    camera.start()
    '''
    camera = cv2.VideoCapture(0)  # Open the default camera (index 0)
    img_before = camera.read()[1]

    time.sleep(0.1)

    img_after = camera.read()[1]

    # AKAZE特徴量マッチング
    akaze = cv2.AKAZE.create()
    kp1, des1 = akaze.detectAndCompute(img_before, None)
    kp2, des2 = akaze.detectAndCompute(img_after, None)

    bf = cv2.BFMatcher(cv2.NORM_HAMMING)
    matches = sorted(bf.knnMatch(des1, des2, k=2), key=lambda x: x[0].distance)

        # 2画像間のマッチング結果画像を作成
    img1_2 = cv2.drawMatches(img_before, kp1, img_after, kp2, matches[:10], None, flags=2)
    decoded_bytes = cv2.imencode('.jpg', img1_2)[1].tobytes()
    display(Image(data=decoded_bytes))

while True:
    calculate_turning_angle()
    time.sleep(1)  # Wait for 1 second before the next iteration