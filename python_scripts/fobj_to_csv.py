""" Read function objects in the postProcessing solver,
merge all the results in separated files and produce a
single .csv file for each function object.
"""

import sys
import os  # To interact with the bash shell

sys.path.append(os.environ["CRYODIR"])
from postProcessing import concat_of_fobjs

# Obtain case path
CASE_PATH = os.getcwd() + "/"  # Get current working directory
# FOBJ_NAME = "flowRatePatch(name=outlet)"
# Get the list of all the function object directories
FOBJ_NAMES = os.listdir("postProcessing")
print(FOBJ_NAMES)
# Separate flowrate function objectes from the remainder
FLOWRATE_NAMES = [s for s in FOBJ_NAMES if "flowRatePatch" in s]
FIELDFOBJ_NAMES = [s for s in FOBJ_NAMES if "flowRatePatch" not in s]
print(FLOWRATE_NAMES)
for FOBJ_NAME in FLOWRATE_NAMES:
    df = concat_of_fobjs(CASE_PATH, FOBJ_NAME, skiprows=4)
    df.to_csv(CASE_PATH + FOBJ_NAME + ".csv")

# FOBJ_NAME = "flowRatePatch(name=bottom_1)"
for FOBJ_NAME in FIELDFOBJ_NAMES:
    df = concat_of_fobjs(CASE_PATH, FOBJ_NAME, skiprows=3)
    df.to_csv(CASE_PATH + FOBJ_NAME + ".csv")
