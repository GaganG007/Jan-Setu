(() => {
  "use strict";
  const $ = (selector, root=document) => root.querySelector(selector);
  if (document.body.dataset.page) {
    const themeButton = $("#theme");
    if (themeButton) {
      try {
        const saved = localStorage.getItem("jansetu-theme");
        if (saved === "dark") { document.body.classList.add("dark"); themeButton.setAttribute("aria-pressed","true"); }
      } catch (_) {}
      themeButton.addEventListener("click", () => {
        const dark = document.body.classList.toggle("dark");
        themeButton.setAttribute("aria-pressed",String(dark));
        try { localStorage.setItem("jansetu-theme",dark?"dark":"light"); } catch (_) {}
      });
    }
  }
  const menuButton = $(".mobile-menu-toggle");
  const mobileNav = $("#mobile-nav");
  if (menuButton && mobileNav) {
    menuButton.addEventListener("click", () => {
      const expanded = menuButton.getAttribute("aria-expanded") === "true";
      menuButton.setAttribute("aria-expanded", String(!expanded));
      menuButton.setAttribute("aria-label", expanded ? "Open navigation" : "Close navigation");
      mobileNav.hidden = expanded;
    });
    mobileNav.addEventListener("click", event => {
      if (event.target.closest("a")) { mobileNav.hidden = true; menuButton.setAttribute("aria-expanded","false"); }
    });
  }
  const searchForm = $("#hero-search");
  if (searchForm) searchForm.addEventListener("submit", event => {
    event.preventDefault();
    const term = ($("#hero-search-input")?.value || "").trim();
    if (term) location.href = "/search?q="+encodeURIComponent(term);
    else location.href = "/schemes";
  });
  const page = document.body.dataset.page;
  if (page === "schemes" || page === "documents") loadDirectory(page);
  if (page === "documents") loadOfficialRoutes();
  if (page === "search") loadSearch();
  if (page === "record") loadRecord();
  if (page === "contact") setupContactForm();
  if (page === "guides") loadGuides();
  async function fetchAllCatalog(baseUrl) {
    const records = [];
    let offset = 0;
    let total = 0;
    while (true) {
      const pageUrl = new URL(baseUrl.toString());
      pageUrl.searchParams.set("limit", "100");
      pageUrl.searchParams.set("offset", String(offset));
      const response = await fetch(pageUrl);
      if (!response.ok) throw new Error("Catalogue unavailable");
      const page = await response.json();
      const batch = Array.isArray(page.records) ? page.records : [];
      total = Number(page.total || 0);
      records.push(...batch);
      if (!batch.length || records.length >= total) break;
      offset += batch.length;
    }
    return { records, total };
  }
  async function loadSearch() {
    const host=$("#search-results"); if(!host)return;
    const query=new URLSearchParams(location.search).get("q")||"";
    $("#search-query-label").textContent=query;
    if(!query.trim()){host.innerHTML='<div class="empty-state">Enter a word or phrase to search schemes and public services.</div>';return;}
    host.innerHTML='<div class="empty-state">Searching published schemes and services…</div>';
    try{
      const term=encodeURIComponent(query);
      const [schemes,services]=await Promise.all([
        fetchAllCatalog(new URL("/api/v3/catalog?type=scheme&q="+term,location.origin)),
        fetchAllCatalog(new URL("/api/v3/catalog?type=service&q="+term,location.origin))
      ]);
      const records=[...schemes.records,...services.records];
      const total=schemes.total+services.total;
      $("#search-count").textContent=records.length+" of "+total+" published result"+(total===1?"":"s");
      host.innerHTML=records.length?records.map(r=>{
        const kind=r.record_type==="scheme"?"Scheme":"Public service";
        const href=(r.record_type==="scheme"?"/scheme/":"/document/")+encodeURIComponent(r.id);
        return '<article class="directory-card"><div class="meta"><span class="pill">'+kind+'</span><span class="pill">'+esc(r.region_id==="india"?"All India":(r.region_id||"").replaceAll("-"," "))+'</span></div><h3>'+esc(r.title)+'</h3><p>'+esc(r.summary||"")+'</p><a href="'+href+'">View details and next steps ↗</a></article>';
      }).join(""):'<div class="empty-state">No published records matched that search. Try a different phrase or browse the scheme and document directories. Only verified catalogue records are shown.</div>';
    }catch(_){host.innerHTML='<div class="empty-state">Search is temporarily unavailable. Please try again.</div>';}
  }
  async function loadDirectory(kind) {
    const host = $("#directory-results");
    if (!host) return;
    const params = new URLSearchParams(location.search);
    const query = params.get("q") || "";
    const category = params.get("category") || "";
    const region = params.get("region") || "";
    const search = $("#directory-search"), filter = $("#directory-region");
    if (search) search.value = query;
    if (filter) filter.value = region;
    const endpoint = kind === "schemes" ? "/api/v3/catalog?type=scheme" : "/api/v3/catalog?type=service";
    const url = new URL(endpoint,location.origin);
    if (query) url.searchParams.set("q",query);
    if (category) url.searchParams.set("category",category);
    if (region) url.searchParams.set("region",region);
    host.innerHTML = '<div class="empty-state">Loading the published catalogue…</div>';
    try {
      const data = await fetchAllCatalog(url);
      const records = data.records || [];
      $("#directory-count").textContent = records.length ? records.length+" of "+data.total+" published "+(kind==="schemes"?"schemes":"services") : "No published records";
      if (!records.length) {
        host.innerHTML = '<div class="empty-state"><b>Nothing published here yet.</b><br>We are careful not to display unverified catalogue entries. Try another search or visit an official government directory below.</div>';
        return;
      }
      host.innerHTML = records.map(record => {
        const title = esc(record.title), summary = esc(record.summary || ""), regionName = esc(record.region_id === "india" ? "All India" : record.region_id.replaceAll("-"," "));
        const href = (kind==="schemes"?"/scheme/":"/document/")+encodeURIComponent(record.id);
        return '<article class="directory-card"><div class="meta"><span class="pill">'+regionName+'</span><span class="pill">'+esc(record.category||"Public service")+'</span></div><h3>'+title+'</h3><p>'+summary+'</p><a href="'+href+'">View details and steps ↗</a></article>';
      }).join("");
    } catch (error) {
      host.innerHTML = '<div class="empty-state">We could not load the catalogue. Please check your connection and try again.</div>';
    }
  }
  async function loadOfficialRoutes() {
    const host = $("#official-route-results");
    if (!host) return;
    const region = new URLSearchParams(location.search).get("region") || "";
    const url = new URL("/api/v3/official-routes", location.origin);
    if (region) url.searchParams.set("region", region);
    host.innerHTML = '<div class="empty-state">Loading official portal routes…</div>';
    try {
      const response = await fetch(url);
      if (!response.ok) throw new Error("Official routes unavailable");
      const data = await response.json();
      const records = data.records || [];
      if (!records.length) {
        host.innerHTML = '<div class="empty-state">No portal shortcut is currently listed for this filter. Browse the official directories below.</div>';
        return;
      }
      host.innerHTML = records.map(record => {
        const regionName = record.region_id === "india" ? "Central Government" : esc(record.region_id.replaceAll("-", " "));
        const portal = safeUrl(record.application_url || record.official_url);
        const source = (record.sources || [])[0];
        return '<article class="directory-card official-route-card">' +
          '<div class="meta"><span class="pill">Official portal route</span><span class="pill">' + regionName + '</span></div>' +
          '<h3>' + esc(record.title) + '</h3><p>' + esc(record.summary || "") + '</p>' +
          '<p class="route-note">' + esc(record.portal_note || "Confirm current requirements with the responsible authority.") + '</p>' +
          '<a href="/document/' + encodeURIComponent(record.id) + '">View guidance and checklist ↗</a>' +
          '<a href="' + portal + '" target="_blank" rel="noopener noreferrer">Open official portal ↗</a>' +
          (source ? '<p class="route-source">Source: ' + esc(source.publisher || "") + '</p>' : '') +
        '</article>';
      }).join("");
    } catch (_) {
      host.innerHTML = '<div class="empty-state">Official portal shortcuts could not be loaded. Please try again.</div>';
    }
  }
  const filterForm = $("#directory-filter");
  if (filterForm) filterForm.addEventListener("submit",event=>{
    event.preventDefault();
    const kind = document.body.dataset.page;
    const params = new URLSearchParams();
    const q = $("#directory-search")?.value.trim();
    const region = $("#directory-region")?.value;
    if(q) params.set("q",q); if(region) params.set("region",region);
    location.href="/"+kind+(params.toString()?"?"+params:"");
  });
  async function loadRecord() {
    const host=$("#record-content"); if(!host)return;
    const id=decodeURIComponent(location.pathname.split("/").filter(Boolean).pop()||"");
    try {
      const response=await fetch("/api/v3/catalog/"+encodeURIComponent(id));
      if(!response.ok)throw new Error("Record not found");
      const r=await response.json();
      document.title=(r.title||"Service details")+" — JanSetu";
      $("#record-title").textContent=r.title||"Service details";
      $("#record-summary").textContent=r.summary||"";
      let progress = {};
      const progressKey = "jansetu-progress:" + id;
      try { progress = JSON.parse(localStorage.getItem(progressKey) || "{}") || {}; } catch (_) {}
      const checklist = (items, group) => {
        if (!Array.isArray(items) || !items.length) return '<p>Information not available in this published record.</p>';
        const completed = Array.isArray(progress[group]) ? progress[group] : [];
        const rows = items.map((item, index) => {
          const label = typeof item === "string" ? item : (item.label || item.description || JSON.stringify(item));
          const checked = completed.includes(index) ? " checked" : "";
          return '<li class="checklist-row"><label><input type="checkbox" data-checklist-group="' + group + '" data-checklist-index="' + index + '"' + checked + '><span>' + esc(label) + '</span></label></li>';
        }).join("");
        const count = completed.length;
        return '<div class="checklist" data-checklist="' + group + '"><p class="checklist-progress" aria-live="polite">' + count + ' of ' + items.length + ' completed on this device</p><ul class="checklist-items">' + rows + '</ul></div>';
      };
      const sources=(r.sources||[]).map(s=>'<p><a class="text-link" href="'+safeUrl(s.url)+'" target="_blank" rel="noopener noreferrer">'+esc(s.title||"Official source")+' ↗</a> <small>'+esc(s.publisher||"")+'</small></p>').join("");
      host.innerHTML='<section class="content-card"><div class="meta"><span class="pill">'+esc(r.scope||"")+'</span><span class="pill">'+esc(r.category||"")+'</span>'+(r.guide_status?'<span class="pill">Portal route only</span>':'')+'</div><h2>About this '+(r.record_type==="scheme"?"scheme":"service")+'</h2><p>'+esc(r.summary||"")+'</p><p><b>Department:</b> '+esc(r.department||"Not specified")+'</p><p><b>Last checked:</b> '+esc(r.last_verified||"Date not provided")+'</p>'+(r.portal_note?'<p class="field-hint">'+esc(r.portal_note)+'</p>':'')+'</section><section class="content-card"><h2>Who may be eligible?</h2>'+(Array.isArray(r.eligibility)&&r.eligibility.length?'<ul>'+r.eligibility.map(item=>'<li>'+esc(typeof item==="string"?item:(item.label||item.description||JSON.stringify(item)))+'</li>').join("")+'</ul>':'<p>Information not available in this published record.</p>')+'</section><section class="content-card"><h2>Documents to prepare</h2>'+checklist(r.documents,"documents")+'</section><section class="content-card"><h2>Application steps</h2>'+checklist(r.steps,"steps")+'</section><section class="content-card"><h2>Official information</h2>'+sources+(r.official_url?'<p><a class="button button-primary" href="'+safeUrl(r.official_url)+'" target="_blank" rel="noopener noreferrer">Visit official information ↗</a></p>':'')+(r.application_url?'<p><a class="button button-primary" href="'+safeUrl(r.application_url)+'" target="_blank" rel="noopener noreferrer">Continue to official service ↗</a></p>':'')+'</section><p class="field-hint">JanSetu provides independent guidance, not an official eligibility decision. Confirm current requirements with the responsible department before applying. Checklist progress is stored only in this browser on this device; it does not confirm that an external application was submitted.</p>';
      host.querySelectorAll("[data-checklist-group]").forEach(input => input.addEventListener("change", () => {
        const group = input.dataset.checklistGroup;
        const checks = [...host.querySelectorAll('[data-checklist-group="' + group + '"]')];
        const done = checks.filter(item => item.checked).map(item => Number(item.dataset.checklistIndex));
        progress[group] = done;
        try { localStorage.setItem(progressKey, JSON.stringify(progress)); } catch (_) {}
        const meter = host.querySelector('[data-checklist="' + group + '"] .checklist-progress');
        if (meter) meter.textContent = done.length + " of " + checks.length + " completed on this device";
      }));
    } catch (_) {
      host.innerHTML='<div class="empty-state">This item is unavailable. It may not yet be published or may have been withdrawn for review. <a href="/'+(location.pathname.startsWith("/scheme/")?"schemes":"documents")+'">Return to the directory</a>.</div>';
    }
  }
  async function loadGuides() {
    const host=$("#guides-results"); if(!host)return;
    try {
      const [schemes,services]=await Promise.all([
        fetch("/api/v3/catalog?type=scheme&limit=100").then(r=>r.json()),
        fetch("/api/v3/catalog?type=service&limit=100").then(r=>r.json())
      ]);
      const items=[...(schemes.records||[]),...(services.records||[])];
      host.innerHTML=items.length?items.map(r=>'<article class="directory-card"><h3>'+esc(r.title)+'</h3><p>'+esc(r.summary||"")+'</p><a href="'+(r.record_type==="scheme"?"/scheme/":"/document/")+encodeURIComponent(r.id)+'">Read the guide ↗</a></article>').join(""):'<div class="empty-state">Guides will appear here as verified service information is published.</div>';
    }catch(_){host.innerHTML='<div class="empty-state">Guides could not be loaded right now.</div>'}
  }
  function setupContactForm(){
    const form=$("#contact-form"), status=$("#contact-status"); if(!form||!status)return;
    form.addEventListener("submit",async event=>{
      event.preventDefault(); if(!form.reportValidity())return;
      const button=form.querySelector("button[type=submit]"), original=button.textContent;
      button.disabled=true;button.textContent="Sending…";status.className="form-status";status.textContent="Sending your message securely…";
      const payload=Object.fromEntries(new FormData(form).entries());
      try{
        const response=await fetch("/api/contact",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});
        const data=await response.json().catch(()=>({}));
        if(!response.ok)throw new Error(data.detail||"Your message could not be sent. Please try again later.");
        form.reset();status.className="form-status success";status.textContent="Thank you. Your message has been sent.";
      }catch(error){status.className="form-status error";status.textContent=error.message||"Something went wrong. Please try again."}
      finally{button.disabled=false;button.textContent=original}
    });
  }
  function safeUrl(value){try{const u=new URL(value);return u.protocol==="https:"?u.href:"#"}catch(_){return "#"}}
  function esc(value){return String(value??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]))}
})();