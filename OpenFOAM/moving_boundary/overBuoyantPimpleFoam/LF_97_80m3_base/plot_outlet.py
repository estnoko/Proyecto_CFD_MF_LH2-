# Script to plot outlet velocity
# Import python modules
import pandas as pd
import matplotlib.pyplot as plt

# read v_out.csv
tv = pd.read_csv("v_out.csv")
tv.plot(x='Time',y='v_out')
plt.xlabel("Time / s")
plt.ylabel("Mass flux kg/m^-2s^-1")
plt.show()
