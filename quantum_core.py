import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
from qiskit_aer.noise import depolarizing_error

# =========================================
# SINGLE EPR DETECTION
# =========================================

def single_epr_detection_circuit(p, basis='Z'):

    qc = QuantumCircuit(3, 3)

    # Logical state
    if basis == 'X':
        qc.h(0)

    # Create EPR pair
    qc.h(1)
    qc.cx(1, 2)

    # EPR channel noise
    if p > 0:
        err = depolarizing_error(p, 1).to_instruction()
        qc.append(err, [1])

    # Encoding
    qc.cx(0, 1)

    # Logical channel noise
    if p > 0:
        err = depolarizing_error(p, 1).to_instruction()
        qc.append(err, [0])

    # Decoding
    qc.cx(0, 2)

    # Return to Z basis
    if basis == 'X':
        qc.h(0)

    qc.measure([0,1,2],[0,1,2])

    return qc


# =========================================
# DUAL EPR DETECTION (FIXED ARCHITECTURE)
# =========================================

def dual_epr_detection_circuit(p, basis='Z'):

    qc = QuantumCircuit(5,5)

    # Logical state
    if basis == 'X':
        qc.h(0)

    # Create EPR pairs
    qc.h(1)
    qc.cx(1,2)

    qc.h(3)
    qc.cx(3,4)

    # EPR noise
    if p > 0:
        err = depolarizing_error(p,1).to_instruction()
        qc.append(err,[1])
        qc.append(err,[3])

    # =========================
    # ENCODING (Alice)
    # =========================

    qc.cx(0,1)

    qc.h(0)

    qc.cx(0,3)

    qc.h(0)

    # =========================
    # CHANNEL NOISE
    # =========================

    if p > 0:
        err = depolarizing_error(p,1).to_instruction()
        qc.append(err,[0])

    # =========================
    # DECODING (Bob)
    # =========================

    qc.h(0)

    qc.cx(0,4)

    qc.h(0)

    qc.cx(0,2)

    # Return to Z
    if basis == 'X':
        qc.h(0)

    qc.measure(range(5), range(5))

    return qc


# =========================================
# METRICS
# =========================================

def compute_metrics(counts, mode):

    total = sum(counts.values())

    if total == 0:
        return 0.5,0.0,0.0

    success_shots = 0
    correct_shots = 0

    k = 1
    n = 2 if mode=="single" else 3

    for bitstring,count in counts.items():

        bits = bitstring[::-1]

        if mode=="single":

            data = bits[0]
            sA = bits[1]
            sB = bits[2]

            syndrome_pass = (sA==sB)

        else:

            data = bits[0]

            sA1,sB1 = bits[1],bits[2]
            sA2,sB2 = bits[3],bits[4]

            syndrome_pass = \
                (sA1==sB1) and \
                (sA2==sB2)

        if syndrome_pass:

            success_shots += count

            if data=='0':
                correct_shots += count


    if success_shots==0:
        return 0.5,0.0,0.0

    ps = correct_shots / success_shots
    p_keep = success_shots / total

    qber = 1 - ps
    yield_val = (k/n)*p_keep
    goodput = yield_val*(1-qber)

    return qber,yield_val,goodput


# =========================================
# SIMULATION ENGINE
# =========================================

def run_simulation(circuit_func,p,mode):

    simulator = AerSimulator()

    # Z basis
    qc_Z = circuit_func(p,'Z')
    tqc_Z = transpile(qc_Z, simulator,
                      optimization_level=0)

    result_Z = simulator.run(
        tqc_Z,
        shots=2048
    ).result()

    counts_Z = result_Z.get_counts()

    # X basis
    qc_X = circuit_func(p,'X')
    tqc_X = transpile(qc_X, simulator,
                      optimization_level=0)

    result_X = simulator.run(
        tqc_X,
        shots=2048
    ).result()

    counts_X = result_X.get_counts()

    # Merge counts
    counts={}

    for c in [counts_Z,counts_X]:
        for k,v in c.items():
            counts[k]=counts.get(k,0)+v

    qber,y,g = compute_metrics(
        counts,
        mode
    )

    return qber,y,g,counts
