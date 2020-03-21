import matplotlib.pyplot as plt
def plot_valid_vout(t,v_out, v_analytical, case_name = 'Numerical'):
    plt.plot(t,v_out)
    plt.xlim([0,max(t)])
    # plt.ylim([0,2*v_analytical])
    plt.ylabel('$v_{out}$ / $ms^{-1}$')
    plt.xlabel('t / s')
    plt.hlines(y = v_analytical, xmin = 0, xmax = max(t), linestyles='--')
    plt.legend([case_name,'Analytical'],loc='lower right')
    plt.title(case_name)
    plt.show()