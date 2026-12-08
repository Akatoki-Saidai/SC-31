import sys
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parent.parent/"1_definition")
)
from i2c_manager import i2c_manager


bus = i2c_manager(1)  #generation of bus and lock


try:
    pass

finally:
    bus.close()