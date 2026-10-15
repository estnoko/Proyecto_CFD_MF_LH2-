Objective:
- The current model allows for calculation of the wall heat partitioning, eta_w. This is well developed in Miguel branch, see the latest commit of ~/miguel_pdl/cryo-foam, Seo_multiphase branch. Perform git pull if necessary.
- With the calculated eta, setup a single phase simulation for the same tank simulated in this directory. The objective is to compare liquid T profile, vapour T profile, evaporation and pressurisation rates. Ensure the initial conditions are the same in both models. Create all the .py files necessary for the comparison.
- A second stage is to compare against a 1-D model, this wont be done straight away but soon, ensure the python functions allow to add new trends with the 1-D models.
- Monitor and give updates, start with the current 60 s of simulation but in the future we will simulate at least 600 s.

