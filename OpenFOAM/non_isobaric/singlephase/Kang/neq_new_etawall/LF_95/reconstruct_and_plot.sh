#!/bin/bash
time=$1
if [ -z "$time" ]; then
    echo "Usage: ./reconstruct_and_plot.sh <time>"
    exit 1
fi

echo "Reconstructing time $time..."
reconstructPar -time $time

echo "Generating cell centres for time $time..."
postProcess -func writeCellCentres -time $time >/dev/null 2>&1

echo "Running plotting script..."
python3 plot_comparison_coarse.py

echo "Done!"
