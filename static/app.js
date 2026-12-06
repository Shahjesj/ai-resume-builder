document.querySelectorAll('.tabs button').forEach(b=>b.onclick=()=>{
  document.querySelectorAll('.tabs button').forEach(x=>x.classList.remove('active'));
  document.querySelectorAll('.tab').forEach(x=>x.classList.remove('active'));
  b.classList.add('active'); document.getElementById('tab-'+b.dataset.tab).classList.add('active');
});
async function checkATS(){
  const out=document.getElementById('atsOut'); out.innerHTML='Checking…';
  const file=document.getElementById('resumeFile').files[0];
  let res;
  if(file){ const fd=new FormData(); fd.append('file',file); res=await fetch('/api/ats',{method:'POST',body:fd}); }
  else { res=await fetch('/api/ats/text',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text:document.getElementById('resumeText').value})}); }
  const d=await res.json();
  let h=`<div class="score">${d.score}/100</div><div class="verdict">${d.verdict}</div><p class="muted">${d.word_count} words · skills: ${d.skills.join(', ')||'none found'}</p>`;
  for(const [k,v] of Object.entries(d.breakdown)) h+=`<div><b>${k.replace(/_/g,' ')}</b> — ${v.score}/${v.max}<div class="bar"><i style="width:${v.score/v.max*100}%"></i></div><span class="muted">${v.detail}</span></div>`;
  h+='<h3>Fixes</h3>'+(d.fixes.map(f=>`<div class="fix">✓ ${f}</div>`).join('')||'<p>Nothing to fix — great resume.</p>');
  out.innerHTML=h;
}
async function matchJob(){
  const res=await fetch('/api/match',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({resume_text:document.getElementById('mResume').value,job_text:document.getElementById('mJob').value})});
  const d=await res.json();
  document.getElementById('matchOut').innerHTML=`<div class="score">${d.score}/100</div><p>Matched: ${d.matched_keywords.map(k=>`<span class="pill">${k}</span>`).join('')||'none'}</p><p><b>Missing keywords to add:</b> ${d.missing_keywords.slice(0,20).join(', ')}</p><p><b>Missing skills:</b> ${d.missing_skills.join(', ')||'none'}</p>`;
}
async function rewriteBullets(){
  const bullets=document.getElementById('bullets').value.split('\n').filter(Boolean);
  const res=await fetch('/api/rewrite',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({bullets})});
  const d=await res.json();
  document.getElementById('rewriteOut').innerHTML=`<p class="muted">Source: ${d.source}</p>`+d.results.map(r=>`<div class="card" style="margin-top:10px"><s class="muted">${r.original}</s><p><b>${r.improved}</b></p><p class="muted">${(r.tips||[]).join(' ')}</p></div>`).join('');
}
function parsePipe(txt, fields){ return txt.split('\n').filter(Boolean).map(l=>{ const p=l.split('|').map(s=>s.trim()); const o={}; fields.forEach((f,i)=>o[f]=p[i]||''); return o; }); }
async function buildResume(){
  const exp=parsePipe(document.getElementById('bExp').value,['role','company','dates']).map(e=>({...e,bullets:[]}));
  // bullets after 3rd pipe, separated by ';'
  document.getElementById('bExp').value.split('\n').filter(Boolean).forEach((l,i)=>{ const parts=l.split('|'); if(parts[3]) exp[i].bullets=parts[3].split(';').map(s=>s.trim()); });
  const body={name:document.getElementById('bName').value,email:document.getElementById('bEmail').value,phone:document.getElementById('bPhone').value,links:document.getElementById('bLinks').value,summary:document.getElementById('bSummary').value,
    experience:exp,education:parsePipe(document.getElementById('bEdu').value,['degree','school','dates']),
    skills:document.getElementById('bSkills').value.split(',').map(s=>s.trim()).filter(Boolean),
    projects:parsePipe(document.getElementById('bProj').value,['name','description'])};
  const res=await fetch('/api/build',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
  const blob=await res.blob(); const a=document.createElement('a'); a.href=URL.createObjectURL(blob); a.download='resume.pdf'; a.click();
}
