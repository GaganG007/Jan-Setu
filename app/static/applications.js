(() => {
  "use strict";
  const KEY = "jansetu:application-journeys:v1";
  const LANG_KEY = "jansetu-language";
  const $ = (selector, root=document) => root.querySelector(selector);
  const labels = {
    en: {
      title:"My application journeys", intro:"Keep every scheme or service application organised. Your journeys are saved only in this browser.",
      newTitle:"Start a journey", name:"Scheme or service name", kind:"Type", scheme:"Scheme", service:"Public service",
      region:"Where are you applying?", central:"Central / All India", karnataka:"Karnataka", other:"Other State / UT",
      portal:"Official application link (optional)", start:"Started on", target:"Target date (optional)", create:"Create journey",
      search:"Search your journeys", all:"All statuses", saved:"Saved", preparing:"Preparing", ready:"Ready to apply",
      submitted:"Submitted (self-reported)", processing:"Under process (self-reported)", completed:"Completed (self-reported)",
      documents:"Documents", steps:"Application steps", note:"Private notes (stored on this device)", saveNote:"Notes save automatically",
      openGuide:"Open JanSetu guide", official:"Continue on official portal", remove:"Delete journey",
      empty:"No journeys yet. Save a scheme or service guide, or create a journey above.",
      device:"Device-only storage. Clearing this browser's site data will remove these journeys. Do not store Aadhaar/PAN numbers, passwords, OTPs or sensitive document details here.",
      disclaimer:"Statuses are your own updates. JanSetu does not read external portal submissions or confirm government application status.",
      progress:"complete", export:"Export backup", import:"Import backup", imported:"Backup imported", savedToast:"Added to My Applications",
      missing:"Enter a name to create a journey.", invalidUrl:"Use an HTTPS official portal link.", deleted:"Journey deleted.",
      guideSource:"Last verified source", selfReport:"Self-reported", created:"Created", none:"Not provided"
    },
    kn: {
      title:"ನನ್ನ ಅರ್ಜಿ ಪ್ರಯಾಣಗಳು", intro:"ಪ್ರತಿ ಯೋಜನೆ ಅಥವಾ ಸೇವೆಯ ಅರ್ಜಿಯನ್ನು ವ್ಯವಸ್ಥಿತವಾಗಿ ನಿರ್ವಹಿಸಿ. ನಿಮ್ಮ ಪ್ರಯಾಣಗಳು ಈ ಬ್ರೌಸರ್‌ನಲ್ಲೇ ಉಳಿಯುತ್ತವೆ.",
      newTitle:"ಹೊಸ ಪ್ರಯಾಣ ಪ್ರಾರಂಭಿಸಿ", name:"ಯೋಜನೆ ಅಥವಾ ಸೇವೆಯ ಹೆಸರು", kind:"ಪ್ರಕಾರ", scheme:"ಯೋಜನೆ", service:"ಸಾರ್ವಜನಿಕ ಸೇವೆ",
      region:"ಯಾವ ಸ್ಥಳದಲ್ಲಿ ಅರ್ಜಿ ಸಲ್ಲಿಸುತ್ತೀರಿ?", central:"ಕೇಂದ್ರ / ಭಾರತಾದ್ಯಂತ", karnataka:"ಕರ್ನಾಟಕ", other:"ಇತರೆ ರಾಜ್ಯ / ಕೇಂದ್ರಾಡಳಿತ ಪ್ರದೇಶ",
      portal:"ಅಧಿಕೃತ ಅರ್ಜಿ ಲಿಂಕ್ (ಐಚ್ಛಿಕ)", start:"ಪ್ರಾರಂಭ ದಿನಾಂಕ", target:"ಗುರಿ ದಿನಾಂಕ (ಐಚ್ಛಿಕ)", create:"ಪ್ರಯಾಣ ರಚಿಸಿ",
      search:"ನಿಮ್ಮ ಪ್ರಯಾಣಗಳನ್ನು ಹುಡುಕಿ", all:"ಎಲ್ಲಾ ಸ್ಥಿತಿಗಳು", saved:"ಉಳಿಸಲಾಗಿದೆ", preparing:"ಸಿದ್ಧತೆ ನಡೆಯುತ್ತಿದೆ", ready:"ಅರ್ಜಿ ಸಲ್ಲಿಸಲು ಸಿದ್ಧ",
      submitted:"ಸಲ್ಲಿಸಲಾಗಿದೆ (ನೀವೇ ದಾಖಲಿಸಿದ)", processing:"ಪ್ರಕ್ರಿಯೆಯಲ್ಲಿ (ನೀವೇ ದಾಖಲಿಸಿದ)", completed:"ಪೂರ್ಣಗೊಂಡಿದೆ (ನೀವೇ ದಾಖಲಿಸಿದ)",
      documents:"ದಾಖಲೆಗಳು", steps:"ಅರ್ಜಿ ಹಂತಗಳು", note:"ಖಾಸಗಿ ಟಿಪ್ಪಣಿಗಳು (ಈ ಸಾಧನದಲ್ಲೇ ಉಳಿಯುತ್ತವೆ)", saveNote:"ಟಿಪ್ಪಣಿಗಳು ಸ್ವಯಂಚಾಲಿತವಾಗಿ ಉಳಿಯುತ್ತವೆ",
      openGuide:"JanSetu ಮಾರ್ಗದರ್ಶಿ ತೆರೆಯಿರಿ", official:"ಅಧಿಕೃತ ಪೋರ್ಟಲ್‌ನಲ್ಲಿ ಮುಂದುವರಿಸಿ", remove:"ಪ್ರಯಾಣ ಅಳಿಸಿ",
      empty:"ಇನ್ನೂ ಯಾವುದೇ ಪ್ರಯಾಣಗಳಿಲ್ಲ. ಮಾರ್ಗದರ್ಶಿಯನ್ನು ಉಳಿಸಿ ಅಥವಾ ಮೇಲಿನಿಂದ ಹೊಸ ಪ್ರಯಾಣ ರಚಿಸಿ.",
      device:"ಈ ಸಾಧನದಲ್ಲಷ್ಟೇ ಸಂಗ್ರಹಣೆ. ಬ್ರೌಸರ್‌ನ ಸೈಟ್ ಡೇಟಾವನ್ನು ಅಳಿಸಿದರೆ ಪ್ರಯಾಣಗಳೂ ಅಳಿಯುತ್ತವೆ. ಆಧಾರ್/PAN ಸಂಖ್ಯೆ, ಪಾಸ್‌ವರ್ಡ್, OTP ಅಥವಾ ಸೂಕ್ಷ್ಮ ದಾಖಲೆ ವಿವರಗಳನ್ನು ಇಲ್ಲಿ ಉಳಿಸಬೇಡಿ.",
      disclaimer:"ಸ್ಥಿತಿಗಳು ನಿಮ್ಮ ಸ್ವಂತ ದಾಖಲಾತಿಗಳು. JanSetu ಬೇರೆ ಪೋರ್ಟಲ್‌ನ ಸಲ್ಲಿಕೆಯನ್ನು ಓದುವುದಿಲ್ಲ ಅಥವಾ ಸರ್ಕಾರಿ ಅರ್ಜಿ ಸ್ಥಿತಿಯನ್ನು ದೃಢೀಕರಿಸುವುದಿಲ್ಲ.",
      progress:"ಪೂರ್ಣ", export:"ಬ್ಯಾಕಪ್ ರಫ್ತು", import:"ಬ್ಯಾಕಪ್ ಆಮದು", imported:"ಬ್ಯಾಕಪ್ ಆಮದು ಮಾಡಲಾಗಿದೆ", savedToast:"ನನ್ನ ಅರ್ಜಿಗಳಿಗೆ ಸೇರಿಸಲಾಗಿದೆ",
      missing:"ಪ್ರಯಾಣ ರಚಿಸಲು ಹೆಸರನ್ನು ನಮೂದಿಸಿ.", invalidUrl:"HTTPS ಅಧಿಕೃತ ಪೋರ್ಟಲ್ ಲಿಂಕ್ ಬಳಸಿ.", deleted:"ಪ್ರಯಾಣ ಅಳಿಸಲಾಗಿದೆ.",
      guideSource:"ಕೊನೆಯದಾಗಿ ಪರಿಶೀಲಿಸಿದ ಮೂಲ", selfReport:"ನೀವೇ ದಾಖಲಿಸಿದ", created:"ರಚಿಸಲಾಗಿದೆ", none:"ನಮೂದಿಸಿಲ್ಲ"
    },
    hi: {
      title:"मेरी आवेदन यात्राएँ", intro:"हर योजना या सेवा के आवेदन को व्यवस्थित रखें। आपकी यात्राएँ केवल इसी ब्राउज़र में सहेजी जाती हैं।",
      newTitle:"नई यात्रा शुरू करें", name:"योजना या सेवा का नाम", kind:"प्रकार", scheme:"योजना", service:"सार्वजनिक सेवा",
      region:"आप कहाँ आवेदन कर रहे हैं?", central:"केंद्र / पूरे भारत में", karnataka:"कर्नाटक", other:"अन्य राज्य / केंद्रशासित प्रदेश",
      portal:"आधिकारिक आवेदन लिंक (वैकल्पिक)", start:"शुरू करने की तारीख", target:"लक्ष्य तारीख (वैकल्पिक)", create:"यात्रा बनाएँ",
      search:"अपनी यात्राएँ खोजें", all:"सभी स्थितियाँ", saved:"सहेजा गया", preparing:"तैयारी जारी", ready:"आवेदन के लिए तैयार",
      submitted:"जमा किया (स्वयं दर्ज)", processing:"प्रक्रिया में (स्वयं दर्ज)", completed:"पूरा हुआ (स्वयं दर्ज)",
      documents:"दस्तावेज़", steps:"आवेदन के चरण", note:"निजी नोट्स (इसी डिवाइस पर सहेजे जाते हैं)", saveNote:"नोट अपने आप सहेजे जाते हैं",
      openGuide:"JanSetu मार्गदर्शिका खोलें", official:"आधिकारिक पोर्टल पर जारी रखें", remove:"यात्रा हटाएँ",
      empty:"अभी कोई यात्रा नहीं है। किसी योजना/सेवा की मार्गदर्शिका सहेजें या ऊपर नई यात्रा बनाएँ।",
      device:"केवल इस डिवाइस पर संग्रहण। ब्राउज़र का साइट डेटा हटाने पर यात्राएँ मिट जाएँगी। यहाँ आधार/PAN नंबर, पासवर्ड, OTP या संवेदनशील दस्तावेज़ विवरण न रखें।",
      disclaimer:"स्थितियाँ आपके स्वयं के अपडेट हैं। JanSetu बाहरी पोर्टल पर जमा किए गए आवेदन को नहीं पढ़ता और सरकारी स्थिति की पुष्टि नहीं करता।",
      progress:"पूर्ण", export:"बैकअप निर्यात", import:"बैकअप आयात", imported:"बैकअप आयात हुआ", savedToast:"मेरे आवेदनों में जोड़ा गया",
      missing:"यात्रा बनाने के लिए नाम दर्ज करें।", invalidUrl:"HTTPS आधिकारिक पोर्टल लिंक दर्ज करें।", deleted:"यात्रा हटाई गई।",
      guideSource:"अंतिम सत्यापित स्रोत", selfReport:"स्वयं दर्ज", created:"बनाया गया", none:"उपलब्ध नहीं"
    }
  };
  const statusKeys = ["saved","preparing","ready","submitted","processing","completed"];
  function lang(){ return (localStorage.getItem(LANG_KEY) || $("#lang")?.value || "en"); }
  function t(key){ return (labels[lang()] || labels.en)[key] || labels.en[key] || key; }
  function escapeHtml(value){ return String(value == null ? "" : value).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c])); }
  function safeHttps(value){
    try { const url = new URL(value); return url.protocol === "https:" ? url.href : ""; } catch (_) { return ""; }
  }
  function read(){
    try {
      const data = JSON.parse(localStorage.getItem(KEY) || "[]");
      return Array.isArray(data) ? data.filter(item => item && typeof item.id==="string" && typeof item.title==="string") : [];
    } catch (_) { return []; }
  }
  function write(data){ localStorage.setItem(KEY, JSON.stringify(data)); }
  function makeId(){
    return (window.crypto && crypto.randomUUID) ? crypto.randomUUID() : ("j-" + Date.now().toString(36) + "-" + Math.random().toString(36).slice(2,10));
  }
  function addJourney(record, extras){
    const list=read();
    const journey={
      id:makeId(), recordId:record.id || null, recordType:record.record_type || "service",
      title:record.title || "Untitled journey", scope:record.scope || "unknown",
      regionId:record.region_id || "india", category:record.category || "",
      officialUrl:safeHttps(record.application_url || record.official_url || ""),
      sources:Array.isArray(record.sources)?record.sources.filter(s=>s&&safeHttps(s.url)).map(s=>({title:s.title||"Official source",publisher:s.publisher||"",url:safeHttps(s.url)})):[],
      lastVerified:record.last_verified || record.source_checked_on || null,
      guideStatus:record.guide_status || "verified_record",
      documents:Array.isArray(record.documents)?record.documents.map(x=>typeof x==="string"?x:(x.label||x.description||JSON.stringify(x))):[],
      steps:Array.isArray(record.steps)?record.steps.map(x=>typeof x==="string"?x:(x.label||x.description||JSON.stringify(x))):[],
      completedDocuments:[], completedSteps:[], status:"saved",
      startDate:(extras&&extras.startDate)||new Date().toISOString().slice(0,10),
      targetDate:(extras&&extras.targetDate)||"", notes:"",
      createdAt:new Date().toISOString(), updatedAt:new Date().toISOString()
    };
    list.unshift(journey); write(list); return journey;
  }
  function update(id, patch){
    const list=read(); const index=list.findIndex(x=>x.id===id); if(index<0)return;
    Object.assign(list[index],patch,{updatedAt:new Date().toISOString()}); write(list);
  }
  function progressMarkup(items, checked, kind, id){
    if(!items.length) return '<p class="journey-empty-hint">'+escapeHtml(t("none"))+'</p>';
    const rows=items.map((name,index)=>{
      const yes=checked.includes(index)?" checked":"";
      return '<label class="journey-check"><input type="checkbox" data-journey-check="'+kind+'" data-id="'+escapeHtml(id)+'" data-index="'+index+'"'+yes+'><span>'+escapeHtml(name)+'</span></label>';
    }).join("");
    const count=checked.length;
    return '<div class="journey-checklist" data-progress="'+kind+'" data-id="'+escapeHtml(id)+'"><p class="journey-progress-text">'+count+' / '+items.length+' '+escapeHtml(t("progress"))+'</p><div class="journey-progress-track"><span style="width:'+Math.round(count/items.length*100)+'%"></span></div><div class="journey-check-list">'+rows+'</div></div>';
  }
  function render(){
    const root=$("#applications-app"); if(!root)return;
    const list=read(); const filter=$("#journey-filter")?.value || "all";
    const query=($("#journey-search")?.value || "").trim().toLowerCase();
    const shown=list.filter(item=>(filter==="all"||item.status===filter) && (!query || (item.title+" "+item.regionId+" "+item.scope).toLowerCase().includes(query)));
    const countLabel=lang()==="kn"?"ಒಟ್ಟು ಪ್ರಯಾಣಗಳು":lang()==="hi"?"कुल यात्राएँ":"Total journeys";
    root.querySelector("#journey-count").textContent=countLabel+": "+list.length;
    const host=root.querySelector("#journey-list");
    host.innerHTML=shown.length?shown.map(item=>{
      const status=labels[lang()] || labels.en;
      const stage=status[item.status] || status.saved;
      const guide=item.recordId ? ((item.recordType==="scheme"?"/scheme/":"/document/")+encodeURIComponent(item.recordId)) : "";
      const doneDocs=item.completedDocuments.length, doneSteps=item.completedSteps.length;
      const total=item.documents.length+item.steps.length, done=doneDocs+doneSteps;
      const source=item.sources.length?'<a href="'+safeHttps(item.sources[0].url)+'" target="_blank" rel="noopener noreferrer">'+escapeHtml(t("guideSource"))+' ↗</a>':"";
      return '<article class="journey-card" data-card-id="'+escapeHtml(item.id)+'">'+
        '<div class="journey-card-head"><div><div class="meta"><span class="pill">'+escapeHtml(item.scope==="central"?"Central":item.scope==="state"?"Karnataka":item.scope)+'</span><span class="pill">'+escapeHtml(item.recordType==="scheme"?t("scheme"):t("service"))+'</span></div><h2>'+escapeHtml(item.title)+'</h2><p class="journey-subtitle">'+escapeHtml(item.regionId==="india"?"All India":item.regionId.replaceAll("-"," "))+' · '+escapeHtml(t("created"))+' '+escapeHtml(item.createdAt.slice(0,10))+'</p></div><span class="journey-stage">'+escapeHtml(stage)+'</span></div>'+
        '<div class="journey-card-meta"><span>'+done+' / '+total+' '+escapeHtml(t("progress"))+'</span>'+source+'</div>'+
        '<div class="journey-card-actions">'+(guide?'<a class="button button-secondary" href="'+guide+'">'+escapeHtml(t("openGuide"))+'</a>':"")+(item.officialUrl?'<a class="button button-primary" href="'+safeHttps(item.officialUrl)+'" target="_blank" rel="noopener noreferrer">'+escapeHtml(t("official"))+' ↗</a>':"")+'</div>'+
        '<details class="journey-details"><summary>'+escapeHtml(t("documents"))+' ('+doneDocs+'/'+item.documents.length+') · '+escapeHtml(t("steps"))+' ('+doneSteps+'/'+item.steps.length+')</summary>'+
        '<div class="journey-detail-grid"><section><h3>'+escapeHtml(t("documents"))+'</h3>'+progressMarkup(item.documents,item.completedDocuments,"documents",item.id)+'</section><section><h3>'+escapeHtml(t("steps"))+'</h3>'+progressMarkup(item.steps,item.completedSteps,"steps",item.id)+'</section></div></details>'+
        '<div class="journey-edit-grid"><label>'+escapeHtml(t("kind"))+'<select data-field="status" data-id="'+escapeHtml(item.id)+'">'+statusKeys.map(key=>'<option value="'+key+'"'+(item.status===key?" selected":"")+'>'+escapeHtml(status[key])+'</option>').join("")+'</select></label>'+
        '<label>'+escapeHtml(t("start"))+'<input type="date" data-field="startDate" data-id="'+escapeHtml(item.id)+'" value="'+escapeHtml(item.startDate)+'"></label>'+
        '<label>'+escapeHtml(t("target"))+'<input type="date" data-field="targetDate" data-id="'+escapeHtml(item.id)+'" value="'+escapeHtml(item.targetDate)+'"></label></div>'+
        '<label class="journey-notes">'+escapeHtml(t("note"))+'<textarea rows="2" maxlength="3000" data-field="notes" data-id="'+escapeHtml(item.id)+'" placeholder="'+escapeHtml(t("saveNote"))+'">'+escapeHtml(item.notes)+'</textarea><small>'+escapeHtml(t("saveNote"))+'</small></label>'+
        '<div class="journey-footer"><span>'+escapeHtml(t("selfReport"))+'</span><button class="text-button danger" type="button" data-delete="'+escapeHtml(item.id)+'">'+escapeHtml(t("remove"))+'</button></div>'+
        '</article>';
    }).join(""):'<div class="empty-state">'+escapeHtml(list.length?t("none"):t("empty"))+'</div>';
  }
  function renderPage(){
    const root=$("#applications-app"); if(!root)return;
    const L=labels[lang()]||labels.en;
    root.innerHTML=
      '<div class="application-toolbar"><div><p id="journey-count" class="field-hint"></p></div><div class="application-toolbar-actions"><input id="journey-search" type="search" placeholder="'+escapeHtml(L.search)+'" aria-label="'+escapeHtml(L.search)+'"><select id="journey-filter" aria-label="'+escapeHtml(L.all)+'"><option value="all">'+escapeHtml(L.all)+'</option>'+statusKeys.map(k=>'<option value="'+k+'">'+escapeHtml(L[k])+'</option>').join("")+'</select></div></div>'+
      '<section class="content-card journey-create"><div class="section-kicker">APPLICATION MANAGER</div><h2>'+escapeHtml(L.newTitle)+'</h2><form id="journey-create-form" class="journey-create-form">'+
      '<label>'+escapeHtml(L.name)+'<input name="title" maxlength="140" required placeholder="'+escapeHtml(L.name)+'"></label>'+
      '<label>'+escapeHtml(L.kind)+'<select name="recordType"><option value="scheme">'+escapeHtml(L.scheme)+'</option><option value="service">'+escapeHtml(L.service)+'</option></select></label>'+
      '<label>'+escapeHtml(L.region)+'<select name="regionId"><option value="india">'+escapeHtml(L.central)+'</option><option value="karnataka">'+escapeHtml(L.karnataka)+'</option><option value="other">'+escapeHtml(L.other)+'</option></select></label>'+
      '<label>'+escapeHtml(L.portal)+'<input name="officialUrl" type="url" placeholder="https://..."></label>'+
      '<label>'+escapeHtml(L.start)+'<input name="startDate" type="date" value="'+new Date().toISOString().slice(0,10)+'"></label>'+
      '<label>'+escapeHtml(L.target)+'<input name="targetDate" type="date"></label>'+
      '<button class="button button-primary" type="submit">'+escapeHtml(L.create)+' ↗</button><p id="journey-form-status" class="form-status" role="status" aria-live="polite"></p></form></section>'+
      '<div id="journey-list" class="journey-list" aria-live="polite"></div>'+
      '<div class="journey-privacy"><p>'+escapeHtml(L.device)+'</p><p>'+escapeHtml(L.disclaimer)+'</p></div>'+
      '<div class="journey-backups"><button class="button button-secondary" type="button" id="journey-export">'+escapeHtml(L.export)+'</button><label class="button button-secondary" for="journey-import-file">'+escapeHtml(L.import)+'</label><input id="journey-import-file" type="file" accept="application/json,.json" hidden></div>';
    $("#journey-create-form",root).addEventListener("submit",event=>{
      event.preventDefault();
      const data=new FormData(event.currentTarget);
      const title=String(data.get("title")||"").trim();
      const url=String(data.get("officialUrl")||"").trim();
      const status=$("#journey-form-status",root);
      if(!title){status.textContent=L.missing;return;}
      if(url && !safeHttps(url)){status.textContent=L.invalidUrl;return;}
      const regionId=String(data.get("regionId")||"india");
      addJourney({
        id:null,title,record_type:String(data.get("recordType")||"service"),
        scope:regionId==="india"?"central":regionId==="karnataka"?"state":"unknown",
        region_id:regionId==="other"?"other":regionId,application_url:url,
        sources:[],documents:[],steps:[]
      },{startDate:String(data.get("startDate")||""),targetDate:String(data.get("targetDate")||"")});
      event.currentTarget.reset(); render(); $("#journey-form-status",root).textContent=L.savedToast;
    });
    $("#journey-filter",root).addEventListener("change",render);
    $("#journey-search",root).addEventListener("input",render);
    $("#journey-export",root).addEventListener("click",()=>{
      const blob=new Blob([JSON.stringify({format:"jansetu-journeys-v1",exportedAt:new Date().toISOString(),journeys:read()},null,2)],{type:"application/json"});
      const url=URL.createObjectURL(blob); const a=document.createElement("a"); a.href=url; a.download="jansetu-application-journeys.json"; a.click(); URL.revokeObjectURL(url);
    });
    $("#journey-import-file",root).addEventListener("change",async event=>{
      const file=event.target.files && event.target.files[0]; if(!file)return;
      if(file.size>2000000){$("#journey-form-status",root).textContent="Backup is too large.";return;}
      try{
        const parsed=JSON.parse(await file.text()); const incoming=Array.isArray(parsed)?parsed:parsed.journeys;
        if(!Array.isArray(incoming))throw new Error("Invalid backup");
        const clean=incoming.filter(x=>x&&typeof x.title==="string").slice(0,200).map(x=>({
          ...x,id:makeId(),title:x.title.slice(0,140),officialUrl:safeHttps(x.officialUrl||""),
          sources:Array.isArray(x.sources)?x.sources.filter(s=>s&&safeHttps(s.url)):[],
          documents:Array.isArray(x.documents)?x.documents.filter(s=>typeof s==="string"):[],
          steps:Array.isArray(x.steps)?x.steps.filter(s=>typeof s==="string"):[],
          completedDocuments:Array.isArray(x.completedDocuments)?x.completedDocuments:[],
          completedSteps:Array.isArray(x.completedSteps)?x.completedSteps:[],
          status:statusKeys.includes(x.status)?x.status:"saved",notes:typeof x.notes==="string"?x.notes.slice(0,3000):""
        }));
        write([...clean,...read()]); render(); $("#journey-form-status",root).textContent=L.imported;
      }catch(_){$("#journey-form-status",root).textContent="Could not read this backup file.";}
      event.target.value="";
    });
    if(root.dataset.eventsBound!=="true"){
      root.dataset.eventsBound="true";
      root.addEventListener("change",event=>{
      const field=event.target.dataset.field;
      if(field){const item=read().find(x=>x.id===event.target.dataset.id);if(item)update(item.id,{[field]:event.target.value});if(field==="status")render();return;}
      const kind=event.target.dataset.journeyCheck;
      if(kind){
        const id=event.target.dataset.id, index=Number(event.target.dataset.index);
        const item=read().find(x=>x.id===id);if(!item)return;
        const key=kind==="documents"?"completedDocuments":"completedSteps";
        const values=new Set(item[key]||[]);if(event.target.checked)values.add(index);else values.delete(index);
        update(id,{[key]:Array.from(values).sort((a,b)=>a-b)});
        const meter=event.target.closest(".journey-checklist");
        const checked=Array.from(values).length, total=(kind==="documents"?item.documents:item.steps).length;
        const text=meter?.querySelector(".journey-progress-text"); if(text)text.textContent=checked+" / "+total+" "+L.progress;
        const bar=meter?.querySelector(".journey-progress-track span"); if(bar)bar.style.width=(total?Math.round(checked/total*100):0)+"%";
        const card=event.target.closest(".journey-card"); const meta=card?.querySelector(".journey-card-meta span"); if(meta){const fresh=read().find(x=>x.id===id);meta.textContent=(fresh.completedDocuments.length+fresh.completedSteps.length)+" / "+(fresh.documents.length+fresh.steps.length)+" "+L.progress;}
      }
    });
    root.addEventListener("input",event=>{
      const field=event.target.dataset.field;
      if(field==="notes" || field==="targetDate" || field==="startDate"){
        const item=read().find(x=>x.id===event.target.dataset.id); if(item)update(item.id,{[field]:event.target.value});
      }
    });
    root.addEventListener("click",event=>{
      const id=event.target.dataset.delete; if(!id)return;
      if(!window.confirm(lang()==="kn"?"ಈ ಪ್ರಯಾಣವನ್ನು ಅಳಿಸಬೇಕೇ?":lang()==="hi"?"क्या इस यात्रा को हटाएँ?":"Delete this application journey?"))return;
      write(read().filter(x=>x.id!==id));render();
    });
    }
    render();
  }
  async function saveRecordJourney(button){
    const id=button.dataset.recordId; if(!id)return;
    button.disabled=true; const original=button.textContent;
    try{
      const response=await fetch("/api/v3/catalog/"+encodeURIComponent(id));
      if(!response.ok)throw new Error("Guide unavailable");
      const record=await response.json(); addJourney(record);
      button.textContent=t("savedToast"); button.setAttribute("aria-live","polite");
    }catch(_){button.textContent=lang()==="kn"?"ಮಾರ್ಗದರ್ಶಿ ಲಭ್ಯವಿಲ್ಲ":lang()==="hi"?"मार्गदर्शिका उपलब्ध नहीं":"Could not save guide";}
    finally{setTimeout(()=>{button.disabled=false;button.textContent=original;},2200);}
  }
  function init(){
    const select=$("#lang");
    if(select){
      const current=localStorage.getItem(LANG_KEY);
      if(current && labels[current])select.value=current;
      else localStorage.setItem(LANG_KEY,select.value||"en");
      select.addEventListener("change",()=>{localStorage.setItem(LANG_KEY,select.value);if($("#applications-app"))renderPage();});
    }
    const root=$("#applications-app");
    if(root)renderPage();
    const saveButton=$("#save-to-applications");
    if(saveButton)saveButton.addEventListener("click",()=>saveRecordJourney(saveButton));
  }
  if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();