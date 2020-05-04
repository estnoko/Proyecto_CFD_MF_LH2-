""" Creates analytical solutions """
# Append analytical_solutions path
import sys
import os
import pandas as pd

sys.path.append("D:/Dropbox/weathering/CryoFoam")

from analytical_solutions import create_small, cryogens_init, Tv_plot


def analytical_Tvz(tank=None, cryogen=None, dest=""):
    """ Calculates analytical vapour temperature profile
    for the evaporation of a pure cryogen in a
    storage tank under isobaric conditions. The temperature
    profile corresponds to the pseudo-steady state.
    
    Parameters:
        tank(Tank): Tank object, default small 8m^3 tank

        cryogen(Cryogen): Cryogenic fluid object following the
        convention of the Cryogen class. If no cryogen is provided,
        methane is assumed.

        dest(string): Name of the destination folder where the
        temperature profile will be saved

    Output:
        .csv file with three columns: indexes, vapour height (z)
        and vapour temperature profiles (Tv)
    """

    if tank is None:
        tank = create_small(LF=0.97)  # Create small tank
        tank.roof_BC = "Neumann"

    if cryogen is None:
        cryogen = cryogens_init.methane_init()  # Create methane object

    tank.cryogen = cryogen

    # Obtain the analytical temperature profile
    [z_an, vap_temp] = Tv_plot(tank)
    # Creates a pandas dataframe and save to destination
    df = pd.DataFrame({"z": z_an, "Tv": vap_temp})
    # Create destination folder if it doesn't exist
    if not os.path.isdir(dest):
        os.mkdir(dest)

    df.to_csv(dest + "Tv.csv")
