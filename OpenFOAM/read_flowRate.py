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
    file = open(case_path + "latestTime.txt", "r")
    for i in file:
        dirName = i
    dirName = dirName.replace("\n", "")
    file.close()
    return (
        "postProcessing/flowRatePatch(name=outlet)/"
        + dirName
        + "/surfaceFieldValue.dat"
    )


def read_FlowRate(case_path, postproc_path):
    """Reads volumetric flowrate postrocess output from OpenFOAM
    ,creates an outlet flowrate DataFrame and writes the DataFrame
    into a v_out.csv file in the case folder"""

    file = open(case_path + postproc_path, "r")
    a = file.readlines()

    t = []
    V_dot = []

    for i in a:
        line = i.split()

        if "Area" in line:
            A = float(line[3])
        if len(line) == 2:
            t.append(float(line[0]))
            V_dot.append(float(line[1]))

    # Create numpy arrays
    v_out = np.array(V_dot) * 360 / 2.5  # Convert from wedge to cylinder
    t = np.array(t)
    df = pd.DataFrame({"Time": t, "v_out": v_out})
    # Write to file
    df.to_csv(case_path + "v_out.csv", index=False)
    file.close()


def read_log_flowrate(case_path, filename):
    """Reads flowrate postProcess output from OpenFOAM
    ,creates an outlet flowrate DataFrame and writes the DataFrame
    into a v_out.csv file in the case folder
    
    This implementation reads directly the text output created after
    using postProcess flowRatePatch ... > filename.log    
    
    Note: because of an obnoxious OpenFOAM choice of design, 
    this is providing mass flow rates instead of volumetric flowrates
    for overBuoyantPimpleDyMFoam.

    """

    file = open(case_path + filename, "r")
    a = file.readlines()

    t = []
    V_dot = [0]  # We assume that the outlet velocity at t=0 is not processed

    for i in a:
        line = i.split()
        # Extract area

        try:
            if "area" in line:
                A = float(line[3])
            # Extract Time
            if line[0] == "Time":
                t.append(float(line[2]))
            # if line[0] == "sum(outlet)":
            if (line[1] == "of") and (line[2] == "phi"):
                V_dot.append(float(line[4]))
        except:
            pass  # Empty line exception

    print("Length of t:", len(t))
    print("Length of V_dot:", len(V_dot))

    # Create numpy arrays
    v_out = np.array(V_dot) * 360 / 2.5  # Convert from wedge to cylinder
    velocity = np.array(V_dot) / A
    t = np.array(t)
    df = pd.DataFrame({"Time": t, "v_out": v_out, "velocity": velocity})

    # Write to file
    if filename == "inletFlowRate.log":
        df.to_csv(case_path + "v_in.csv", index=False)
    else:
        df.to_csv(case_path + "v_out.csv", index=False)

    file.close()


def read_volFlowRate(case_path, filename):
    """Reads volumetric flowrate postProcess output from OpenFOAM
    ,creates an outlet volumetric flow rate DataFrame and writes the DataFrame
    into a v_out.csv file in the case folder
    
    This implementation reads directly the text output created after
    using postProcess flowRatePatch ... > filename.log    """

    file = open(case_path + filename, "r")
    a = file.readlines()

    t = []
    V_dot = []  # We assume that the outlet velocity at t=0 is not processed

    for i in a:
        line = i.split()
        # Extract area

        try:
            if "area" in line:
                A = float(line[3])
            # Extract Time
            if line[0] == "Time":
                t.append(float(line[2]))
            if line[0] == "areaNormalIntegrate(outlet)":
                V_dot.append(float(line[4].replace("(", "")))
        except:
            pass  # Empty line exception

    # Create numpy arrays
    v_out = np.array(V_dot) * 360 / 2.5  # Convert from wedge to cylinder
    t = np.array(t)
    df = pd.DataFrame({"Time": t, "v_out": v_out})
    # Write to file
    df.to_csv(case_path + "v_out.csv", index=False)
    file.close()
