import matplotlib.pyplot as plt
def plot_valid_vout(t,v_out, v_analytical, case_name = 'Numerical', flowrate = "volumetric"):
    plt.plot(t,v_out)
    plt.xlim([0,max(t)])
    # plt.ylim([0,2*v_analytical])
    if flowrate == "volumetric":
        plt.ylabel('$v_{out}$ / $ms^{-1}$')
    else:
        plt.ylabel('$\dot{m} / A$ / kg $m^{-2}s$')

    plt.xlabel('t / s')
    plt.hlines(y = v_analytical, xmin = 0, xmax = max(t), linestyles='--')
    plt.legend([case_name,'Analytical'],loc='lower right')
    plt.title(case_name)
    plt.show()