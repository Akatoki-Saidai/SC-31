import sys
from pathlib import Path 

sys.path.insert(
    0,
    str(Path(__file__).resolve().parent.parent/"1_definition")
)
from def_TH import BMP
import time

BMP581 = BMP()

while(True):
    time.sleep(1)
    print(BMP581.read())