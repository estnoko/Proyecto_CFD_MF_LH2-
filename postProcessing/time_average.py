import numpy as np
def time_average(t, x, periods, t_start = 0):    
    """ Apply a smoothing average of the variable x(t) using a
    specified number of periods since a  predetermined start time
    
    Inputs:
    t: time vector
    x: variable, such as velocity
    periods: number of periods where the variable will be averaged
    t_start: initial time to perform the averaging
    
    Outputs:
    t_filtered: np.array with the time-stamps corresponding to the time averaged
    x_filtered: time averaged variable
    
    The length of the filtered times and variables will be lower than the length
    of the original trend
    """
    
    idx = np.where(t==t_start)[0] # Find the index
    x_filtered = []
    t_filtered = []
    
    for i in range(idx[0], len(t), periods):
        t_filtered.append(t[i])
        x_filtered.append(np.mean(x[i:i+periods]))
        
    t_filtered = np.array(t_filtered)
    x_filtered = np.array(x_filtered)

    return t_filtered,x_filtered