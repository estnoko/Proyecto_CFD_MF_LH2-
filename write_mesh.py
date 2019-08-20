#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sat Aug 17 16:18:03 2019

@author: felipe
"""
def write_mesh(tank, filename, dr=0.01, dz=0.01, r_bump = 0.2, z_bump = 0.1, valve_r = 0.1):
    """Write a gmsh file to create a 2D orthogonal hexahedral from python inputs on the new
    created case directory
    """
    file = open(filename, "r")
    w = file.readlines()
    
    for i in range(len(w)): #Begin to modify the file
        # Modify tank radius
        try:
            i_dt = w[i].index('radius =')
            w[i] = "radius = " + str(tank.d_i/2) + ";\n"      
            print("Radius updated")
        except:
            pass
        

        # Modify tank height
        try:
            i_dl = w[i].index('height =')
            w[i] = "height = " + '%.4f' % str(tank.l) + ";\n"      
            print("Height updated")
        except:
            pass
        
        # Modify liquid filling
        try:
            i_dlf = w[i].index('LF =')
            w[i] = "LF = " + str(tank.LF) + ";\n"      
            print("LF updated")
        except:
            pass
        
        # Modify valve radius
        try:
            i_dlf = w[i].index('valve_r =')
            w[i] = "valve_r = radius*" + str(valve_r) + ";\n"      
            print("valve_r updated")
        except:
            pass
        
        
        # Modify dr and r_bump
        try:
            i_dr = w[i].index('dr =')
            w[i] = "dr = " + str(dr) + ";\n"       
            print("dr updated")
        except:
            pass
        
        try:
            i_drb = w[i].index('r_bump =')
            w[i] = "r_bump = " + str(r_bump) + ";\n"      
            print("r_bump updated")
        except:
            pass
        
        # Modify dz
        try:
            i_dz = w[i].index('dz =')
            w[i] = "dz = " + str(dz) + ";\n"  
            print("dz updated")
        except:
            pass
        
        try:
            i_dzb = w[i].index('z_bump =')
            w[i] = "z_bump = " + str(z_bump) + ";\n"      
            print("z_bump updated")
        except:
            pass
        
    file.close()
    
    file = open(filename, "w")
    for line in w:
        file.write(line)
    file.close()
    
    
    return
