from flask import Flask, request, jsonify
import hashlib, json, os

app = Flask(__name__)
JOURNAL = "journal_sentinel.json"

def charger_journal():
    if not os.path.exists(JOURNAL):
        return []
    try:
        with open(JOURNAL) as f:
            return json.load(f)
    except:
        return []

@app.route("/")
def index():
    return """
    <!DOCTYPE html><html><head><meta charset='utf-8'>
    <meta name='viewport' content='width=device-width,initial-scale=1'>
    <title>Sentinel OS V10</title>
    <style>body{background:#0B1D3A;color:#fff;font-family:system-ui;padding:16px;text-align:center}
    video{width:100%;border-radius:12px;border:2px solid #D4A017;background:#000;min-height:200px}
    button{background:#D4A017;border:none;padding:12px 20px;border-radius:10px;font-weight:bold;margin:8px}
    button.stop{background:#E74C3C;color:#fff}
    .card{background:#13294B;padding:12px;border-radius:12px;margin:10px 0;text-align:left}
    img.photo{width:100%;border-radius:12px;border:2px solid #27AE60;margin-top:8px}
    a{color:#D4A017}
    </style></head><body>
    <h2>🛡️ SENTINEL OS V10</h2><p>TTD en live — RC → RO → RI</p>
    <a href="https://ttd-big-beginning.onrender.com">← Retour Preuve Maths TTD</a><br><br>
    <video id='cam' autoplay playsinline muted></video><br>
    <button onclick='demarrer()'>▶️ Démarrer la surveillance</button>
    <button class='stop' onclick='arreter()'>⏹️ Arrêter</button>
    <button onclick='voirJournal()'>📜 Voir journal</button>
    <div id='statut' class='card'>En attente... Autorisez la camera.</div>
    <div id='photoZone'></div>
    <div id='journal'></div>
    <canvas id='canvas' width='320' height='240' style='display:none'></canvas>
    <script>
    let video=document.getElementById('cam'), canvas=document.getElementById('canvas'),
    ctx=canvas.getContext('2d'), derniere=null, enCours=false, intervalId=null, dernierEnvoi=0, streamActif=null;
    async function demarrer(){
      if(enCours) return;
      try{
        let stream=await navigator.mediaDevices.getUserMedia({video:{facingMode:'environment'}});
        streamActif=stream;
        video.srcObject=stream; enCours=true;
        document.getElementById('statut').innerHTML='🟢 Surveillance active — RC : acquisition';
        intervalId=setInterval(analyser, 1000);
      }catch(e){
        document.getElementById('statut').innerHTML='❌ Camera refusee ou non disponible. Utilisez Chrome sur HTTPS et autorisez la camera.<br>'+e.message;
      }
    }
    function arreter(){
      enCours=false;
      if(intervalId) clearInterval(intervalId);
      if(streamActif) streamActif.getTracks().forEach(t=>t.stop());
      document.getElementById('statut').innerHTML='⏹️ Surveillance arretee.';
    }
    function analyser(){
      if(!enCours) return;
      if(video.videoWidth===0) return;
      ctx.drawImage(video,0,0,320,240);
      let img=ctx.getImageData(0,0,320,240).data;
      let score=0;
      if(derniere){
        for(let i=0;i<img.length;i+=40){ score+=Math.abs(img[i]-derniere[i]); }
        score=score/1000;
      }
      derniere=img.slice();
      // RO : Controle - seuil + anti-spam 3 secondes
      let maintenant=Date.now();
      if(score > 180 && maintenant - dernierEnvoi > 3000){
        dernierEnvoi=maintenant;
        // PHOTO : capture au moment du mouvement
        let photo=canvas.toDataURL('image/jpeg', 0.7);
        document.getElementById('photoZone').innerHTML='<div class="card">📸 Photo capturee — Preuve visuelle<br><img class="photo" src="'+photo+'"></div>';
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
      document.getElementById('journal').innerHTML='<div class="card"><b>Journal inviolable — '+j.length+' événements</b><br>'+j.slice(-5).map(e=>'#'+e.id+' | '+e.t+' | e*='+e.e+' | '+e.hash.slice(0,10)).join('<br>')+'</div>';
    }
    </script></body></html>
    """
@app.route("/evenement", methods=["POST"])
def evenement():
    data=request.json
    journal=charger_journal()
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

@app.route("/verifier")
def verifier():
    # Verifie que la chaine de hash n'a pas ete modifiee
    journal=charger_journal()
    prev="GENESE-TTD"
    for e in journal:
        h=hashlib.sha256(f"{prev}-{e['e']}-{e['t']}".encode()).hexdigest()
        if h!=e["hash"]:
            return jsonify({"valide": False, "id_erreur": e["id"]})
        prev=e["hash"]
    return jsonify({"valide": True, "total": len(journal)})

if __name__=="__main__":
    app.run(host="0.0.0.0", port=10000)