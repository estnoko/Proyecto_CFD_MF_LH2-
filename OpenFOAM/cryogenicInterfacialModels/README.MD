## 12/04/2021

cryogenicInterfacialModels

This folder contains interfacial heat transfer submodels suitable
for cryogenic liquid to extend reactingTwoPhaseEulerFoam
capabilities. These submodels have been tested in OpenFOAM-v2006.

To include the wall boiling submodels,

1. Go to $FOAM_DIR/src/phaseSystemModels/reactingEulerFoam/interfacialModels
2. Copy the folders containing the subModels in their corresponding subfolder.
3. Modify Make/files and include the following lines:

```C++
heatTransferModels/Wolfert/Wolfert.C
```

4. Input wmake to compile the new interfacialModels submodels.

5. Now the models and coefficients are run-time selectable.
