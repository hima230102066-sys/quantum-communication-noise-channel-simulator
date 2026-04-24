import numpy as np
import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import os

from quantum_core import (
    run_simulation,
    single_epr_detection_circuit,
    dual_epr_detection_circuit
)

OUTPUT_DIR="output_graphs"
os.makedirs(OUTPUT_DIR,exist_ok=True)


def generate_all_plots():

    p_values=np.linspace(0,0.5,15)

    q_s,q_d=[],[]
    y_s,y_d=[],[]
    g_s,g_d=[],[]

    for p in p_values:

        q1,y1,g1,_=run_simulation(
            single_epr_detection_circuit,
            p,"single"
        )

        q2,y2,g2,_=run_simulation(
            dual_epr_detection_circuit,
            p,"dual"
        )

        q_s.append(q1)
        q_d.append(q2)

        y_s.append(y1)
        y_d.append(y2)

        g_s.append(g1)
        g_d.append(g2)

    fig,ax=plt.subplots(
        5,1,
        figsize=(10,22)
    )

    # QBER
    ax[0].plot(p_values,q_s,'o-',label="Single")
    ax[0].plot(p_values,q_d,'s-',label="Dual")
    ax[0].set_title("QBER")
    ax[0].legend()
    ax[0].grid(True)

    # Yield
    ax[1].plot(p_values,y_s,'o-')
    ax[1].plot(p_values,y_d,'s-')
    ax[1].set_title("Yield")
    ax[1].grid(True)

    # Goodput
    ax[2].plot(p_values,g_s,'o-')
    ax[2].plot(p_values,g_d,'s-')
    ax[2].set_title("Goodput")
    ax[2].grid(True)

    # Detection Rate
    ax[3].plot(p_values,
               np.array(y_s)*2,'o-')

    ax[3].plot(p_values,
               np.array(y_d)*3,'s-')

    ax[3].set_title("Detection Rate")
    ax[3].grid(True)

    # Gain
    gain=np.array(g_d)-np.array(g_s)

    ax[4].plot(p_values,gain,'o-')
    ax[4].set_title("Efficiency Gain")
    ax[4].grid(True)

    plt.tight_layout()

    file_path=os.path.join(
        OUTPUT_DIR,
        "full_quantum_analysis.png"
    )

    fig.savefig(
        file_path,
        dpi=300,
        bbox_inches="tight"
    )

    return fig,file_path
