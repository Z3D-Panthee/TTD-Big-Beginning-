import math, io, base64
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from flask import Flask, render_template_string

app = Flask(__name__)

# --- Parametres TTD ---
gamma = 0.5
kC = kO = kI = 0.1
cE = 0.1
cT = 0.2
cM = 0.0

def RC(x):
    e,t,m = x
    return np.array([gamma*e + kC*math.tanh(m) + cE, t, m], float)
def RO(x):
    e,t,m = x
    return np.array([e, gamma*t + kO*math.log(1+e**2) + cT, m], float)
def RI(x):
    e,t,m = x
    return np.array([e, t, gamma*m + kI*t/(1+t) + cM], float)
def G(x): return RI(RO(RC(x)))
def G_noRC(x): return RI(RO(x))
def G_noRO(x): return RI(RC(x))
def G_noRI(x): return RO(RC(x))

def iterate(func, x0, n=60):
    traj=[np.array(x0,float)]
    for _ in range(n):
        traj.append(func(traj[-1]))
    return np.array(traj)

HTML = """
<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>TTD - Big Beginning</title>
<style>
body{background:#0B1D3A;color:#fff;font-family:system-ui;padding:20px;max-width:900px;margin:auto}
h1{color:#D4A017} .card{background:#13294B;padding:16px;border-radius:12px;margin:12px 0}
table{width:100%;border-collapse:collapse} td,th{padding:8px;border-bottom:1px solid #333;text-align:left}
img{width:100%;border-radius:12px} .ok{color:#27AE60;font-weight:bold} .non{color:#E74C3C;font-weight:bold}
small{color:#aaa}
.btn{display:inline-block;background:#D4A017;color:#0B1D3A;padding:12px 20px;border-radius:10px;font-weight:bold;text-decoration:none;margin:6px 0}
</style></head><body>
<h1>TTD — Big Beginning</h1>
<p>De e<sub>0</sub> à m* > 0 : G = RI ∘ RO ∘ RC</p>
<div class="card"><h3>Resultats live sur Render</h3>
<table><tr><th>Cas</th><th>x* = (e*, t*, m*)</th><th>Trio complet ?</th></tr>
{% for r in results %}<tr><td>{{r[0]}}</td><td>{{r[1]}}</td><td class="{{r[3]}}">{{r[2]}}</td></tr>{% endfor %}
</table><p><small>Parametres : gamma=0.5, kappa=0.1, cE=0.1, cT=0.2, cM=0, e0=(0,0,0)</small></p>
</div>
<div class="card"><img src="data:image/png;base64,{{img}}"></div>
<div class="card"><p><b>Lecture :</b> G complet donne un trio (e*>0, t*>0, m*>0). Sans RI : m*=0. Sans RO : t*=0, m*=0. Sans RC : e*=0.</p>
<p><small>Resultat numerique — Big Beginning physique = CONJECTURE. TTD-Big-Beginning / Dany Tshiseleka Thoka</small></p></div>
<div class="card"><h3>🛡️ Sentinel OS V10 — Camera reelle</h3>
<p>Le meme cycle G, mais avec ta vraie camera. RC = camera, RO = horodatage, RI = journal inviolable.</p>
<a class="btn" href="https://sentinel-os-v10.onrender.com" target="_blank">▶️ Ouvrir Sentinel OS V10 — Camera</a>
<p><small>Si le lien ne s'ouvre pas, verifie que le service sentinel-os-v10 est en Live sur Render.</small></p>
</div>
</body></html>
"""

@app.route("/")
def index():
    e0=np.array([0.,0.,0.])
    cases=[("G complet",G),("Sans RC",G_noRC),("Sans RO",G_noRO),("Sans RI",G_noRI)]
    results=[]
    for name,f in cases:
        tr=iterate(f,e0,60)
        x=tr[-1]
        # CORRECTION : Trio complet = e*>0 ET t*>0 ET m*>0
        complet = (x[0]>0 and x[1]>0 and x[2]>0)
        results.append((name, f"({x[0]:.5f}, {x[1]:.5f}, {x[2]:.5f})", "OUI" if complet else "NON", "ok" if complet else "non"))
    fig, axes=plt.subplots(1,3,figsize=(12,3.5))
    styles=["-","--",":","-."]
    for ax,idx,label in zip(axes,[0,1,2],["e (energie / espace)","t (temps)","m (matiere)"]):
        for (name,f),st in zip(cases,styles):
            tr=iterate(f,e0,60)
            ax.plot(tr[:,idx],st,label=name)
        ax.set_title(label); ax.set_xlabel("iteration n"); ax.grid(True,alpha=0.3)
    axes[0].legend(fontsize=8)
    plt.tight_layout()
    buf=io.BytesIO(); plt.savefig(buf,format="png",dpi=120); plt.close()
    img=base64.b64encode(buf.getvalue()).decode()
    return render_template_string(HTML, results=results, img=img)

@app.route("/health")
def health():
    return {"status":"ok"}

if __name__=="__main__":
    app.run(host="0.0.0.0", port=10000)