const list=document.querySelector("#scheme-list");
const audit=document.querySelector("#audit-list");
const errorBox=document.querySelector("#admin-error");
function esc(value){return String(value??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}
async function loadAdmin(){
  errorBox.innerHTML="";
  try{
    const [schemeResponse,auditResponse]=await Promise.all([fetch("/api/admin/schemes"),fetch("/api/admin/audit")]);
    if(!schemeResponse.ok||!auditResponse.ok)throw new Error("Admin session expired or server rejected the request. Refresh /admin and authenticate again.");
    const schemes=(await schemeResponse.json()).schemes||[];
    const events=(await auditResponse.json()).events||[];
    const verified=schemes.filter(s=>s.verification_status==="verified").length;
    document.querySelector("#count-total").textContent=schemes.length;
    document.querySelector("#count-verified").textContent=verified;
    document.querySelector("#count-review").textContent=schemes.length-verified;
    list.innerHTML=schemes.map(s=>{
      const source=(s.sources||[])[0]||{};
      return "<article class='admin-card' data-scheme='"+esc(s.id)+"'><h3>"+esc(s.name)+"</h3><p>"+esc(s.state)+" · "+esc(s.category)+" · "+esc((s.audiences||[]).join(", "))+"</p><p><a class='source' target='_blank' rel='noopener' href='"+esc(source.url)+"'>"+esc(source.title||"Source")+" ↗</a></p><label>Verification status<select class='status-select'><option value='draft' "+(s.verification_status==="draft"?"selected":"")+">Draft</option><option value='pending_verification' "+(s.verification_status==="pending_verification"?"selected":"")+">Pending verification</option><option value='verified' "+(s.verification_status==="verified"?"selected":"")+">Verified</option><option value='manual_review' "+(s.verification_status==="manual_review"?"selected":"")+">Manual review</option><option value='outdated' "+(s.verification_status==="outdated"?"selected":"")+">Outdated</option><option value='archived' "+(s.verification_status==="archived"?"selected":"")+">Archived</option></select></label><label>Official evidence URL<input class='evidence-url' type='url' placeholder='https://official.gov.in/…' value='"+esc(s.verification_evidence_url||source.url||"")+"'></label><label>Reviewer note<textarea class='review-note' placeholder='Describe what you checked, the date and any limitations.'>"+esc(s.verification_note||"")+"</textarea></label><button type='button' class='button save-status'>Save review status</button><span class='field-hint'>Last verified: "+esc(s.last_verified||"Not verified")+"</span></article>";
    }).join("");
    audit.innerHTML=events.length?events.map(e=>"<div class='audit-card'><b>"+esc(e.action)+"</b> · "+esc(e.scheme_id)+" · "+esc(e.actor)+"<br>"+esc(e.created_at)+"<br>"+esc(JSON.stringify(e.new_value||{}))+"</div>").join(""):"<p>No status changes recorded yet.</p>";
  }catch(error){errorBox.innerHTML="<div class='admin-error'>"+esc(error.message)+"</div>";}
}
list.addEventListener("click",async event=>{
  const button=event.target.closest(".save-status");if(!button)return;
  const card=button.closest("[data-scheme]");button.disabled=true;button.textContent="Saving…";
  try{
    const response=await fetch("/api/admin/schemes/"+encodeURIComponent(card.dataset.scheme)+"/verification",{
      method:"POST",headers:{"Content-Type":"application/json"},
      body:JSON.stringify({status:card.querySelector(".status-select").value,evidence_url:card.querySelector(".evidence-url").value,reviewer_note:card.querySelector(".review-note").value})
    });
    const data=await response.json();
    if(!response.ok)throw new Error(data.detail||"Could not save status");
    button.textContent="Saved";
    await loadAdmin();
  }catch(error){errorBox.innerHTML="<div class='admin-error'>"+esc(error.message)+"</div>";button.disabled=false;button.textContent="Save review status";}
});
document.querySelector("#refresh-admin").addEventListener("click",loadAdmin);
loadAdmin();
