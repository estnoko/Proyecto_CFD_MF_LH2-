# Concatenate vapour temperatures produced using
# buoyantBousinessqPvapFoam and vapour-1D model
import pandas as pd
import os
import numpy as np
# Create a list with the names of directories that contain
# temperature data
dirnames = os.listdir()
datanames = []
for name in dirnames:
    try:
        # Automatically identify whether the dirname is a number
        float(name)
        datanames.append(name)
    except:
        print("Skipping directory or file: " + name)

# Sort
order = np.sort([int(name) for name in datanames])
datanames = [str(name) for name in order]
print(datanames)
# Remove 0 time
datanames = datanames[1:]
# Create final dataframe; the columns should be the mesh! (correcf)
# Read vapour mesh from the first solution directory
mesh = pd.read_csv(datanames[0] + "/vap_mesh.csv", skiprows = 3, header=None)
# Exclude closing bracket
mesh = mesh.iloc[:-1]
# Convert to float
floatmesh = np.array([float(m) for m in mesh.values])
# Generate column names
colnames = floatmesh/max(floatmesh)
# Convert column names to string with three decimal places
df_vaptemp = pd.DataFrame(columns=["{:.3f}".format(name) for name in colnames])

print(df_vaptemp)
# Append each column to the new dataframe
for name in datanames:
    df = pd.read_csv(name + "/vap_temp.csv", skiprows = 3, header=None)
    # Convert to float
    temp = []
    for i in df[:-1].iterrows():
        temp.append(float(i[1]))
    temp = np.array([temp])
    # Append the temperature array to the finial dataframe
    df_vaptemp = df_vaptemp.append(pd.DataFrame(temp, columns=df_vaptemp.columns))

df_vaptemp.index = datanames
print(df_vaptemp)
df_vaptemp.to_csv("postProcessing/vap_temp.csv")