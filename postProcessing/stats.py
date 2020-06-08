import numpy as np


def aad_md(x_1, y_1, x_2, y_2):
    """ Compute average absolute deviation (AAD)
    and maximum deviation (MD) between
    two dependent variables y1(x1), y2(x2), using
    linear interpolation.
    
    y1 is the base for comparison and the percentages
    use y1.mean() as the denominator
    
    """
    # Interpolate y2 on x1 values
    y2_interp = np.interp(x_1, x_2, y_2)
    # Calculate AAD
    aa_dev = 100 * np.mean(np.sqrt(np.power(y2_interp - y_1, 2))) / y_1.mean()
    m_dev = 100 * np.max(np.sqrt(np.power(y2_interp - y_1, 2))) / y_1.mean()
    return aa_dev, m_dev
