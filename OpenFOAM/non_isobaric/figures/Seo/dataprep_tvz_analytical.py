""" dataprep_tvz_analytical.py
This scripts takes a partially complete table with
values relevant for the vapour temperature profile
during the non-isobaric evaporation of a cryogen in
a storage tank. These values are obtained with the 
singlephase CFD model, buoyantBoussinesqPvapFoam. 
On the basis of these values, the table is expanded
and ready to be used to recreate the analytical
temperature profiles for the vapour phase.

"""

from analytical_Tvz_OF import dataprep_Tvz
import os

# Set directory where the CFD results are
results_path = "/home/felipe/Dropbox/weathering/results/non_isobaric/"
if not os.path.exists(results_path):
    results_path = "/mnt/d/Dropbox/weathering/results/non_isobaric/"

filename = "analytical_base.csv"

##  Seo et al tanks
# LF = 0.30
dataprep_Tvz(results_path + "singlephase/Seo/LF_30_neq_fit/postProcessing/" + filename)
# LF = 0.50
dataprep_Tvz(results_path + "singlephase/Seo/LF_50_neq_fit/postProcessing/" + filename)
# LF = 0.70
dataprep_Tvz(results_path + "singlephase/Seo/LF_70_neq_fit/postProcessing/" + filename)

## Kang et al. tanks

# LF = 0.30
dataprep_Tvz(
    results_path + "singlephase/Kang/LF_30_kwSST_fit/postProcessing/" + filename
)

# LF = 0.50
dataprep_Tvz(
    results_path + "singlephase/Kang/LF_50_kwSST_fit/postProcessing/" + filename
)

# LF = 0.80
dataprep_Tvz(
    results_path + "singlephase/Kang/LF_80_kwSST_fit/postProcessing/" + filename
)

# Small tank, LF = 0.97

LF = 0.30
dataprep_Tvz(
    results_path + "singlephase/small/LF_30/postProcessing/" + filename
)

# LF = 0.97
dataprep_Tvz(
    results_path + "singlephase/small/LF_97/postProcessing/" + filename
)
