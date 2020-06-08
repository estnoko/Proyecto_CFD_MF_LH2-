""" Foampost: postprocessing class """
import pandas as pd


class FoamPost:
    """ Class for postProcessing OpenFOAM results """

    results_path: None
    case_dir: None
    df_matlab = None
    df_cfd = None

    def __init__(self, results_path, case_dir):
        """FoamPost class constructor
        
        Parameters:
            results_path(string): path of the dropbox
            folder where the results are stored

            example: /Dropbox/weathering/results/vapour/
            
            case_dir: model and directory path. For example,
            LF_30_coarse_32p/
        
        Returns:
            FoamPost class
            """

        self.results_path = results_path
        self.case_dir = case_dir
        # Source MATLAB results
        self.df_matlab = self.source_one_d()
        self.df_cfd = self.source_cfd()
        # Source CFD_results

    # Source utilities
    def source_one_d(self):
        """Source one_D model results """
        try:
            df_matlab = pd.read_csv(
                self.results_path + "one_D/" + self.case_dir + "/results.csv"
            )
            print("Matlab results sourced succesfully")
            return df_matlab
        except (FileNotFoundError):
            print("Matlab results doesn't exist on\n")
            print(self.results_path + "one_D/" + self.case_dir + "/results.csv")
            return None

    def source_cfd(self):
        """ Source CFD model results """
        try:
            df_cfd = pd.read_csv(
                self.results_path + "CFD/" + self.case_dir + "/BOG.csv"
            )
            print("CFD results sourced succesfully")

            try:
                q_vl_time = pd.read_csv(
                    self.results_path + "CFD/" + self.case_dir + "/" + "Q_VL.csv"
                )
                df_cfd = df_cfd.merge(right=q_vl_time, how="left", on="Time")
                print("Q_VL data loaded succesfully")
            except (FileNotFoundError):
                print("Q_VL.csv not found on case dir")

            return df_cfd
        except (FileNotFoundError):
            print("CFD results doesn't exist on\n")
            print(self.results_path + "CFD/" + self.case_dir + "/BOG.csv")
            return None
