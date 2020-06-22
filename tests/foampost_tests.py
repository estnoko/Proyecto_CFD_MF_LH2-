"""Collect development tests of FoamPost """
from postProcessing import FoamPost

results_path = "/mnt/d/Dropbox/weathering/results/vapour/"
case_dir = "LF_30_coarse_32p/"
obj = FoamPost(results_path, case_dir)