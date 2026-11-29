import sys
from pathlib import Path
from smbus2 import SMBus
sys.path.insert(
    0,
    str(Path(__file__).resolve().parent.parent/"1_definition")
)
from def_TH import BMP
import time
busnum = 1
bus = SMBus(busnum)

ICM42670P = ICM(bus)

BMP581 = BMP(bus)

while(True):
    time.sleep(1)
    print(BMP581.read())
    print(ICM42670P.read())