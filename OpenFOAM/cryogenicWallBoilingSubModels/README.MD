## 11/04/2021

cryogenicWallBoilingSubModels

This folder contains wall boiling submodels suitable
for cryogenic liquid to extend reactingTwoPhaseEulerFoam
capabilities. In particular, the selected sub-models
have been validated against experimental data for the evaporation
of liquid nitrogen. These submodels have been tested in OpenFOAM-v2006.

To include the wall boiling submodels,

1. Go to $FOAM_DIR/src/phaseSystemModels/reactingEulerFoam/derivedFvPatchFields
2. Copy the folders containing the subModels in their corresponding subfolder.
3. Modify Make/files and include the following lines:

```C++
wallBoilingSubModels/nucleationSiteModels/PowerLaw/PowerLaw.C
wallBoilingSubModels/nucleationSiteModels/Kirichenko/Kirichenko.C
wallBoilingSubModels/departureDiameterModels/KimKim/KimKim.C
wallBoilingSubModels/departureFrequencyModels/McFadden/McFadden.C
```

4. Input wmake to compile the new wallBoiling submodels.

5. Now the models and coefficients are run-time selectable.
