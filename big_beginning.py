"""
TTD - Big Beginning
De e0 a m* > 0 : test numerique de G^n(e0) -> x*
Auteur : Dany Tshiseleka Thoka
Statut : RESULTAT NUMERIQUE. Big Beginning physique = CONJECTURE.
G = RI o RO o RC, ordre fige. Ne pas inverser.
"""
import numpy as np
import math
import os
import matplotlib.pyplot as plt

# --- Parametres du manuscrit ---
gamma = 0.5
kC = kO = kI = 0.1
cE = 0.1
cT = 0.2
cM = 0.0

# --- Operateurs ---
def RC(x):
    e, t, m = x
    return np.array([gamma*e + kC*math.tanh(m) + cE, t, m], dtype=float)

def RO(x):
    e, t, m = x
    return np.array([e, gamma*t + kO*math.log(1+e**2) + cT, m], dtype=float)

def RI(x):
    e, t, m = x
    return np.array([e, t, gamma*m + kI*t/(1+t) + cM], dtype=float)

def G(x):
    return RI(RO(RC(x)))

# Ablations pour test d'irreductibilite
def G_noRC(x): return RI(RO(x))
def G_noRO(x): return RI(RC(x))
def G_noRI(x): return RO(RC(x))

def iterate(func, x0, n=60):
    traj = [np.array(x0, dtype=float)]
    for _ in range(n):
        traj.append(func(traj[-1]))
    return np.array(traj)

def trio_complet(x):
    # CORRECTION : il faut les 3 > 0, pas juste m* > 0
    return bool(x[0] > 0 and x[1] > 0 and x[2] > 0)

if __name__ == "__main__":
    e0 = np.array([0., 0., 0.])
    cases = [
        ("G complet", G),
        ("Sans RC", G_noRC),
        ("Sans RO", G_noRO),
        ("Sans RI", G_noRI),
    ]
    print("=== TTD - Big Beginning ===")
    print(f"e0 = {e0}, gamma={gamma}, kappa={kC}, cE={cE}, cT={cT}, cM={cM}\n")
    for name, func in cases:
        traj = iterate(func, e0, 60)
        x_star = traj[-1]
        residu = np.linalg.norm(func(x_star) - x_star)
        complet = trio_complet(x_star)
        print(f"{name:12} -> x* = {np.round(x_star, 5)} |G(x*)-x*| = {residu:.6f} | Trio complet ? {complet} | m* > 0 ? {x_star[2] > 0}")

    # Graphique
    os.makedirs("results", exist_ok=True)
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.5))
    labels = ["e (energie)", "t (temps)", "m (matiere)"]
    styles = ["-", "--", ":", "-."]
    for ax, idx, label in zip(axes, [0, 1, 2], labels):
        for (name, func), style in zip(cases, styles):
            traj = iterate(func, e0, 60)
            ax.plot(traj[:, idx], style, label=name)
        ax.set_title(label)
        ax.set_xlabel("iteration n")
        ax.grid(True, alpha=0.3)
    axes[0].legend(fontsize=8)
    plt.tight_layout()
    plt.savefig("results/big_beginning_sim.png", dpi=150)
    print("\nGraphique sauvegarde : results/big_beginning_sim.png")