""" pressure_Seo
Compare pressure build-up between Seo et al (2010) model
and experimental results. Four models will be compared:

* Equilibrium model
* 1-D / 1-D model
* Single phase model: eta calculated and eta fitted 
* Multiphase model: pressure at the interface

Felipe Huerta and Velisa Vesovic - May 2021 
"""

# Import modules
import pandas as pd
import os
import sys
import matplotlib.pyplot as plt
import numpy as np
# Source CRYODIR
sys.path.append(os.environ["CRYODIR"])
# User defined functions
from postProcessing import concat_of_fobjs

# Seo et al. experimental data is part of cryo-foam
# and can be loaded from the repository

def source_p_exp(filename, exp_path = os.environ["CRYODIR"] + '/validation/non_isobaric/Seo_2010_LN2/exp_data/'):
    df_exp = pd.read_csv(exp_path + filename)
    t_exp = df_exp['Time_min'].values * 60
    p_exp = df_exp['Pressure_Pa'].values
    return t_exp, p_exp

# Get experimental data path
exp_path = os.environ["CRYODIR"] + 'validation/non_isobaric/Seo_2010_LN2/exp_data/'
print(os.listdir(exp_path))

# Source experimental data

# Define function object to be sourced
fobj_name = 'p_average/'
# Define empty arrays
t_exp = []
p_exp = []
t_sp = []
p_sp = []

# Define filenames for experimental and modelling results
fnames_exp = ['Seo_LF70_2.5W_exp.csv']

# Source experimental data
for name in fnames_exp:
    t, p = source_p_exp(name, exp_path)
    t_exp.append(t)
    p_exp.append(p)

# Choose a colour paleter from ColorBrewer
# https://colorbrewer2.org/#type=diverging&scheme=RdBu&n=4
colors = ["#525252", "#ca0020", "#f4a582", "#92c5de", "#0571b0"]

# plt.show()
# Load modelling data
results_path = '/home/felipe/Dropbox/weathering/results/non_isobaric/'
fig_path = results_path + 'figures/'
suffix = 'postProcessing/p_average/0/volFieldValue_0.dat'
# Singlephase pressure profile with calculated evaporative fraction
p_sp_eta_calc = concat_of_fobjs(results_path + 'singlephase/Seo/LF_70_neq/', fobj_name = 'p_average')
# Singlephase profile with eta best fit
p_sp_eta_fit = concat_of_fobjs(results_path + 'singlephase/Seo/LF_70_neq_fit/', fobj_name = 'p_average')
# Multiphase pressure profile at the vapour-liquid interface (z = 0.717*height)
p_mp = pd.read_csv(results_path+'multiphase/Seo/LF_70/p_int.csv')
print(p_mp.columns)
# Plot experimental data
plt.plot(t, p, 'ro', label = 'Exp.', color = colors[0])
# Plot single phase results, calc
plt.plot(p_sp_eta_calc['Time'].values, p_sp_eta_calc['p_average'].values, 
ls = '--', label = r"SP, $\eta_{e,calc} = 0.32$", color = colors[1])
# Plot single phase results, fit
plt.plot(p_sp_eta_fit['Time'].values, p_sp_eta_fit['p_average'].values, 
ls = '-', label = r"SP, $\eta_{e,fit} = 0.24$", color = colors[1])
# Plot multiphase results
plt.plot(p_mp['Time'].values, p_mp['avg(p)'].values, 
ls = '-', label = r"MP", color = colors[2])

plt.tick_params(labelsize = 12)
plt.ylabel('Pressure / Pa')
plt.xlabel('Time / s')
plt.legend()
plt.savefig(fname = fig_path + 'LF70_2.5W_Seo.svg', bbox_inches = 'tight')
#print(os.listdir(results_path))
plt.show()