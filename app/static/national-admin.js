(() => {
  "use strict";
  const $ = id => document.getElementById(id);
  const resultBox = $("national-import-result");
  const queueBox = $("national-review-list");
  if (!resultBox || !queueBox) return;
  let lastPreview = null;
  let lastPreviewFingerprint = null;
  let previewKind = "manual";
  let nationalRecords = [];

  function esc(value) {
    return String(value ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  }
  async function requestJson(url, method = "GET", body = null) {
    const options = {method, headers: {"Accept":"application/json"}};
    if (body !== null) {
      options.headers["Content-Type"] = "application/json";
      options.body = JSON.stringify(body);
    }
    const response = await fetch(url, options);
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(data.detail || "Request failed");
    return data;
  }
  function parseJsonField(id, label) {
    try {
      const value = JSON.parse($(id).value || "{}");
      if (!value || typeof value !== "object" || Array.isArray(value)) throw new Error("must be a JSON object");
      return value;
    } catch (error) {
      throw new Error(label + " " + error.message);
    }
  }
  function buildImportPayload(dryRun) {
    const sourceUrl = $("national-source-url").value.trim();
    if (!sourceUrl) throw new Error("Enter the official source URL first.");
    let parsed;
    try { parsed = new URL(sourceUrl); } catch { throw new Error("Enter a valid source URL."); }
    if (parsed.protocol !== "https:") throw new Error("Official source URLs must use HTTPS.");
    return {
      source_id: $("national-source-id").value.trim() || "manual-official-import",
      format: $("national-import-format").value,
      content: $("national-import-content").value,
      source: {
        id: $("national-source-id").value.trim(),
        title: $("national-source-name").value.trim(),
        publisher: $("national-source-publisher").value.trim(),
        url: sourceUrl,
        checked_on: new Date().toISOString().slice(0,10)
      },
      mapping: parseJsonField("national-import-mapping","Field mapping"),
      defaults: parseJsonField("national-import-defaults","Default values"),
      dry_run: dryRun
    };
  }
  function renderImportReport(data) {
    const errors = data.errors || [];
    const duplicates = data.duplicates || [];
    const preview = data.preview || [];
    resultBox.innerHTML =
      "<div class='national-import-stats'><span><b>" + esc(data.total || 0) + "</b>Total</span><span><b>" + esc(data.valid || 0) +
      "</b>Valid</span><span><b>" + esc(duplicates.length) + "</b>Duplicates</span><span><b>" + esc(errors.length) + "</b>Errors</span></div>" +
      "<p><b>Run #" + esc(data.run_id || "—") + "</b> · " + esc(data.status || "preview") +
      (data.dry_run ? " · Preview only" : " · Commit submitted") + "</p>" +
      "<p class='field-hint'>" + esc(data.notice || "Imported rows are held for human verification.") + "</p>" +
      (preview.length ? "<h4>First valid rows</h4><div class='import-preview-list'>" +
        preview.slice(0,25).map(record => "<article><b>" + esc(record.title || record.id) + "</b><small>" +
          esc(record.record_type) + " · " + esc(record.scope) + " · " + esc(record.region_id) + "</small></article>").join("") +
        "</div>" : "") +
      (duplicates.length ? "<details><summary>Duplicates (" + duplicates.length + ")</summary><ul>" +
        duplicates.slice(0,100).map(item => "<li>Row " + esc(item.row) + ": " + esc(item.title || item.id) + " — " + esc(item.reason) + "</li>").join("") +
        "</ul></details>" : "") +
      (errors.length ? "<details open><summary>Validation errors (" + errors.length + ")</summary><ul>" +
        errors.slice(0,100).map(item => "<li>Row " + esc(item.row || "—") + ": " + esc(item.error) + "</li>").join("") +
        "</ul></details>" : "");
    $("national-import-commit").disabled = !(data.dry_run && data.valid > 0);
  }
  async function previewImport() {
    const button = $("national-import-preview");
    button.disabled = true;
    resultBox.textContent = "Validating and deduplicating the import…";
    try {
      const payload = buildImportPayload(true);
      lastPreview = payload;
      lastPreviewFingerprint = JSON.stringify(payload);
      previewKind = "manual";
      $("national-import-commit").textContent = "Commit valid rows to review queue";
      const result = await requestJson("/api/admin/v3/ingest","POST",payload);
      renderImportReport(result);
      await loadRuns();
    } catch (error) {
      resultBox.innerHTML = "<p class='admin-error'>" + esc(error.message) + "</p>";
      $("national-import-commit").disabled = true;
    } finally { button.disabled = false; }
  }
  async function commitImport() {
    const button = $("national-import-commit");
    if (!lastPreview) return;
    button.disabled = true;
    try {
      let result;
      if (previewKind === "myscheme") {
        result = await requestJson("/api/admin/v3/ingest/myscheme","POST",{dry_run:false});
      } else {
        const currentPayload = buildImportPayload(true);
        if (JSON.stringify(currentPayload) !== lastPreviewFingerprint) {
          throw new Error("The import changed after preview. Run Preview import again before committing.");
        }
        result = await requestJson("/api/admin/v3/ingest","POST",{...lastPreview,dry_run:false});
      }
      lastPreview = null;
      lastPreviewFingerprint = null;
      renderImportReport(result);
      await Promise.all([loadRuns(),loadQueue(),loadNationalAudit()]);
    } catch (error) {
      resultBox.innerHTML += "<p class='admin-error'>" + esc(error.message) + "</p>";
      button.disabled = false;
    }
  }
  async function previewMyScheme() {
    const button = $("national-myscheme-preview");
    button.disabled = true;
    lastPreview = null;
    lastPreviewFingerprint = null;
    previewKind = "myscheme";
    $("national-import-commit").disabled = true;
    resultBox.textContent = "Contacting the configured, publisher-authorised myScheme endpoint…";
    try {
      const result = await requestJson("/api/admin/v3/ingest/myscheme","POST",{dry_run:true});
      lastPreview = {source_id:"myscheme-api-setu"};
      lastPreviewFingerprint = null;
      previewKind = "myscheme";
      renderImportReport(result);
      $("national-import-commit").textContent = "Sync authorised myScheme records to review queue";
      await loadRuns();
    } catch (error) {
      resultBox.innerHTML = "<p class='admin-error'>" + esc(error.message) + "</p><p class='field-hint'>Configure API Setu subscription details and the exact API schema in the server .env. Do not put keys in the browser.</p>";
    } finally { button.disabled = false; }
  }
  async function loadRuns() {
    const box = $("national-import-runs");
    try {
      const data = await requestJson("/api/admin/v3/ingest/runs?limit=30");
      const runs = data.runs || [];
      box.innerHTML = runs.length ? runs.map(run =>
        "<div class='audit-card'><b>Run #" + esc(run.id) + " · " + esc(run.source_name) + "</b><p>" +
        esc(run.status) + " · " + esc(run.created_at) + " · " + esc(run.actor) + "</p><p>" +
        "Total " + esc(run.total) + " · Valid " + esc(run.valid) + " · Duplicates " + esc(run.duplicates) +
        " · Errors " + esc(run.errors) + " · Committed " + esc(run.committed) + "</p></div>"
      ).join("") : "<p>No import runs yet.</p>";
    } catch (error) { box.innerHTML = "<p class='field-hint'>" + esc(error.message) + "</p>"; }
  }
  function recordCard(record) {
    const status = record.status || "needs_review";
    const source = (record.sources || [])[0] || {};
    return "<article class='national-review-card' data-record-id='" + esc(record.id) + "'>" +
      "<div class='national-record-meta'><span class='pill'>" + esc(record.record_type) + "</span><span class='pill " +
      (status === "verified" ? "" : "warn") + "'>" + esc(status.replaceAll("_"," ")) + "</span></div>" +
      "<h3>" + esc(record.title) + "</h3><p>" + esc(record.scope) + " · " + esc(record.region_id) +
      (record.district_name ? " · " + esc(record.district_name) : "") + "</p>" +
      (source.url ? "<p><a class='source' target='_blank' rel='noopener noreferrer' href='" + esc(source.url) + "'>Open cited source ↗</a></p>" : "") +
      "<details class='scheme-json-editor'><summary>Review full record JSON</summary>" +
      "<textarea class='national-record-json' rows='18' spellcheck='false'>" + esc(JSON.stringify(record,null,2)) + "</textarea>" +
      "<label>Change note<textarea class='national-edit-note' rows='2' maxlength='2000' placeholder='Explain the edit and evidence.'></textarea></label>" +
      "<button type='button' class='button national-record-save'>Save edit (returns to review)</button></details>" +
      "<label>Review status<select class='national-record-status'>" +
      ["needs_review","verified","outdated","archived"].map(value => "<option value='" + value + "' " + (value === status ? "selected" : "") + ">" + value.replaceAll("_"," ") + "</option>").join("") +
      "</select></label>" +
      "<label>Evidence URL<input class='national-evidence-url' type='url' value='" + esc(record.verification_evidence_url || source.url || "") + "' placeholder='https://official.gov.in/…'></label>" +
      "<label>Reviewer note<textarea class='national-review-note' rows='3' maxlength='2000' placeholder='State the page, the requirements checked, review date and any exceptions.'>" +
      esc(record.review_note || record.verification_note || "") + "</textarea></label>" +
      "<button type='button' class='button national-record-verify'>Save verification status</button></article>";
  }
  async function loadQueue() {
    const params = new URLSearchParams();
    if ($("national-review-type").value) params.set("type",$("national-review-type").value);
    if ($("national-review-status").value) params.set("status",$("national-review-status").value);
    params.set("limit","300");
    try {
      const data = await requestJson("/api/admin/v3/catalog?"+params.toString());
      nationalRecords = data.records || [];
      queueBox.innerHTML = nationalRecords.length ? nationalRecords.map(recordCard).join("") : "<p>No national records match this filter.</p>";
    } catch (error) { queueBox.innerHTML = "<p class='admin-error'>" + esc(error.message) + "</p>"; }
  }
  async function loadNationalAudit() {
    const box = $("national-audit-list");
    try {
      const data = await requestJson("/api/admin/v3/audit?limit=100");
      const events = data.events || [];
      box.innerHTML = events.length ? events.map(event =>
        "<div class='audit-card'><b>" + esc(event.action) + "</b> · " + esc(event.record_id) + " · " +
        esc(event.actor) + "<br>" + esc(event.created_at) +
        (event.reviewer_note ? "<p>" + esc(event.reviewer_note) + "</p>" : "") +
        "<details><summary>Before / after snapshot</summary><p>Before: " + esc(JSON.stringify(event.old_value || null)) +
        "</p><p>After: " + esc(JSON.stringify(event.new_value || null)) + "</p></details></div>"
      ).join("") : "<p>No national-catalogue audit entries yet.</p>";
    } catch (error) { box.innerHTML = "<p class='field-hint'>" + esc(error.message) + "</p>"; }
  }
  queueBox.addEventListener("click",async event=>{
    const editButton=event.target.closest(".national-record-save");
    const verifyButton=event.target.closest(".national-record-verify");
    if(!editButton&&!verifyButton)return;
    const button=editButton||verifyButton;
    const card=button.closest("[data-record-id]");
    button.disabled=true;
    try{
      if(editButton){
        let record;
        try{record=JSON.parse(card.querySelector(".national-record-json").value);}
        catch{throw new Error("Record JSON is invalid.");}
        await requestJson("/api/admin/v3/catalog/"+encodeURIComponent(card.dataset.recordId),"PUT",{
          record,reviewer_note:card.querySelector(".national-edit-note").value
        });
      }else{
        await requestJson("/api/admin/v3/catalog/"+encodeURIComponent(card.dataset.recordId)+"/verification","POST",{
          status:card.querySelector(".national-record-status").value,
          evidence_url:card.querySelector(".national-evidence-url").value.trim()||null,
          reviewer_note:card.querySelector(".national-review-note").value
        });
      }
      await Promise.all([loadQueue(),loadNationalAudit()]);
    }catch(error){
      const message=document.createElement("p");
      message.className="admin-error";message.textContent=error.message;
      card.append(message);button.disabled=false;
    }
  });
  let lgdPreview = null;
  let lgdPreviewFingerprint = null;

  function buildLgdPayload(dryRun) {
    const sourceUrl = $("lgd-source-url").value.trim();
    let parsed;
    try { parsed = new URL(sourceUrl); } catch { throw new Error("Enter a valid official LGD dataset URL."); }
    if (parsed.protocol !== "https:" || !parsed.hostname.endsWith(".gov.in")) {
      throw new Error("LGD datasets must come from an official HTTPS Government of India source.");
    }
    return {
      source_id: $("lgd-source-id").value.trim() || "lgd-official-import",
      format: $("lgd-import-format").value,
      content: $("lgd-import-content").value,
      source: {
        title: $("lgd-source-title").value.trim(),
        publisher: $("lgd-source-publisher").value.trim(),
        url: sourceUrl,
        source_updated_on: $("lgd-source-updated").value
      },
      mapping: parseJsonField("lgd-import-mapping","LGD field mapping"),
      defaults: parseJsonField("lgd-import-defaults","LGD default values"),
      dry_run: dryRun
    };
  }
  function renderLgdImportReport(data) {
    const duplicates=data.duplicates||[], errors=data.errors||[], preview=data.preview||[];
    $("lgd-import-result").innerHTML =
      "<div class='national-import-stats'><span><b>"+esc(data.total||0)+"</b>Total</span><span><b>"+esc(data.valid||0)+"</b>Valid</span><span><b>"+esc(duplicates.length)+"</b>Duplicates</span><span><b>"+esc(errors.length)+"</b>Errors</span></div>"+
      "<p><b>LGD import run #"+esc(data.run_id||"—")+"</b> · "+esc(data.status||"preview")+
      (data.dry_run?" · Preview only":" · Commit submitted")+"</p>"+
      "<p class='field-hint'>"+esc(data.notice||"LGD location units require independent review before public lookup.")+"</p>"+
      (preview.length?"<h4>First valid location rows</h4><div class='import-preview-list'>"+
        preview.slice(0,30).map(item=>"<article><b>"+esc(item.name_english)+"</b><small>"+esc(item.unit_type)+" · "+esc(item.region_id)+" · LGD "+esc(item.lgd_code)+"</small></article>").join("")+
        "</div>":"")+
      (duplicates.length?"<details><summary>Duplicates ("+duplicates.length+")</summary><ul>"+
        duplicates.slice(0,100).map(item=>"<li>Row "+esc(item.row)+": "+esc(item.name||item.lgd_code)+" — "+esc(item.reason)+"</li>").join("")+"</ul></details>":"")+
      (errors.length?"<details open><summary>Validation errors ("+errors.length+")</summary><ul>"+
        errors.slice(0,100).map(item=>"<li>Row "+esc(item.row||"—")+": "+esc(item.error)+"</li>").join("")+"</ul></details>":"");
    $("lgd-import-commit").disabled=!(data.dry_run&&data.valid>0);
  }
  async function previewLgdImport() {
    const button=$("lgd-import-preview");
    button.disabled=true;
    $("lgd-import-result").textContent="Validating LGD codes and parent hierarchy…";
    try{
      const payload=buildLgdPayload(true);
      lgdPreview=payload;
      lgdPreviewFingerprint=JSON.stringify(payload);
      const result=await requestJson("/api/admin/v3/locations/ingest","POST",payload);
      renderLgdImportReport(result);
      await loadRuns();
    }catch(error){
      $("lgd-import-result").innerHTML="<p class='admin-error'>"+esc(error.message)+"</p>";
      $("lgd-import-commit").disabled=true;
    }finally{button.disabled=false;}
  }
  async function commitLgdImport() {
    const button=$("lgd-import-commit");
    if(!lgdPreview)return;
    button.disabled=true;
    try{
      const current=buildLgdPayload(true);
      if(JSON.stringify(current)!==lgdPreviewFingerprint){
        throw new Error("The LGD dataset or mapping changed after preview. Preview it again before committing.");
      }
      const result=await requestJson("/api/admin/v3/locations/ingest","POST",{...lgdPreview,dry_run:false});
      lgdPreview=null;lgdPreviewFingerprint=null;
      renderLgdImportReport(result);
      await Promise.all([loadRuns(),loadLgdQueue(),loadNationalAudit()]);
    }catch(error){
      $("lgd-import-result").innerHTML+="<p class='admin-error'>"+esc(error.message)+"</p>";
      button.disabled=false;
    }
  }
  function lgdReviewCard(record) {
    return "<article class='national-review-card' data-lgd-code='"+esc(record.lgd_code)+"'>"+
      "<div class='national-record-meta'><span class='pill'>"+esc(record.unit_type)+"</span><span class='pill warn'>"+esc(record.status.replaceAll("_"," "))+"</span></div>"+
      "<h3>"+esc(record.name_english)+"</h3><p>"+esc(record.region_id)+" · LGD "+esc(record.lgd_code)+
      (record.district_name?" · "+esc(record.district_name):"")+"</p>"+
      "<p><a class='source' target='_blank' rel='noopener noreferrer' href='"+esc(record.source_url)+"'>Open official LGD dataset ↗</a></p>"+
      "<label>Review status<select class='lgd-status'>"+
      ["needs_review","verified","outdated","archived"].map(value=>"<option value='"+value+"'>"+value.replaceAll("_"," ")+"</option>").join("")+
      "</select></label>"+
      "<label>Evidence URL<input class='lgd-evidence' type='url' value='"+esc(record.source_url)+"'></label>"+
      "<label>Reviewer note<textarea class='lgd-note' rows='3' maxlength='2000' placeholder='Check the LGD code, English/local name, parent hierarchy and current dataset date.'></textarea></label>"+
      "<button type='button' class='button lgd-save-review'>Save LGD review</button></article>";
  }
  async function loadLgdQueue() {
    const box=$("lgd-review-list");
    const params=new URLSearchParams({status:"needs_review",limit:"300"});
    if($("lgd-review-type").value)params.set("type",$("lgd-review-type").value);
    try{
      const data=await requestJson("/api/admin/v3/locations?"+params.toString());
      const rows=data.records||[];
      box.innerHTML=rows.length?rows.map(lgdReviewCard).join(""):"<p>No LGD units are waiting for review.</p>";
    }catch(error){box.innerHTML="<p class='admin-error'>"+esc(error.message)+"</p>";}
  }
  $("lgd-review-list").addEventListener("click",async event=>{
    const button=event.target.closest(".lgd-save-review");
    if(!button)return;
    const card=button.closest("[data-lgd-code]");
    button.disabled=true;
    try{
      await requestJson("/api/admin/v3/locations/"+encodeURIComponent(card.dataset.lgdCode)+"/verification","POST",{
        status:card.querySelector(".lgd-status").value,
        evidence_url:card.querySelector(".lgd-evidence").value.trim()||null,
        reviewer_note:card.querySelector(".lgd-note").value
      });
      await Promise.all([loadLgdQueue(),loadNationalAudit()]);
    }catch(error){
      const message=document.createElement("p");
      message.className="admin-error";message.textContent=error.message;
      card.append(message);button.disabled=false;
    }
  });
  const invalidateLgdPreview=()=>{
    if(!lgdPreview)return;
    lgdPreview=null;lgdPreviewFingerprint=null;
    $("lgd-import-commit").disabled=true;
    $("lgd-import-result").insertAdjacentHTML("afterbegin","<p class='field-hint'>LGD import inputs changed. Preview again before committing.</p>");
  };
  [
    "lgd-source-id","lgd-source-title","lgd-source-publisher","lgd-source-url","lgd-source-updated",
    "lgd-import-format","lgd-import-content","lgd-import-mapping","lgd-import-defaults"
  ].forEach(id=>{
    $(id).addEventListener("input",invalidateLgdPreview);
    $(id).addEventListener("change",invalidateLgdPreview);
  });
  $("lgd-import-preview").addEventListener("click",previewLgdImport);
  $("lgd-import-commit").addEventListener("click",commitLgdImport);
  $("lgd-review-type").addEventListener("change",loadLgdQueue);

  const invalidatePreview = () => {
    if (!lastPreview) return;
    lastPreview = null;
    lastPreviewFingerprint = null;
    $("national-import-commit").disabled = true;
    $("national-import-commit").textContent = "Commit valid rows to review queue";
    resultBox.insertAdjacentHTML("afterbegin","<p class='field-hint'>Import inputs changed. Preview again before committing.</p>");
  };
  [
    "national-source-id","national-source-name","national-source-publisher","national-source-url",
    "national-import-format","national-import-content","national-import-mapping","national-import-defaults"
  ].forEach(id => {
    $(id).addEventListener("input",invalidatePreview);
    $(id).addEventListener("change",invalidatePreview);
  });
  $("national-import-preview").addEventListener("click",previewImport);
  $("national-import-commit").addEventListener("click",commitImport);
  $("national-myscheme-preview").addEventListener("click",previewMyScheme);
  $("national-review-refresh").addEventListener("click",()=>Promise.all([loadQueue(),loadNationalAudit()]));
  $("national-review-type").addEventListener("change",loadQueue);
  $("national-review-status").addEventListener("change",loadQueue);
  loadRuns();loadQueue();loadNationalAudit();loadLgdQueue();
})();
