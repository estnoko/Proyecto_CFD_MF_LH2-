# Reads a postprocessing log and writes the values
# To a decently formatted file
# For the cylindrical 2D mesh

file = open("outFlowRate.log", "r")

line = file.readline()
Time = []
Mass_OutFlow = []

while line:
    if "Time =" in line:
        splitted = line.split()
        Time.append(splitted[2])
    if "sum(outlet) of phi" in line:
        splitted = line.split()
        Mass_OutFlow.append(splitted[4])
file.close()

a = file.readlines()
w = a.copy()

# Define the lines where "patch" will be replaced to be consistent with the nomenclature
p2wedge_lines = [36, 37, 43, 44, 50, 51 , 57, 58, 77, 85, 86, 99, 100];

p2wall_lines = [71, 72, 78, 79, 92, 93];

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
