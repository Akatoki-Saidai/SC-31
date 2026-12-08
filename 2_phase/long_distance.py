import sys
from pathlib import Path
import queue
import threading

sys.path.insert(
    0,
    str(Path(__file__).resolve().parent.parent/"1_definition")
)
from def_GNSS import GNSS

def run_long_distance_phase(dictionary):
    pass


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


