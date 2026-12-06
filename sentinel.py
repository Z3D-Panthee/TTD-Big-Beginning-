from flask import Flask, request, jsonify
from datetime import datetime
import hashlib, json, os

app = Flask(__name__)
JOURNAL = "journal_sentinel.json"

def charger_journal():
    if not os.path.exists(JOURNAL):
        return []
    with open(JOURNAL) as f:
        return json.load(f)

@app.route("/")
def index():
    return """
    <!DOCTYPE html><html><head><meta charset='utf-8'>
    <meta name='viewport' content='width=device-width,initial-scale=1'>
    <title>Sentinel OS V10</title>
    <style>body{background:#0B1D3A;color:#fff;font-family:system-ui;padding:16px;text-align:center}
    video{width:100%;border-radius:12px;border:2px solid #D4A017}
    button{background:#D4A017;border:none;padding:12px 20px;border-radius:10px;font-weight:bold;margin:8px}
    .card{background:#13294B;padding:12px;border-radius:12px;margin:10px 0;text-align:left}
    </style></head><body>
    <h2>🛡️ SENTINEL OS V10</h2><p>TTD en live — RC → RO → RI</p>
    <video id='cam' autoplay playsinline muted></video><br>
    <button onclick='demarrer()'>▶️ Démarrer la surveillance</button>
    <button onclick='voirJournal()'>📜 Voir journal</button>
    <div id='statut' class='card'>En attente...</div>
    <div id='journal'></div>
    <canvas id='canvas' width='320' height='240' style='display:none'></canvas>
    <script>
    let video=document.getElementById('cam'), canvas=document.getElementById('canvas'),
    ctx=canvas.getContext('2d'), derniere=null, enCours=false;
    async function demarrer(){
      let stream=await navigator.mediaDevices.getUserMedia({video:{facingMode:'environment'}});
      video.srcObject=stream; enCours=true;
      document.getElementById('statut').innerHTML='🟢 Surveillance active — RC : acquisition';
      setInterval(analyser, 1000);
    }
    function analyser(){
      if(!enCours) return;
      ctx.drawImage(video,0,0,320,240);
      let img=ctx.getImageData(0,0,320,240).data;
      let score=0;
      if(derniere){
        for(let i=0;i<img.length;i+=40){ score+=Math.abs(img[i]-derniere[i]); }
        score=score/1000;
      }
      derniere=img.slice();
      // RO : Controle - seuil
      if(score > 180){
        let evt={e: score.toFixed(1), t: new Date().toISOString(), m: 'MOUVEMENT'};
        document.getElementById('statut').innerHTML='🔴 MOUVEMENT DETECTE<br>e*='+evt.e+'<br>t*='+evt.t+'<br>→ Envoi RI...';
        fetch('/evenement',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(evt)})
        .then(r=>r.json()).then(d=>{
          document.getElementById('statut').innerHTML+='<br>✅ Journalisé : #'+d.id+' | Hash: '+d.hash.slice(0,12)+'...';
        });
      }
    }
    async function voirJournal(){
      let r=await fetch('/journal'); let j=await r.json();
      document.getElementById('journal').innerHTML='<div class=\"card\"><b>Journal inviolable — '+j.length+' événements</b><br>'+j.slice(-5).map(e=>'#'+e.id+' | '+e.t+' | e*='+e.e+' | '+e.hash.slice(0,10)).join('<br>')+'</div>';
    }
    </script></body></html>
    """
@app.route("/evenement", methods=["POST"])
def evenement():
    data=request.json
    journal=charger_journal()
    # RI : Hash chainé = inviolable
    prev = journal[-1]["hash"] if journal else "GENESE-TTD"
    contenu = f"{prev}-{data['e']}-{data['t']}"
    h = hashlib.sha256(contenu.encode()).hexdigest()
    evt={"id": len(journal)+1, "e": data["e"], "t": data["t"], "m": "MOUVEMENT", "prev": prev, "hash": h}
    journal.append(evt)
    with open(JOURNAL,"w") as f: json.dump(journal,f,indent=2)
    return jsonify(evt)

@app.route("/journal")
def journal():
    return jsonify(charger_journal())

if __name__=="__main__":
    app.run(host="0.0.0.0", port=10000)