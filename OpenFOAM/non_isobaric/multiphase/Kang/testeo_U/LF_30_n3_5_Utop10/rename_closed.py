# Renames the boundary patches to wall and wedge, respectively
# For the cylindrical 2D mesh

file = open("constant/polyMesh/boundary", "r")
a = file.readlines()
w = a.copy()

# Define the lines where "patch" will be replaced to be consistent with the nomenclature. To be python compliant, substract "1" from the number of the file.

p2wedge_lines = [21, 22, 49, 50]
p2wall_lines = [28, 29, 35, 36, 42, 43]

for i in p2wedge_lines:
    w[i] = a[i].replace('patch','wedge')

for i in p2wall_lines:
    w[i] = a[i].replace('patch','wall')

file.close()

file = open("constant/polyMesh/boundary", "w")

# Write the new files
for line in w:
    file.write(line)
file.close()
