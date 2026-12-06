import numpy as np, math

gamma=0.5; kC=kO=kI=0.1; cE=0.1; cT=0.2; cM=0.0

def RC(x):
    e,t,m = x
    return np.array([gamma*e + kC*math.tanh(m)+cE, t, m])
def RO(x):
    e,t,m = x
    return np.array([e, gamma*t + kO*math.log(1+e**2)+cT, m])
def RI(x):
    e,t,m = x
    return np.array([e, t, gamma*m + kI*t/(1+t)+cM])

def G(x): return RI(RO(RC(x)))

# Test Big Beginning : partir du vide e0
e0 = np.array([0.,0.,0.])
x = e0
for n in range(60):
    x = G(x)
print("x* =", x)  # doit donner (0.21159, 0.40876, 0.05803)
print("m* > 0 ?", x[2] > 0)

# Ablation : enlever un opérateur à la fois
def G_noRC(x): return RI(RO(x))
def G_noRO(x): return RI(RC(x))
def G_noRI(x): return RO(RC(x))
for name, f in [("Sans RC",G_noRC),("Sans RO",G_noRO),("Sans RI",G_noRI)]:
    x = e0
    for _ in range(60): x = f(x)
    print(name, x)