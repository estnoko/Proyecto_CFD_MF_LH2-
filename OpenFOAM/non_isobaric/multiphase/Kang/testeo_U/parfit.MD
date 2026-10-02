/create_agent
* Fit U_L, U_b and U_roof to minimise the sum of squares 
- Objective function with multiple objectives:

J = w1 * J_P + w2 * J_Tv + w3 * J_Tl
- Where each J is the normalised mean squared error between y_mod and y_exp.
- Try w1 = 0.4, w2 = 0.3, w3 = 0.3.

