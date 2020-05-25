""" Python script """
import shutil
import sys
import os

# Source CRYODIR
sys.path.append(os.environ["CRYODIR"])
# Import BOG functionality
from postProcessing import write_QVL, merge_grad_temp

# Call function
merge_grad_temp()
# Copy and edit script to include non-default arguments
qvl_fnames = ["gradT_1.log", "gradT_2.log"]
# case_path = root_dir = os.getcwd().split("/")[-1] + "/"
case_path = ""
write_QVL(case_path, qvl_fnames)
root_dir = os.getcwd().split("/")[-1]
shutil.copy("Q_VL.csv", root_dir)
