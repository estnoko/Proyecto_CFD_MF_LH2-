# 
import os # To interact with the bash shell
from read_flowRate import read_FlowRate, getPostprocPath # Automate the generation of v_out.csv
case_path= os.getcwd() +'/' # Get current working directory
postProcPath = getPostprocPath(case_path)
read_FlowRate(case_path,postProcPath)
print(case_path)
