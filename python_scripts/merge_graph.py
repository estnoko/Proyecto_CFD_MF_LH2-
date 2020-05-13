""" Python script """
import sys
import os

# Source CRYODIR
sys.path.append(os.environ["CRYODIR"])
# Import BOG functionality
# Import functionality
from postProcessing import merge_single_graph

# Call function
# Copy and edit script to include non-default arguments
merge_single_graph()
