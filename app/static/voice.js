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
  en:{unsupported:"Voice input is not available in this browser. You can type your question.",listening:"Listening… speak now.",error:"Microphone or speech recognition was unavailable. You can type instead.",thinking:"Searching verified government scheme and service records…"},
  kn:{unsupported:"ಈ ಬ್ರೌಸರ್‌ನಲ್ಲಿ ಧ್ವನಿ ಇನ್‌ಪುಟ್ ಲಭ್ಯವಿಲ್ಲ. ನೀವು ಪ್ರಶ್ನೆಯನ್ನು ಟೈಪ್ ಮಾಡಬಹುದು.",listening:"ಕೇಳಲಾಗುತ್ತಿದೆ… ಈಗ ಮಾತನಾಡಿ.",error:"ಮೈಕ್ರೊಫೋನ್ ಅಥವಾ ಧ್ವನಿ ಗುರುತಿಸುವಿಕೆ ಲಭ್ಯವಿಲ್ಲ. ಬದಲಾಗಿ ಟೈಪ್ ಮಾಡಿ.",thinking:"ಪರಿಶೀಲಿತ ಸರ್ಕಾರಿ ಯೋಜನೆ ಮತ್ತು ಸೇವಾ ದಾಖಲೆಗಳನ್ನು ಹುಡುಕಲಾಗುತ್ತಿದೆ…"},
  hi:{unsupported:"इस ब्राउज़र में आवाज़ इनपुट उपलब्ध नहीं है। आप अपना प्रश्न टाइप कर सकते हैं।",listening:"सुन रहा है… अब बोलें।",error:"माइक्रोफ़ोन या वाक् पहचान उपलब्ध नहीं है। आप टाइप कर सकते हैं।",thinking:"सत्यापित सरकारी योजना और सेवा रिकॉर्ड खोजे जा रहे हैं…"}
};
function currentVoiceLanguage(){return document.querySelector("#lang")?.value || "en";}

function renderAssistantSources(sources){
  assistantSources.replaceChildren();
  (sources || []).forEach(source => {
    let parsed;
    try { parsed = new URL(source.url); } catch (error) { return; }
    if (parsed.protocol !== "https:") return;
    const link = document.createElement("a");
    link.className = "source";
    link.href = parsed.href;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    link.textContent = (source.title || source.name || source.publisher || "Official source") + " ↗";
    assistantSources.append(link);
  });
}

async function askJanSethu(query){
  const language=currentVoiceLanguage();
  if(!query || query.trim().length<2)return;
  assistantAnswer.textContent=voiceMessages[language].thinking;
  assistantSources.replaceChildren();
  speakAnswerButton.hidden=true;
  try{
    const regionId = assistantRegion?.value || null;
    const response=await fetch("/api/v3/assistant",{
      method:"POST",
      headers:{"Content-Type":"application/json"},
      body:JSON.stringify({query,language,region_id:regionId,district_id:assistantDistrict?.value || null})
    });
    const data=await response.json().catch(()=>({}));
    if(!response.ok)throw new Error(data.detail || "assistant request failed");
    lastAssistantAnswer=data.answer || "No answer is available from the verified catalogue yet.";
    assistantAnswer.textContent=lastAssistantAnswer;
    renderAssistantSources(data.sources || []);
    if (data.needs_clarification && data.clarification_question) {
      voiceStatus.textContent=data.clarification_question;
      if (data.region_options?.length && assistantRegion) {
        const matching = data.region_options[0];
        const regionOption = Array.from(assistantRegion.options).find(option => option.value === matching.id);
        if (regionOption && !assistantRegion.value) {
          assistantRegion.value = matching.id;
          assistantRegion.dispatchEvent(new Event("change"));
          voiceStatus.textContent += " I selected the detected region; ask again to continue.";
        }
      }
      if (data.district_options?.length && assistantDistrict) {
        const options = data.district_options;
        const current = assistantDistrict.value;
        assistantDistrict.replaceChildren();
        const placeholder = document.createElement("option");
        placeholder.value = "";
        placeholder.textContent = "Choose your district";
        assistantDistrict.append(placeholder);
        options.forEach(option => {
          const element = document.createElement("option");
          element.value = option.id;
          element.textContent = option.name;
          assistantDistrict.append(element);
        });
        assistantDistrict.disabled = false;
        if (current && options.some(option => option.id === current)) assistantDistrict.value = current;
        voiceStatus.textContent += " Choose your district above and ask again.";
      }
    } else {
      voiceStatus.textContent="";
    }
    speakAnswerButton.hidden=!lastAssistantAnswer;
  }catch(error){
    assistantAnswer.textContent=error.message || voiceMessages[language].error;
  }
}
assistantForm.addEventListener("submit",event=>{event.preventDefault();askJanSethu(assistantQuery.value);});
speakAnswerButton.addEventListener("click",()=>{
  if(!lastAssistantAnswer || !("speechSynthesis" in window))return;
  const utterance=new SpeechSynthesisUtterance(lastAssistantAnswer);
  utterance.lang={en:"en-IN",kn:"kn-IN",hi:"hi-IN"}[currentVoiceLanguage()];
  window.speechSynthesis.cancel();
  window.speechSynthesis.speak(utterance);
});
voiceButton.addEventListener("click",()=>{
  const Recognition=window.SpeechRecognition || window.webkitSpeechRecognition;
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
      const transcript=event.results?.[0]?.[0]?.transcript || "";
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
