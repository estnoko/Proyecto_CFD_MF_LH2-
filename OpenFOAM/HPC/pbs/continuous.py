# Continuous submission on CX2 2-hours queue
import time
import os
import sys

PBS_NAME = sys.argv[1]
# 2 Hours 1 minute periodic job submission
try:
    PERIOD = sys.argv[2]
except NameError:
    PERIOD = 3600 * 2 + 60  # 2 Hours default

for i in range(0, 12):
    # Submit PBS cx2 simulation to be run
    # for a long time """
    os.system("qsub " + PBS_NAME)
    # Sleep for period seconds and iterate """
    time.sleep(PERIOD)
