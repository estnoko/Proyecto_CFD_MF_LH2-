#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sat Aug 17 17:21:33 2019

@author: felipe
"""
def write_U(tank, filename):
    """Writes 0/U dictionary to set the inlet velocity at the
    vapour liquid interface, represented by the dictionaries bottom_1
    and bottom_2 """
    file = open(filename, "r")
    w = file.readlines()
    
    for i in range(len(w)): 
            # Search for the bottom_1 inlet
        try:
            i_b1 = w[i].index('bottom_1')
            w[i+3] = "\t\t  value \t\t\t   uniform (0 " + "%.4e" % tank.v_z + " 0);\n"
            print("U updated with the advective velocity in bottom_1")
        except:
            pass
    
    for i in range(len(w)): 
            # Search for the bottom_2 inlet
        try:
            i_b1 = w[i].index('bottom_2')
            w[i+3] = "\t\t  value \t\t\t   uniform (0 " + "%.4e" % tank.v_z + " 0);\n"
            print("U updated with the advective velocity in bottom_2")
        except:
            pass
        
    file.close()
    
    file = open(filename, "w")
    for line in w:
        file.write(line)
    file.close()
    
    return