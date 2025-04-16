import os
import pandas as pd

# Initialize dictionaries to collect data by time
mesh_data = {}
temp_data = {}

# Define the list of time folders
time_folders = [str(t) for t in range(60, 7981, 60)]

# Loop through each folder
for folder in time_folders:
    mesh_path = os.path.join(folder, 'vap_mesh.csv')
    temp_path = os.path.join(folder, 'vap_temp.csv')

    if os.path.exists(mesh_path) and os.path.exists(temp_path):
        # Read data skipping the first 5 rows
        mesh_col = pd.read_csv(mesh_path, header=None, skiprows=5).squeeze()
        temp_col = pd.read_csv(temp_path, header=None, skiprows=5).squeeze()

        mesh_data[folder] = mesh_col
        temp_data[folder] = temp_col
    else:
        print(f"Warning: Missing data in folder {folder}")

# Create DataFrames
vap_meshes = pd.DataFrame(mesh_data)
vap_temps = pd.DataFrame(temp_data)

# Save files
vap_meshes.to_csv("consolidated_meshes.csv", index=False)
vap_temps.to_csv("consolidated_temps.csv", index=False)