"use strict";
const $ = id => document.getElementById(id);
const stage = $("stage"), chat = $("chat"), result = $("result"), status = $("status");
let engine = null, loading = false, busy = false, generation = 0, speechId = 0;
let recognition = null, activeTimer = null, notes = [], history = [];
const voices = window.speechSynthesis;
const lang = () => $("language").value;
const name = () => $("avatar").value === "female" ? "Ayla" : "Zayn";
const strings = {
"en-US": {hello:"Hi! I am your virtual assistant. Try a command below, or enable the experimental local AI for open conversation.", calc:"The answer is ", note:"I added your note to this session.", timer:"I started your timer.", done:"Your timer is finished.", cancel:"Timer cancelled.", draw:"Here is your requested shape.", time:"The local time is ", help:"Try: calculate 25 * 8, note: call Ali, timer 10 seconds, draw circle, or time.", invalid:"That value is invalid or out of range.", offline:"I can run the example commands now. Enable the local AI engine for general conversation.", error:"The local model could not answer. The built-in commands still work.", examples:["calculate 25 * 8","note: plan a project","timer 10 seconds","draw triangle","time"]},
"ur-PK": {hello:"السلام علیکم! میں آپ کا ورچوئل اسسٹنٹ ہوں۔ نیچے دیے گئے کمانڈز آزمائیں یا مقامی اے آئی فعال کریں۔", calc:"جواب ہے ", note:"آپ کا نوٹ شامل کر دیا ہے۔", timer:"ٹائمر شروع کر دیا ہے۔",done:"آپ کا ٹائمر مکمل ہو گیا ہے۔",cancel:"ٹائمر روک دیا گیا ہے۔",draw:"یہ رہی آپ کی مطلوبہ شکل۔",time:"مقامی وقت ہے ",help:"حساب ۲۵ * ۸، نوٹ ملاقات، ٹائمر ۱۰ سیکنڈ، بناؤ دائرہ یا وقت آزمائیں۔",invalid:"یہ عدد درست نہیں ہے۔",offline:"ابھی میں مثالوں والے کمانڈز چلا سکتا ہوں۔ عام گفتگو کے لیے مقامی اے آئی فعال کریں۔",error:"مقامی ماڈل جواب نہیں دے سکا۔ بنیادی کمانڈز دستیاب ہیں۔",examples:["حساب ۲۵ * ۸","نوٹ ملاقات کل","ٹائمر ۱۰ سیکنڈ","بناؤ دائرہ","وقت"]},
"hi-IN": {hello:"नमस्ते! मैं आपका वर्चुअल असिस्टेंट हूँ। नीचे दिए गए कमांड आज़माएँ या स्थानीय एआई चालू करें।",calc:"जवाब है ",note:"आपका नोट जोड़ दिया गया है।",timer:"टाइमर शुरू हो गया है।",done:"आपका टाइमर पूरा हो गया है।",cancel:"टाइमर रोक दिया गया है।",draw:"यह रही आपकी चुनी हुई आकृति।",time:"स्थानीय समय है ",help:"गणना २५ * ८, नोट बैठक, टाइमर १० सेकंड, बनाओ वृत्त या समय आज़माएँ।",invalid:"यह संख्या मान्य नहीं है।",offline:"अभी दिए गए कमांड चल सकते हैं। सामान्य बातचीत के लिए स्थानीय एआई चालू करें।",error:"स्थानीय मॉडल जवाब नहीं दे सका। मूल कमांड अभी भी उपलब्ध हैं।",examples:["गणना २५ * ८","नोट कल की बैठक","टाइमर १० सेकंड","बनाओ वृत्त","समय"]}
};
const t = key => strings[lang()][key];
function setStatus(message) {status.textContent=message;}
function addMessage(who, value) {
  const box = document.createElement("div");
  box.className = "message "+(who==="user"?"user":"");
  const label=document.createElement("b");label.textContent=who==="user"?"You":name();
  const body=document.createElement("span");body.dir="auto";body.textContent=value;
  box.append(label,body);chat.append(box);chat.scrollTop=chat.scrollHeight;
}
function cancelSpeech(){
  speechId++; if(voices) voices.cancel();stage.classList.remove("speaking");
}
function refreshVoices(){
  const select=$("voice"),old=select.value;
  select.replaceChildren(new Option("Automatic",""));
  const list=(voices?voices.getVoices():[]).filter(v=>v.lang.toLowerCase().split("-")[0]===lang().split("-")[0]);
  list.forEach(v=>select.add(new Option(v.name+" ("+v.lang+")",v.voiceURI)));
  if(list.some(v=>v.voiceURI===old))select.value=old;
  $("voice-note").textContent=list.length?list.length+" matching device voice(s). Select the voice you prefer; character selection does not imply a voice gender. Mouth motion is approximate.":"No matching voice detected yet. Speech may be unavailable or use a system fallback; typed replies always work.";
}
function speak(text){
  cancelSpeech();
  if(!voices || !$("speak").checked || typeof SpeechSynthesisUtterance==="undefined") return;
  const available=voices.getVoices();
  const matching=available.filter(v=>v.lang.toLowerCase().split("-")[0]===lang().split("-")[0]);
  if(available.length && !matching.length){setStatus("Text reply · voice unavailable");return;}
  const u=new SpeechSynthesisUtterance(text);
  const chosen=matching.find(v=>v.voiceURI===$("voice").value)||matching[0];
  u.lang=lang();if(chosen)u.voice=chosen;u.rate=.95;
  const id=speechId;
  u.onstart=()=>{if(id===speechId){stage.classList.add("speaking");setStatus("Speaking");}};
  const finish=message=>{if(id===speechId){stage.classList.remove("speaking");setStatus(message);}};
  u.onend=()=>finish("Ready");u.onerror=()=>finish("Voice unavailable · text ready");
  try{voices.speak(u);}catch{finish("Voice unavailable · text ready");}
}
function reply(text){addMessage("assistant",text);speak(text);}
function show(value,label) {
  result.replaceChildren();
  const wrap=document.createElement("div"), caption=document.createElement("small"), strong=document.createElement("strong");
  caption.textContent=label;strong.textContent=value;wrap.append(caption,document.createElement("br"),strong);result.append(wrap);
}
function receipt(type){$("receipt").textContent="Action: "+type+" · "+new Date().toLocaleTimeString()+" · ran locally";}
function renderNotes(){
  $("notes").replaceChildren();
  notes.forEach(n=>{const li=document.createElement("li");li.dir="auto";li.textContent=n;$("notes").append(li);});
}
function drawShape(shape){
  const ns="http://www.w3.org/2000/svg";const svg=document.createElementNS(ns,"svg");svg.setAttribute("viewBox","0 0 100 100");
  const tag=shape==="circle"?"circle":shape==="square"?"rect":"polygon";
  const el=document.createElementNS(ns,tag);
  const attrs=shape==="circle"?{cx:50,cy:50,r:35}:shape==="square"?{x:15,y:15,width:70,height:70}:{points:"50,10 90,85 10,85"};
  Object.entries({...attrs,fill:"#79ead7",stroke:"#bdf9ef","stroke-width":2}).forEach(([k,v])=>el.setAttribute(k,String(v)));
  svg.append(el);const label=document.createElement("div");label.textContent=shape;result.replaceChildren(svg,label);
}
function cancelTimer(notify=false){
  if(!activeTimer)return;
  clearInterval(activeTimer.interval);
  activeTimer.label.textContent="Cancelled";activeTimer.button.disabled=true;
  activeTimer=null;if(notify)reply(t("cancel"));
}
function startTimer(seconds){
  cancelTimer();const end=Date.now()+seconds*1000;
  const label=document.createElement("strong"),button=document.createElement("button");
  button.type="button";button.textContent="Cancel timer";
  result.replaceChildren(label,button);
  const timer={label,button,interval:null};
  activeTimer=timer;button.onclick=()=>{if(activeTimer===timer)cancelTimer(true);};
  const tick=()=>{
    const remain=Math.max(0,Math.ceil((end-Date.now())/1000));
    label.textContent=Math.floor(remain/60)+":"+String(remain%60).padStart(2,"0");
    if(remain===0){clearInterval(timer.interval);button.disabled=true;if(activeTimer===timer){activeTimer=null;addMessage("assistant",t("done"));if(!busy && !stage.classList.contains("speaking") && !recognition)speak(t("done"));}}
  };
  tick();timer.interval=setInterval(tick,200);
}
function setBusy(value){
  busy=value;$("send").disabled=value;$("mic").disabled=value;
  $("examples").querySelectorAll("button").forEach(b=>b.disabled=value);
}
async function run(input) {
  input=input.trim();if(!input||busy||input.length>1000)return;
  cancelSpeech();addMessage("user",input);
  const command=globalThis.Awaaz.parseCommand(input);
  switch(command.type){
    case "calculation":show(String(command.result),command.expression);receipt("calculation");reply(t("calc")+command.result);break;
    case "note":if(notes.length>=100){reply(t("invalid"));break;}notes.push(command.value);renderNotes();show(String(notes.length),"Session notes");receipt("note");reply(t("note"));break;
    case "timer":startTimer(command.seconds);receipt("timer");reply(t("timer"));break;
    case "drawing":drawShape(command.shape);receipt("drawing");reply(t("draw"));break;
    case "time":{const value=new Date().toLocaleTimeString(lang());show(value,"Device time");receipt("time");reply(t("time")+value);break;}
    case "help":reply(t("help"));break;
    case "invalid":reply(t("invalid"));break;
    default:{
      if(!engine){reply(t("offline"));break;}
      const id=++generation;setBusy(true);setStatus("Thinking locally");
      try{
        const messages=[{role:"system",content:"You are a concise virtual assistant named "+name()+". Reply in "+({"en-US":"English","ur-PK":"Urdu or Roman Urdu matching the user","hi-IN":"Hindi"}[lang()])+". You cannot operate the user's computer, access files or perform external actions. Do not claim to have executed an action. For simple actions, suggest the explicit commands: calculate 25 * 8, note: text, timer 10 seconds, draw circle, time."},...history.slice(-6),{role:"user",content:input}];
        const response=await engine.chat.completions.create({messages,max_tokens:220,temperature:.5});
        if(id!==generation)return;
        const text=String(response.choices?.[0]?.message?.content||"").trim();
        if(!text)throw Error("Empty reply");
        history.push({role:"user",content:input},{role:"assistant",content:text});history=history.slice(-6);
        setStatus("Ready");reply(text);
      }catch{if(id===generation){setStatus("Local model error");reply(t("error"));}}
      finally{if(id===generation)setBusy(false);}
    }
  }
}
function stopAll(){
  cancelSpeech();generation++;
  if(recognition){try{recognition.abort();}catch{} recognition=null;}
  if(engine&&busy){try{engine.interruptGenerate();}catch{}}
  setBusy(false);cancelTimer();setStatus(loading?"Model download in progress":"Ready");
}
function examples(){
  $("examples").replaceChildren();
  for(const example of t("examples")){
    const button=document.createElement("button");button.type="button";button.textContent=example;
    button.disabled=busy;button.onclick=()=>run(example);$("examples").append(button);
  }
}
$("form").addEventListener("submit",e=>{e.preventDefault();const input=$("prompt").value;$("prompt").value="";run(input);});
$("avatar").addEventListener("change",()=>{stage.classList.toggle("female",$("avatar").value==="female");stage.classList.toggle("male",$("avatar").value==="male");});
$("language").addEventListener("change",()=>{stopAll();history=[];refreshVoices();examples();addMessage("assistant",t("hello"));});
$("speak").onchange=()=>{if(!$("speak").checked)cancelSpeech();};
$("stop").onclick=stopAll;
$("clear-chat").onclick=()=>{stopAll();history=[];chat.replaceChildren();addMessage("assistant",t("hello"));};
$("clear-notes").onclick=()=>{notes=[];renderNotes();};
$("export").onclick=()=>{
  const blob=new Blob([JSON.stringify(notes,null,2)],{type:"application/json"});
  const url=URL.createObjectURL(blob),a=document.createElement("a");a.href=url;a.download="awaaz-notes.json";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
};
if(voices)voices.addEventListener("voiceschanged",refreshVoices);
stage.addEventListener("pointermove",e=>{
  if(matchMedia("(prefers-reduced-motion: reduce)").matches)return;
  const r=stage.getBoundingClientRect(),x=Math.max(-2.5,Math.min(2.5,(e.clientX-r.left-r.width/2)/35)),y=Math.max(-1.6,Math.min(1.6,(e.clientY-r.top-r.height/2)/50));
  stage.querySelector(".pupil").style.transform="translate("+x+"px,"+y+"px)";
});
stage.addEventListener("pointerleave",()=>{stage.querySelector(".pupil").style.transform="";});
$("mic").onclick=()=>{
  const SpeechRecognition=window.SpeechRecognition||window.webkitSpeechRecognition;
  if(!SpeechRecognition){setStatus("Microphone recognition unavailable; please type");return;}
  if(recognition){try{recognition.abort();}catch{}recognition=null;setStatus("Ready");return;}
  if(!confirm("Your browser may send audio to its speech provider. Continue? You can review the transcript before sending."))return;
  cancelSpeech();const r=new SpeechRecognition();recognition=r;r.lang=lang();r.continuous=false;r.interimResults=false;
  r.onstart=()=>{if(recognition===r)setStatus("Listening");};
  r.onresult=e=>{if(recognition===r){$("prompt").value=Array.from(e.results).map(x=>x[0].transcript).join(" ");$("prompt").focus();setStatus("Review transcript, then Send");}};
  r.onerror=e=>{if(recognition===r){recognition=null;setStatus("Microphone: "+e.error+" · type instead");}};
  r.onend=()=>{if(recognition===r){recognition=null;if(status.textContent==="Listening")setStatus("Ready");}};
  try{r.start();}catch{recognition=null;setStatus("Could not start microphone");}
};
$("load-ai").onclick=async()=>{
  if(loading||engine)return;
  if(!window.isSecureContext||!navigator.gpu){$("ai-note").textContent="A secure context and WebGPU-compatible device are required. Use the command mode instead.";return;}
  if(!confirm("This experimental mode loads third-party WebLLM code and downloads a large model to your device. This can use substantial data, storage and GPU memory. No paid API is used. Continue?"))return;
  loading=true;$("load-ai").disabled=true;$("ai-note").textContent="Loading runtime and model. Keep this tab open.";
  try{
    const mod=await import("https://esm.run/@mlc-ai/web-llm@0.2.89");
    engine=await mod.CreateMLCEngine("Qwen2.5-1.5B-Instruct-q4f32_1-MLC",{initProgressCallback:p=>{$("ai-note").textContent=p.text||"Preparing local model";}});
    $("ai-note").textContent="Local model loaded. Responses are generated on this device; factual accuracy and language quality vary.";
    $("load-ai").textContent="Local AI enabled";
    setStatus("Local AI ready");
  }catch(e){$("ai-note").textContent="Model could not load: "+String(e?.message||e).slice(0,180)+". Commands still work.";$("load-ai").disabled=false;}
  finally{loading=false;}
};
refreshVoices();examples();addMessage("assistant",t("hello"));
