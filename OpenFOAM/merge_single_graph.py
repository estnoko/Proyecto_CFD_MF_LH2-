""" merge single graph """
import shutil
import os


def merge_single_graph(filename="line_T.xy"):
    """Move and rename output files from
    postProcessing -func singleGraph """

    # This function needs to be run
    # from the case directory where the outputs of
    # postProcessing -func singleGraph are stored
    postproc_path = "postProcessing/singleGraph/"
    line_dirnames = os.listdir(postproc_path)
    root_dir = os.getcwd().split("/")[-1]
    try:
        os.mkdir(root_dir)
    except (FileExistsError):
        pass

    for i in line_dirnames:
        print(i)
        src = postproc_path + i + "/" + filename
        dest = "T" + i + ".csv"
        shutil.copy(src, root_dir + "/" + dest)
    print("success")


merge_single_graph()
