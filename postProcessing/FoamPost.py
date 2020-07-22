""" Foampost: postprocessing class """
import pandas as pd


class FoamPost:
    """ Class for postProcessing OpenFOAM results """

    cfd_path: None
    matlab_path: None
    df_matlab = None
    df_cfd = None

    def __init__(self, cfd_path, matlab_path):
        """FoamPost class constructor
        
        Parameters:
            cfd_path(string): path of the dropbox
            folder where the OpenFOAM case results are stored

            example: /Dropbox/weathering/results/vapour/CFD/LF_30_coarse_32p

            matlab_path(string): path of the dropbox
            folder where the matlab results, results.csv, are stored

            example: /Dropbox/weathering/results/vapour/one_D/LF_30_coarse_32p
        
        Returns:
            FoamPost class
            """

        self.matlab_path = matlab_path
        self.cfd_path = cfd_path
        # Source MATLAB results
        self.df_matlab = self.source_one_d()
        self.df_cfd = self.source_cfd()
        # Source CFD_results

    # Source utilities
    def source_one_d(self):
        """Source one_D model results """
        try:
            df_matlab = pd.read_csv(self.matlab_path + "/results.csv")
            print("Matlab results sourced succesfully")
            return df_matlab
        except (FileNotFoundError):
            print("Matlab results doesn't exist on\n")
            print(self.matlab_path + "/results.csv")
            return None

    def source_cfd(self):
        """ Source CFD model results """
        try:
            df_cfd = pd.read_csv(self.cfd_path + "/BOG.csv")
            print("CFD results sourced succesfully")

            try:
                q_vl_time = pd.read_csv(self.cfd_path + "/Q_VL.csv")
                df_cfd = df_cfd.merge(right=q_vl_time, how="left", on="Time")
                print("Q_VL data loaded succesfully")
            except (FileNotFoundError):
                print("Q_VL.csv not found on case dir")

            return df_cfd
        except (FileNotFoundError):
            print("CFD results doesn't exist on\n")
            print(self.cfd_path + "/BOG.csv")
            return None

