#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sat Dec  7 18:04:45 2019

@author: felipe
"""
import pandas as pd
import numpy as np

# import sys # To read inputs from a shell
# print (sys.argv[0])
# print (sys.argv[1])

def getPostprocPath(case_path):
    """ Create postProcessing path based on CasePath
    The function postProc must be run beforehand"""
    file = open(case_path+'latestTime.txt','r')
    for i in file:
        dirName = i
    dirName = dirName.replace('\n','')
    file.close()
    return "postProcessing/flowRatePatch(name=outlet)/"+dirName+"/surfaceFieldValue.dat"

def read_FlowRate(case_path,postproc_path):
    """Reads volumetric flowrate postrocess output from OpenFOAM
    ,creates an outlet velocity DataFrame and writes the DataFrame
    into a v_out.csv file in the case folder"""
    
    file = open(case_path+postproc_path,"r")
    a = file.readlines()

    t = []
    V_dot = []

    for i in a:
        line = i.split()
        
        if 'Area' in line:
            A = float(line[3])
        if len(line)==2:
            t.append(float(line[0]))
            V_dot.append(float(line[1]))

    # Create numpy arrays
    v_out = np.array(V_dot)/A
    t = np.array(t)
    df = pd.DataFrame({'Time':t,'v_out':v_out})
    # Write to file
    df.to_csv(case_path + 'v_out.csv',index=False)
    file.close()
