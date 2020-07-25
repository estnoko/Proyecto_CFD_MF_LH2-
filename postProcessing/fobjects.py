# function object postprocessing utilities
import pandas as pd
import os


def concat_of_fobjs(case_path, fobj_name, skiprows=3):
    "Concatenate results produced by OpenFOAM function objects"
    prefix = case_path + "/postProcessing/" + fobj_name
    dirnames = os.listdir(prefix)
    suffix = "/" + os.listdir(prefix + "/" + dirnames[0])[0]

    # Import the function objects output of the first time written
    df = pd.read_csv(prefix + "/" + dirnames[0] + suffix, sep="\t", skiprows=skiprows)
    # If there is more than one time written, concatenate all [time, value] outputs
    if len(dirnames) > 1:
        for name in dirnames[1:]:
            filenames = os.listdir(prefix + "/" + name)
            for filename in filenames:
                # Concatenate
                df = pd.concat(
                    [
                        df,
                        pd.read_csv(
                            prefix + "/" + name + "/" + filename,
                            sep="\t",
                            skiprows=skiprows,
                        ),
                    ]
                )
    # Data cleaning
    df.columns = ["Time", fobj_name]
    # Remove time duplicates
    df.drop_duplicates(subset="Time", inplace=True)
    # Sort values
    df.sort_values(by="Time", inplace=True)
    # Return matrix
    return df
