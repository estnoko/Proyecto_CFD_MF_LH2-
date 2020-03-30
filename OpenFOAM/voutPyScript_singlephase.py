# 
import os # To interact with the bash shell
from read_flowRate import read_log_flowrate, getPostprocPath # Automate the generation of v_out.csv
case_path = os.getcwd() +'/' # Get current working directory
postProcPath = getPostprocPath(case_path)
filename = "outletFlowRate.log" # Hard coded in postProc_singlephase
read_log_flowrate(case_path,filename)
print(case_path)
