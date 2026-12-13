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
        # Initialize sensor objects
        self.ICM42670P = ICM(bus)
        self.BMP581 = BMP(bus)
        self.GNSS = GNSS(bus)
        self.TMmini = TMmini(bus)
        self.BM = BM(bus)
    def read(self):
        return sens_data = {
            "BMP581": self.BMP581.read(),
            "ICM42670P": self.ICM42670P.read(),
            "GNSS": self.GNSS.gnssloop(), #before: GNSS.read()
            "TMmini": self.TMmini.read(),
            "BM": self.BM.read()
        }

# refer to each sensor ODR
# be sure to set the same ODR for all sensors to avoid data loss