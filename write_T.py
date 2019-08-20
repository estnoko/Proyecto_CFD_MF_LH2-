#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sat Aug 17 17:55:33 2019

@author: felipe
"""

def write_T(tank, filename):
    """Writes 0/T dictionary to set the overall heat transfer coefficient
    for the vapour phase, the saturation temperature, the air temperature
    and the vapour thermal conductivity
    vapour liquid interface, represented by the dictionaries bottom_1
    and bottom_2 """

    file = open(filename, "r")
    w = file.readlines()
    
     # Search for the bottom_1 inlet
    for i in range(len(w)): 
        try:
            i_b1 = w[i].index('bottom_1') # Get the index of the line bottom_1

            i_u = w[i+3].index("uniform") + 8 # Get the index of the substring uniform and move to the end of the word
            print(i_u)
            w[i+3] = w[i+3][:i_u] + "%.4f" % tank.cryogen.T_sat + ";\n"
            print("T_V(z=0) updated with the cryogen T_sat in bottom_1")
        except:
            pass
    
    # Search for the bottom_2 inlet
    for i in range(len(w)):  
        try:
            i_b2 = w[i].index('bottom_2') # Get the index of the line bottom_1
            i_u = w[i+3].index("uniform") + 8 # Get the index of the substring uniform and move to the end of the word
            w[i+3] = w[i+3][:i_u] + "%.4f" % tank.cryogen.T_sat + ";\n"
            print("T_V(z=0) updated with the cryogen T_sat in bottom_1")
        except:
            pass
    # Correct the internalField
    for i in range(len(w)): 
        try:
            i_b2 = w[i].index('internalField') # Get the index of the line bottom_1
            i_u = w[i].index("uniform") + 8 # Get the index of the substring uniform and move to the end of the word
            w[i] = w[i][:i_u] + "%.4f" % tank.cryogen.T_sat + ";\n"
            print("T_V(t=0) updated with the cryogen T_sat")
        except:
            pass
        
    # Correct air temperature
    for i in range(len(w)):  
        try:
            i_b2 = w[i].index('tank_wall') # Get the index of the line bottom_1
            i_u = w[i+3].index("uniform") + 8 # Get the index of the substring uniform and move to the end of the word
            w[i+3] = w[i+3][:i_u] + "%.4f" % tank.T_air + ";\n"
            print("Air temperature updated")
        except:
            pass
        
    for i in range(len(w)): 
        try:
            i_b2 = w[i].index('this->refValue()') # Get the index of the line where T_air is defined
            i_u = w[i].index("=") + 2 # Get the index of the substring uniform and move to the end of the word
            w[i] = w[i][:i_u] + "%.4f" % tank.T_air + ";\n"
            print("T_V(t=0) updated with the cryogen T_sat")
        except:
            pass
        
    # Correct U
    
    for i in range(len(w)): 
        try:
            i_b2 = w[i].index('const scalar U =') # Get the index of the line where T_air is defined
            i_u = w[i].index("=") + 2 # Get the index of the substring uniform and move to the end of the word
            w[i] = w[i][:i_u] + "%.4e" % tank.U_V + ";\n"
            print("U_V updated")
        except:
            pass
        
    # Correct k
    
    for i in range(len(w)): 
        try:
            i_b2 = w[i].index('const scalar k =') # Get the index of the line where T_air is defined
            i_u = w[i].index("=") + 2 # Get the index of the substring uniform and move to the end of the word
            w[i] = w[i][:i_u] + "%.4e" % small_tank.cryogen.k_V + ";\n"
            print("k_V updated")
        except:
            pass
        
    file.close()
    
    file = open(filename, "w")
    for line in w:
        file.write(line)
    file.close()
    
    return