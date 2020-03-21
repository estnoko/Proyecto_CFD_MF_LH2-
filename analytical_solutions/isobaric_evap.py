""" isobaric_evap.py is an API to build analytical solutions
for the evaporation of a pure cryogen in a vertical cylindrical
storage tank"""

import sys
import numpy as np
import matplotlib.pyplot as plt
import copy

from tank import Tank
from cryogen import Cryogen
from solutions import *
from numerical import *
