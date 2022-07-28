"""
Fig 4. Compares pressure build-up predicted by the SP
model and experiments for three different liquid fillings
"""
import pandas as pd  # data handling
import numpy as np  # interpolation
import matplotlib.pyplot as plt

# Source data
df_exp = pd.read_csv("LF_70_exp.csv")
df_mod = pd.read_csv("LF_70_mod.csv")

# Unpack
t_exp = df_exp["Time / s"]
p_exp = df_exp["Pressure / Pa"] / 1e3
t_mod = df_mod["Time / s"]
p_mod = df_mod["Pressure / Pa"] / 1e3

# Debug prints
# print("df_exp", df_exp.head())
# print("df_mod", df_mod.head())

# Plot
plt.plot(t_exp, p_exp, "bo", label="LF = 0.7, Exp.")
plt.plot(t_mod, p_mod, "b-", label="CFD")
plt.tick_params(labelsize=12)
plt.ylabel("Pressure / kPa", size=13)
plt.xlabel("Time / s", size=13)
plt.legend(ncol=2)
plt.savefig("fig4_Seo_P.png", dpi=600)

p_mod_int = np.interp(t_exp, t_mod, p_mod)
rmse = np.mean(np.sqrt((p_mod_int - p_exp) ** 2))
print("RMSE = %.1f Pa" % rmse)
