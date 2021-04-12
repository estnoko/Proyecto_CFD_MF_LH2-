Attempt to reproduce Zhang et al (2015) paper on
Physics Procedia. I am using a different departure
diameter model, as they are using an empirical correlation

D_d(mm) = 0.007 * Ja^2 - 0.024 * Ja + 0.92 for low heat fluxes 

That yields d_min = 0.92mm. However, smaller LN2 bubble have been
observed by Kirichenko, so I preffered to used Kim & Kim correlation
setting a minimum D_d(mm) = 0.3mm

The Kirichenko Wall Boling model with n = 625e-16, m = 3 is used, although
if we are strict to Kirichenko observations, n should be 6.25e-6. 
