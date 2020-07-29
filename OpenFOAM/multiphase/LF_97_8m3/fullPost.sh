#!/bin/sh
# All postprocessing steps for multiphase simulations
# Create v_out .csv files
postProc_singlephase
# Create T_BOG and temperature across the valve
postProcess -func singleGraph
# Merge temperatures
merge_Txy
# Create BOG final data structure
create_BOG
