import matplotlib.pyplot as plt


def plot_valid_vout(
    t, v_out, v_analytical, case_name="Numerical", flowrate="volumetric"
):
    plt.plot(t, v_out, linewidth=2)
    plt.xlim([0, max(t)])
    # plt.ylim([0,2*v_analytical])
    if flowrate == "volumetric":
        plt.ylabel("$v_{out}$ / $ms^{-1}$", size=12)
    else:
        plt.ylabel("$\dot{m} / A$ / kg $m^{-2}s$", size=12)

    plt.xlabel("Time / s", size=12)
    plt.hlines(y=v_analytical, xmin=0, xmax=max(t), linestyles="--")
    plt.legend(["CFD", "Analytical"], loc="lower right", fontsize=12)
    plt.title(case_name, size=14)

    # Format ticks
    ax = plt.axes()
    ax.xaxis.set_major_locator(plt.MaxNLocator(4))
    plt.show()
