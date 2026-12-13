const voiceButton = document.querySelector("#voice-btn");
const assistantForm = document.querySelector("#assistant-form");
const assistantQuery = document.querySelector("#assistant-query");
const assistantAnswer = document.querySelector("#assistant-answer");
const assistantSources = document.querySelector("#assistant-sources");
const voiceStatus = document.querySelector("#voice-status");
const speakAnswerButton = document.querySelector("#speak-answer");
const assistantRegion = document.querySelector("#assistant-region");
const assistantDistrict = document.querySelector("#assistant-district");
let lastAssistantAnswer = "";
let recognition = null;

const voiceMessages = {
  en:{unsupported:"Voice input is not available in this browser. You can type your question.",listening:"Listening… speak now.",error:"Microphone or speech recognition was unavailable. You can type instead.",thinking:"Searching verified government records…",chooseRegion:"Select your State / UT, then ask again.",chooseDistrict:"Select your district, then ask again."},
  kn:{unsupported:"ಈ ಬ್ರೌಸರ್‌ನಲ್ಲಿ ಧ್ವನಿ ಇನ್‌ಪುಟ್ ಲಭ್ಯವಿಲ್ಲ. ನೀವು ಪ್ರಶ್ನೆಯನ್ನು ಟೈಪ್ ಮಾಡಬಹುದು.",listening:"ಕೇಳಲಾಗುತ್ತಿದೆ… ಈಗ ಮಾತನಾಡಿ.",error:"ಮೈಕ್ರೊಫೋನ್ ಅಥವಾ ಧ್ವನಿ ಗುರುತಿಸುವಿಕೆ ಲಭ್ಯವಿಲ್ಲ. ಬದಲಾಗಿ ಟೈಪ್ ಮಾಡಿ.",thinking:"ಪರಿಶೀಲಿತ ಸರ್ಕಾರಿ ದಾಖಲೆಗಳನ್ನು ಹುಡುಕಲಾಗುತ್ತಿದೆ…",chooseRegion:"ನಿಮ್ಮ ರಾಜ್ಯ/ಕೇಂದ್ರಾಡಳಿತ ಪ್ರದೇಶವನ್ನು ಆಯ್ಕೆ ಮಾಡಿ ಮತ್ತೆ ಕೇಳಿ.",chooseDistrict:"ನಿಮ್ಮ ಜಿಲ್ಲೆಯನ್ನು ಆಯ್ಕೆ ಮಾಡಿ ಮತ್ತೆ ಕೇಳಿ."},
  hi:{unsupported:"इस ब्राउज़र में आवाज़ इनपुट उपलब्ध नहीं है। आप अपना प्रश्न टाइप कर सकते हैं।",listening:"सुन रहा है… अब बोलें।",error:"माइक्रोफ़ोन या वाक् पहचान उपलब्ध नहीं है। आप टाइप कर सकते हैं।",thinking:"सत्यापित सरकारी रिकॉर्ड खोजे जा रहे हैं…",chooseRegion:"अपना राज्य/केंद्र शासित प्रदेश चुनें और फिर पूछें।",chooseDistrict:"अपना जिला चुनें और फिर पूछें।"}
};
function currentVoiceLanguage(){return document.querySelector("#lang")?.value || "en";}
function esc(value){
  return String(value??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
}
function safeHttps(value){
  try{const u=new URL(String(value||""));return u.protocol==="https:"?u.href:"";}
  catch{return "";}
}
async function responseJson(response){
  const data=await response.json().catch(()=>({}));
  if(!response.ok)throw new Error(data.detail||"Request failed");
  return data;
}
async function loadAssistantRegions(){
  if(!assistantRegion)return;
  try{
    const data=await responseJson(await fetch("/api/v3/regions"));
    const items=(data.regions||[]).filter(x=>x.kind==="state"||x.kind==="union_territory");
    assistantRegion.innerHTML="<option value=''>Ask me when location is needed</option>"+
      items.map(x=>"<option value='"+esc(x.id)+"'>"+esc(x.name)+"</option>").join("");
  }catch(error){
    voiceStatus.textContent="State / UT list could not be loaded. You can still ask a Central-scheme question.";
  }
}
async function loadAssistantDistricts(regionId, options){
  if(!assistantDistrict)return;
  assistantDistrict.disabled=true;
  assistantDistrict.innerHTML="<option value=''>"+(regionId?"Loading districts…":"Select State / UT first")+"</option>";
  if(!regionId)return;
  try{
    let items=options;
    if(!items){
      const data=await responseJson(await fetch("/api/v3/districts?region="+encodeURIComponent(regionId)));
      items=data.districts||[];
    }
    assistantDistrict.innerHTML="<option value=''>"+(items.length?"Choose district if applicable":"No verified districts indexed")+"</option>"+
      items.map(x=>"<option value='"+esc(x.id)+"'>"+esc(x.name)+"</option>").join("");
    assistantDistrict.disabled=items.length===0;
  }catch(error){
    assistantDistrict.innerHTML="<option value=''>District list unavailable</option>";
    assistantDistrict.disabled=true;
  }
}
function renderSources(sources){
  assistantSources.replaceChildren();
  (sources||[]).forEach(source=>{
    const url=safeHttps(source.url);
    if(!url)return;
    const link=document.createElement("a");
    link.className="source";
    link.href=url;
    link.target="_blank";
    link.rel="noopener noreferrer";
    link.textContent=(source.title||source.name||source.publisher||"Official government source")+" ↗";
    assistantSources.append(link);
  });
}
async function askJanSethu(query){
  const language=currentVoiceLanguage();
  if(!query||query.trim().length<2)return;
  assistantAnswer.textContent=voiceMessages[language].thinking;
  assistantSources.replaceChildren();
  speakAnswerButton.hidden=true;
  voiceStatus.textContent="";
  try{
    const payload={
      query:query.trim(),
      language,
      region_id:assistantRegion?.value||null,
      district_id:assistantDistrict?.value||null
    };
    const response=await fetch("/api/v3/assistant",{
      method:"POST",headers:{"Content-Type":"application/json"},
      body:JSON.stringify(payload)
    });
    const data=await responseJson(response);
    lastAssistantAnswer=data.answer||"";
    assistantAnswer.textContent=lastAssistantAnswer;
    renderSources(data.sources||[]);
    if(data.needs_clarification){
      if(data.region_options?.length===1&&!assistantRegion.value){
        assistantRegion.value=data.region_options[0].id;
        await loadAssistantDistricts(assistantRegion.value);
      }else if(data.region_options?.length>1&&!assistantRegion.value){
        voiceStatus.textContent=voiceMessages[language].chooseRegion;
      }
      if(data.district_options?.length){
        if(data.district_options.length===1&&!assistantDistrict.value){
          await loadAssistantDistricts(assistantRegion?.value||"",data.district_options);
          assistantDistrict.value=data.district_options[0].id;
        }else{
          await loadAssistantDistricts(assistantRegion?.value||"",data.district_options);
        }
        voiceStatus.textContent=voiceMessages[language].chooseDistrict;
      }else if(data.region_options?.length){
        voiceStatus.textContent=voiceMessages[language].chooseRegion;
      }
    }
    speakAnswerButton.hidden=!lastAssistantAnswer;
  }catch(error){
    assistantAnswer.textContent=error.message||voiceMessages[language].error;
  }
}
assistantForm?.addEventListener("submit",event=>{
  event.preventDefault();
  askJanSethu(assistantQuery.value);
});
document.querySelectorAll("[data-assistant-query]").forEach(button=>{
  button.addEventListener("click",()=>{
    assistantQuery.value=button.dataset.assistantQuery||"";
    askJanSethu(assistantQuery.value);
  });
});
assistantRegion?.addEventListener("change",()=>loadAssistantDistricts(assistantRegion.value));
speakAnswerButton?.addEventListener("click",()=>{
  if(!lastAssistantAnswer||!("speechSynthesis" in window))return;
  const utterance=new SpeechSynthesisUtterance(lastAssistantAnswer);
  utterance.lang={en:"en-IN",kn:"kn-IN",hi:"hi-IN"}[currentVoiceLanguage()];
  window.speechSynthesis.cancel();
  window.speechSynthesis.speak(utterance);
});
voiceButton?.addEventListener("click",()=>{
  const Recognition=window.SpeechRecognition||window.webkitSpeechRecognition;
  const language=currentVoiceLanguage();
  if(!Recognition){voiceStatus.textContent=voiceMessages[language].unsupported;return;}
  try{
    recognition=new Recognition();
    recognition.lang={en:"en-IN",kn:"kn-IN",hi:"hi-IN"}[language];
    recognition.continuous=false;
    recognition.interimResults=false;
    recognition.maxAlternatives=1;
    recognition.onstart=()=>{voiceStatus.textContent=voiceMessages[language].listening;voiceButton.disabled=true;};
    recognition.onresult=event=>{
      const transcript=event.results?.[0]?.[0]?.transcript||"";
      assistantQuery.value=transcript;
      voiceStatus.textContent="";
      askJanSethu(transcript);
    };
    recognition.onerror=()=>{voiceStatus.textContent=voiceMessages[language].error;};
    recognition.onend=()=>{voiceButton.disabled=false;};
    recognition.start();
  }catch(error){
    voiceButton.disabled=false;
    voiceStatus.textContent=voiceMessages[language].error;
  }
});
loadAssistantRegions();
