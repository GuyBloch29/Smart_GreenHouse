async function postJSON(url, data) {
  const r = await fetch(url, { method:"POST", headers:{"Content-Type":"application/json"}, body: JSON.stringify(data||{}) });
  if (!r.ok) throw new Error(await r.text());
  return await r.json();
}
async function sendDHT(){ const temp=parseFloat(document.getElementById("temp").value); const hum=parseFloat(document.getElementById("hum").value); const el=document.getElementById("dhtStatus"); try{ await postJSON("/api/manual/dht",{temperature:temp,humidity:hum}); el.textContent="Sent ✓"; }catch(e){ el.textContent="Error: "+e.message; } }
async function sendLight(){ const lux=parseInt(document.getElementById("lux").value,10); const el=document.getElementById("lightStatus"); try{ await postJSON("/api/manual/light",{lux}); el.textContent="Sent ✓"; }catch(e){ el.textContent="Error: "+e.message; } }
async function sendEmergency(){ const el=document.getElementById("btnStatus"); try{ await postJSON("/api/manual/emergency",{}); el.textContent="Emergency sent!"; }catch(e){ el.textContent="Error: "+e.message; } }
async function sendKnob(){ const target=document.getElementById("target").value; const value=parseFloat(document.getElementById("tval").value); const el=document.getElementById("knobStatus"); try{ await postJSON("/api/manual/knob",{target,value}); el.textContent="Threshold updated ✓"; }catch(e){ el.textContent="Error: "+e.message; } }
