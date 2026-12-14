const voiceButton = document.querySelector("#voice-btn");
const assistantForm = document.querySelector("#assistant-form");
const assistantQuery = document.querySelector("#assistant-query");
const assistantAnswer = document.querySelector("#assistant-answer");
const assistantSources = document.querySelector("#assistant-sources");
const voiceStatus = document.querySelector("#voice-status");
const speakAnswerButton = document.querySelector("#speak-answer");
let lastAssistantAnswer = "";
let recognition = null;

const voiceMessages = {
  en:{unsupported:"Voice input is not available in this browser. You can type your question.",listening:"Listening… speak now.",error:"Microphone or speech recognition was unavailable. You can type instead.",thinking:"Preparing an answer from scheme sources."},
  kn:{unsupported:"ಈ ಬ್ರೌಸರ್‌ನಲ್ಲಿ ಧ್ವನಿ ಇನ್‌ಪುಟ್ ಲಭ್ಯವಿಲ್ಲ. ನೀವು ಪ್ರಶ್ನೆಯನ್ನು ಟೈಪ್ ಮಾಡಬಹುದು.",listening:"ಕೇಳಲಾಗುತ್ತಿದೆ… ಈಗ ಮಾತನಾಡಿ.",error:"ಮೈಕ್ರೊಫೋನ್ ಅಥವಾ ಧ್ವನಿ ಗುರುತಿಸುವಿಕೆ ಲಭ್ಯವಿಲ್ಲ. ಬದಲಾಗಿ ಟೈಪ್ ಮಾಡಿ.",thinking:"ಯೋಜನಾ ಮೂಲಗಳಿಂದ ಉತ್ತರ ಸಿದ್ಧಪಡಿಸಲಾಗುತ್ತಿದೆ."},
  hi:{unsupported:"इस ब्राउज़र में आवाज़ इनपुट उपलब्ध नहीं है। आप अपना प्रश्न टाइप कर सकते हैं।",listening:"सुन रहा है… अब बोलें।",error:"माइक्रोफ़ोन या वाक् पहचान उपलब्ध नहीं है। आप टाइप कर सकते हैं।",thinking:"योजना स्रोतों से उत्तर तैयार किया जा रहा है।"}
};
function currentVoiceLanguage(){return document.querySelector("#lang")?.value || "en";}
async function askJanSethu(query){
  const language=currentVoiceLanguage();
  if(!query || query.trim().length<2)return;
  assistantAnswer.textContent=voiceMessages[language].thinking;
  assistantSources.innerHTML="";
  speakAnswerButton.hidden=true;
  try{
    const response=await fetch("/api/v3/assistant",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({query,language})});
    if(!response.ok)throw new Error("assistant request failed");
    const data=await response.json();
    lastAssistantAnswer=data.answer || "";
    assistantAnswer.textContent=lastAssistantAnswer;
    assistantSources.innerHTML=(data.sources||[]).map(source=>{
      const url=safeSourceUrl(source.url);
      const title=escapeHtml(source.title || source.name || "Official source");
      const publisher=source.publisher ? "<small>"+escapeHtml(source.publisher)+"</small>" : "";
      return "<a class='source' target='_blank' rel='noopener noreferrer' href='"+escapeHtml(url)+"'>"+title+publisher+" ↗</a>";
    }).join("");
    speakAnswerButton.hidden=!lastAssistantAnswer;
  }catch(error){
    assistantAnswer.textContent=voiceMessages[language].error;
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

function escapeHtml(value){
  return String(value??"").replace(/[&<>"']/g,character=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[character]));
}
function safeSourceUrl(value){
  try{
    const url=new URL(value);
    return url.protocol==="https:" ? url.href : "#";
  }catch(_){return "#";}
}
