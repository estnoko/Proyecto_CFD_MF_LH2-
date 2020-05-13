""" Python script """
import sys
import os

# Source CRYODIR
sys.path.append(os.environ["CRYODIR"])
# Import BOG functionality
from postProcessing import create_bog

# Call function
# Copy and edit script to include non-default arguments
create_bog()
