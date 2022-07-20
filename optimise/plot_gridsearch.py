"""
Plots the results of a GridSearch
of a cost function over a grid of
parameters composed by

[eta_min, eta_max] x [Uv_min, Uv_max]

J(x) = w_1 * (p_mod - p_exp)**2 + w_2 * (temp_l_mod - temp_l_exp)
+ w_3 * (temp_v_mod - temp_v_exp)

Where w_1 >> w_2 and w_3 owing to exp error
"""

import pickle  # data source
import matplotlib.pyplot as plt  # visualisation
import numpy as np  # find arguments of min J
from mpl_toolkits import mplot3d

with open("optimal.pkl", "rb") as f:
    a_dict = pickle.load(f)

# Extract parameter space
ETA = a_dict["grid"][0]

# Just for matplotlib convention
U = a_dict["grid"][1]

# Extract loss function
L = a_dict["Jout"]
fig = plt.figure(figsize=(10, 10))
# 3D plot
ax = plt.axes(projection="3d")

surf = ax.plot_surface(ETA, U, L, cmap="viridis")
surf2 = ax.scatter3D(ETA, U, L, cmap="inferno")
ax.set_xlabel("eta")
ax.set_ylabel("U")
ax.set_zlabel("Loss")

ax.view_init(30, 135)

fig.colorbar(surf, shrink=0.5, aspect=5, ax=ax)
plt.savefig("gridsearch.png")


print(a_dict["x0"])
