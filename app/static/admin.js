const list=document.querySelector("#scheme-list");
const audit=document.querySelector("#audit-list");
const errorBox=document.querySelector("#admin-error");
const searchBox=document.querySelector("#scheme-search");
let allSchemes=[];

function esc(value){
  return String(value??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
}
function editorRecord(scheme){
  const record={...scheme};
  ["stored_verification_status","review_due","review_due_reason","updated_at","verification_status",
   "last_verified","verification_evidence_url","verification_note"].forEach(key=>delete record[key]);
  return record;
}
function statusOptions(status){
  return [
    ["draft","Draft"],["pending_verification","Pending verification"],["verified","Verified"],
    ["manual_review","Manual review"],["outdated","Outdated"],["archived","Archived"]
  ].map(([value,label])=>"<option value='"+value+"' "+(status===value?"selected":"")+">"+label+"</option>").join("");
}
function renderSchemes(){
  const query=(searchBox?.value||"").trim().toLowerCase();
  const schemes=allSchemes.filter(s=>[s.name,s.state,s.category,s.id].join(" ").toLowerCase().includes(query));
  schemes.sort((a,b)=>{
    if(a.verification_status==="archived"&&b.verification_status!=="archived")return 1;
    if(b.verification_status==="archived"&&a.verification_status!=="archived")return -1;
    if(Boolean(a.review_due)!==Boolean(b.review_due))return a.review_due?-1:1;
    return String(a.name).localeCompare(String(b.name));
  });
  if(!schemes.length){
    list.innerHTML="<p class='field-hint'>No scheme records match this filter.</p>";
    return;
  }
  list.innerHTML=schemes.map(s=>{
    const source=(s.sources||[])[0]||{};
    const due=s.review_due
      ? "<p class='review-due'><b>Review due</b> · "+esc(s.review_due_reason||"Check current official evidence")+"</p><p class='field-hint'>Last verified: "+esc(s.last_verified||"Not yet verified")+"</p>"
      : "<p class='review-current'>Verified on "+esc(s.last_verified||"date unavailable")+" · Next review by "+esc(s.next_review_date||"date unavailable")+"</p>";
    const editor=JSON.stringify(editorRecord(s),null,2);
    return "<article class='admin-card' data-scheme='"+esc(s.id)+"'>"+
      "<div class='admin-card-top'><h3>"+esc(s.name)+"</h3><span class='pill "+(s.review_due?"warn":"")+"'>"+esc(s.verification_status.replaceAll("_"," "))+"</span></div>"+
      "<p>"+esc(s.state)+" · "+esc(s.category)+" · "+esc((s.audiences||[]).join(", "))+"</p>"+due+
      (source.url?"<p><a class='source' target='_blank' rel='noopener noreferrer' href='"+esc(source.url)+"'>"+esc(source.title||"Official source")+" ↗</a></p>":"")+
      "<label>Verification status<select class='status-select'>"+statusOptions(s.verification_status)+"</select></label>"+
      "<label>Official evidence URL<input class='evidence-url' type='url' placeholder='https://official.gov.in/…' value='"+esc(s.verification_evidence_url||source.url||"")+"'></label>"+
      "<label>Reviewer note<textarea class='review-note' maxlength='2000' placeholder='Describe what you checked, the date and any limitations.'>"+esc(s.verification_note||"")+"</textarea></label>"+
      "<button type='button' class='button save-status'>Save review status</button>"+
      "<details class='scheme-json-editor'><summary>Edit complete scheme record (JSON)</summary>"+
      "<p class='field-hint'>Any content edit resets verification to manual review. Keep criteria and source details aligned with the latest official notification.</p>"+
      "<label>Scheme JSON<textarea class='scheme-json' rows='18' spellcheck='false'>"+esc(editor)+"</textarea></label>"+
      "<label>Reason for change<textarea class='edit-note' maxlength='2000' placeholder='Describe the change and evidence reviewed.'></textarea></label>"+
      "<button type='button' class='button save-record'>Save record and require re-verification</button></details></article>";
  }).join("");
}
async function loadAdmin(){
  errorBox.innerHTML="";
  try{
    const [schemeResponse,auditResponse]=await Promise.all([fetch("/api/admin/schemes"),fetch("/api/admin/audit")]);
    if(!schemeResponse.ok||!auditResponse.ok)throw new Error("Admin session expired or server rejected the request. Refresh /admin and authenticate again.");
    allSchemes=(await schemeResponse.json()).schemes||[];
    const events=(await auditResponse.json()).events||[];
    const active=allSchemes.filter(s=>s.verification_status!=="archived");
    const verified=active.filter(s=>s.verification_status==="verified"&&!s.review_due).length;
    const due=active.filter(s=>s.review_due).length;
    document.querySelector("#count-total").textContent=allSchemes.length;
    document.querySelector("#count-verified").textContent=verified;
    document.querySelector("#count-review").textContent=due;
    renderSchemes();
    audit.innerHTML=events.length?events.map(e=>{
      const oldValue=e.old_value?JSON.stringify(e.old_value):"New record";
      const newValue=e.new_value?JSON.stringify(e.new_value):"";
      return "<div class='audit-card'><b>"+esc(e.action)+"</b> · "+esc(e.scheme_id)+" · "+esc(e.actor)+
        "<br>"+esc(e.created_at)+"<details><summary>Change details</summary><p>Before: "+esc(oldValue)+"</p><p>After: "+esc(newValue)+"</p></details></div>";
    }).join(""):"<p>No status or catalogue changes recorded yet.</p>";
  }catch(error){errorBox.innerHTML="<div class='admin-error'>"+esc(error.message)+"</div>";}
}
async function sendJson(url,method,payload){
  const response=await fetch(url,{method,headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});
  const data=await response.json().catch(()=>({}));
  if(!response.ok)throw new Error(data.detail||"The server could not save this change.");
  return data;
}
list.addEventListener("click",async event=>{
  const statusButton=event.target.closest(".save-status");
  const recordButton=event.target.closest(".save-record");
  if(!statusButton&&!recordButton)return;
  const button=statusButton||recordButton;
  const card=button.closest("[data-scheme]");
  button.disabled=true;
  const original=button.textContent;
  button.textContent="Saving…";
  try{
    if(statusButton){
      await sendJson("/api/admin/schemes/"+encodeURIComponent(card.dataset.scheme)+"/verification","POST",{
        status:card.querySelector(".status-select").value,
        evidence_url:card.querySelector(".evidence-url").value,
        reviewer_note:card.querySelector(".review-note").value
      });
    }else{
      let scheme;
      try{scheme=JSON.parse(card.querySelector(".scheme-json").value);}
      catch(error){throw new Error("Scheme JSON is not valid. Check commas, quotes and brackets.");}
      await sendJson("/api/admin/schemes/"+encodeURIComponent(card.dataset.scheme),"PUT",{
        scheme,reviewer_note:card.querySelector(".edit-note").value
      });
    }
    button.textContent="Saved";
    await loadAdmin();
  }catch(error){
    errorBox.innerHTML="<div class='admin-error'>"+esc(error.message)+"</div>";
    button.disabled=false;
    button.textContent=original;
  }
});
document.querySelector("#create-scheme-form").addEventListener("submit",async event=>{
  event.preventDefault();
  const button=event.currentTarget.querySelector("button[type='submit']");
  button.disabled=true;
  try{
    let scheme;
    try{scheme=JSON.parse(document.querySelector("#new-scheme-json").value);}
    catch(error){throw new Error("Scheme JSON is not valid. Check commas, quotes and brackets.");}
    await sendJson("/api/admin/schemes","POST",{
      scheme,reviewer_note:document.querySelector("#new-scheme-note").value
    });
    event.currentTarget.reset();
    await loadAdmin();
    errorBox.innerHTML="<p class='admin-success' role='status'>Scheme record created. It is in manual review and is not presented as a confirmed match.</p>";
  }catch(error){errorBox.innerHTML="<div class='admin-error'>"+esc(error.message)+"</div>";}
  finally{button.disabled=false;}
});
searchBox?.addEventListener("input",renderSchemes);
document.querySelector("#refresh-admin").addEventListener("click",loadAdmin);
loadAdmin();
