import sys
from pathlib import Path
from smbus2 import SMBus
import time
sys.path.insert(0, str(Path(__file__).resolve().parent.parent/"1_definition"))
from def_TH import BMP
from def_6axisIMU import ICM
from def_GNSS import GNSS
from def_LiDAR import TMmini
from def_Magnetic import BM

class GetTelm:
    def __init__(self, bus):
        busnum = 1
        self.bus = SMBus(busnum)
        # Initialize sensor objects
        ICM42670P = ICM(bus)
        BMP581 = BMP(bus)
        GNSS = GNSS(bus)
        TMmini = TMmini(bus)
        BM = BM(bus)
    def read(self):
        return sens_data = {
            "BMP581": BMP581.read(),
            "ICM42670P": ICM42670P.read(),
            "GNSS": GNSS.read(),
            "TMmini": TMmini.read(),
            "BM": BM.read()
        }