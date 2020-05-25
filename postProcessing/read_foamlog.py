#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sat Dec  7 18:04:45 2019

@author: felipe

Utilities to read various openfoam postProcessing logs

"""
import pandas as pd
import numpy as np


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


def read_grad_temp(case_path, filename):
    """Reads average temperature gradient from
    filename log outputs with gradT
    see OpenFOAM>scripts>create_qvl for the full
    syntax. 
    
    parameters:
        case_path(string): path of the case, normally
        "" as the script should be run from the case
        directory so the *.log files are in the root
        directory.

        filename: output of postProcess -func \
            "patchAverage(name,grad(T)) > \
                filename.log

    returns:

    df: pandas Dataframe with the the vapour to liquid heat
    transfer rate (Q_VL) and the heat flux (q_VL) at
    the vapour-liquid interface.
    """

    file = open(case_path + filename, "r")
    a = file.readlines()

    t = []
    temp_grad_av = []  # We assume that the outlet velocity at t=0 is not processed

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
            if "grad(T)" in line and "=" in line:
                grad_y = line[5]
                temp_grad_av.append(float(grad_y))
        except:
            pass  # Empty line exception

    # Create numpy arrays
    temp_grad_av = np.array(temp_grad_av)
    # Define and read properties necessary to calculate k_V
    props = ["Cp", "mu", "Pr"]
    dict_path = "constant/thermophysicalProperties"
    tphys = read_ofdict(case_path, dict_path, props)
    k_vapour = tphys["mu"] * tphys["Cp"] / tphys["Pr"]
    # Calculate heat flux
    q_VL = k_vapour * temp_grad_av
    # Calculate Q_VL
    Q_VL = q_VL * A * 360 / 2.5  # Convert from wedge to cylinder

    df = pd.DataFrame({"Time": t, "Q_VL": Q_VL, "q_VL": q_VL})
    file.close()
    return df


def write_QVL(case_path, qvl_fnames):
    """ Merge vapour to liquid heat transfer rate
    on all the vapour-liquid interface patches
    and writes a Q_VL.csv file with the resuts
    
    parameters:
    
        case_path(string): "" normally, case directory path
        where the logs are.

        qvl_fnames([string]): names of the gradT logs across
        all interfacial patches.
    
    returns:
        None, but write Q_VL.csv!
    """

    qvl_df = read_grad_temp(case_path, qvl_fnames[0])

    for qvl_file in qvl_fnames[1:]:
        qvl_next = read_grad_temp(case_path, qvl_file)
        qvl_df["q_VL"] = qvl_df["q_VL"] + qvl_next["q_VL"]
        qvl_df["Q_VL"] = qvl_df["Q_VL"] + qvl_next["Q_VL"]

    print(qvl_df)
    qvl_df.to_csv(case_path + "Q_VL.csv", index=False)


def read_ofdict(case_path, dict_path, props):
    """ Read a numerical property from an OpenFOAM
    directory and returns a python dictionary
    with the properties and their values """
    file = open(case_path + dict_path, "r")
    # Read all lines of the OpenFOAM dict
    of_dict = file.readlines()
    py_dict = {}

    for line in of_dict:
        line_arr = line.split()

        for prop in props:
            if prop in line_arr:
                py_dict[prop] = float(line_arr[1].replace(";", ""))
    return py_dict
