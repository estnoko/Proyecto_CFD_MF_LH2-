"""
Evaporation test
Documentation on OpenFOAM extended guide
https://www.openfoam.com/documentation/guides/latest/api/classFoam_1_1ThermalPhaseChangePhaseSystem.html#a70ec2e82a8e77d7a0d9e0de2313dcd9a

Pre-requisites:

1. Run paraview on the case folder
2. Select wDmdt, iDmdt, wMDotL
3. Select internalMesh
4. Apply filter integrate variables. Select cell values.
5. Apply plot data over time
6. Save data as .csv. Select 6 dp precision. Don't write each time-step, as this
   is generated automatically

and produce the file evap_data0.csv
in the case directory.

Usage:
"""

# Append cryo-foam to import analytical solutions
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


def multiphase_dmdt(pv_filename, bl_an=None, title=None):
    """
    inputs:
        
        pv_filename: filename and path of the
        file which will be postprocessed

        bl_an(float): analytical evaporation
        rate / kg s^-1

        title(string): plot title
    
    returns:
        dmdt(float array): multiphase
        evaporation rate in kg/h

    """

    df = pd.read_csv(pv_filename)
    fig, axes = plt.subplots()

    # Extract time
    time = df["Time"].values

    # Calculate mass transfer rates and reconstruct the cylinder
    # from the wedge multiplying by 360/2.5, as 2.5 is the wedge angle

    # Interfacial mass transfer rate
    idmdt = df["avg(iDmdt.gasAndLiquid)"].values * 360 / 2.5 * 3600
    # Wall mass transfer rate
    wdmdt = df["avg(wDmdt.gasAndLiquid)"].values * 360 / 2.5 * 3600
    # Wall heat transfer rate
    wall_heat = df["avg(wMDotL.gasAndLiquid)"].values * 360 / 2.5 * 3600

    # dmdt calculated using paraview

    dmdt = idmdt + wdmdt

    axes.plot(time, dmdt, color="dodgerblue", label="dmdt: total")
    axes.plot(time, wdmdt, color="dodgerblue", linestyle="--", label="wdmdt: wall")
    axes.plot(time, idmdt, color="dodgerblue", linestyle="-.", label="idmdt: interface")

    # If provided include analytical evaporation rate
    # Analytical evaporation rate
    if bl_an is not None:
        bl_an = bl_an * 3600
        plt.hlines(bl_an, time[0], time[-1], linestyle="--", label="analytical")

    plt.xlabel("Time / s")
    plt.ylabel("Evaporation rate / kg h$^{-1}$")
    plt.xlim(time[0], time[-1])
    # axes.yaxis.set_major_formatter(plt.FormatStrFormatter("%.2E"))
    axes.legend()
    print(
        "Wall heat ingress over mass flow rate = %.3f J/kg" % np.mean(wall_heat / wdmdt)
    )

    if title is None:
        plt.title("Evaporation rate test for multiphase simulations")
    else:
        plt.title(title)
    # If necessary, save appropriate formatter
    # ax.yaxis.set_major_formatter(plt.FormatStrFormatter("%.1E"))
    plt.savefig("idmdt.png", dpi=300, bbox_inches="tight")
    return dmdt
