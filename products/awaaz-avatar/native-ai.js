"use strict";
// Free Chrome Prompt API adapter. English only until other languages are verified.
(function(){
 const button=$('native-ai'),note=$('native-note'),web=$('load-ai');
 let adapter=null,download=null;
 function update(){
  button.disabled=Boolean(loading||engine)||lang()!=='en-US'||typeof window.LanguageModel==='undefined';
  if(lang()!=='en-US')note.textContent='Chrome AI is currently enabled for English only. Urdu and Hindi can use experimental WebLLM or local commands.';
  else if(typeof window.LanguageModel==='undefined')note.textContent='Chrome Prompt API is not available in this browser. Try WebLLM or local commands.';
  else if(engine===adapter&&adapter)note.textContent='Chrome on-device AI enabled. No API key or server inference. Answers may be wrong.';
  else if(engine)note.textContent='WebLLM is enabled. Reload the page to select a different engine.';
 }
 button.addEventListener('click',async()=>{
  if(loading||engine||lang()!=='en-US'||!window.LanguageModel)return;
  const options={expectedInputs:[{type:'text',languages:['en']}],expectedOutputs:[{type:'text',languages:['en']}]};
  if(!confirm('Enable Chrome on-device AI? The browser may download a local model. Google documents at least 22 GB free storage, and either more than 4 GB VRAM or 16 GB RAM with 4 CPU cores. No API key or paid inference. Continue?'))return;
  const controller=new AbortController();download=controller;loading=true;button.disabled=true;web.disabled=true;note.textContent='Checking Chrome AI availability...';
  let base=null;
  try{
   const availability=await LanguageModel.availability(options);
   if(controller.signal.aborted)throw Error('Cancelled');
   if(availability==='unavailable')throw Error('Device or browser does not support this model');
   base=await LanguageModel.create({...options,signal:controller.signal,monitor(m){m.addEventListener('downloadprogress',e=>{if(!controller.signal.aborted)note.textContent='Downloading local Chrome AI: '+Math.round(e.loaded*100)+'%';});}});
   if(controller.signal.aborted||lang()!=='en-US'){base.destroy();base=null;throw Error('Cancelled');}
   let active=null;
   const a={chat:{completions:{create:async({messages})=>{
     if(active)throw Error('Model busy');const runController=new AbortController();active=runController;let fork;
     try{fork=await base.clone({signal:runController.signal});const input=messages.map(m=>m.role.toUpperCase()+': '+m.content).join('\n\n');const text=await fork.prompt(input,{signal:runController.signal});return {choices:[{message:{content:text}}]};}
     finally{try{fork?.destroy();}catch{}if(active===runController)active=null;}
   }}},interruptGenerate(){active?.abort();},dispose(){active?.abort();try{base.destroy();}catch{}}};
   adapter=a;engine=a;history=[];button.textContent='Chrome AI enabled';web.disabled=true;state('Chrome AI ready');
  }catch(e){if(base){try{base.destroy();}catch{}}note.textContent=controller.signal.aborted?'Chrome AI setup cancelled.':'Chrome AI unavailable: '+String(e?.message||e).slice(0,160)+'. Local commands remain available.';web.disabled=false;}
  finally{if(download===controller)download=null;loading=false;button.disabled=Boolean(engine)||lang()!=='en-US';if(engine===adapter&&adapter)update();}
 });
 $('stop').addEventListener('click',()=>download?.abort());
 $('reset-session').addEventListener('click',()=>download?.abort());
 $('language').addEventListener('change',()=>{download?.abort();if(adapter&&engine===adapter){adapter.dispose();adapter=null;engine=null;button.textContent='Enable Chrome AI';web.disabled=false;}update();});
 // Prevent starting two local model downloads concurrently, without changing WebLLM internals.
 web.addEventListener('click',()=>{button.disabled=Boolean(loading||engine)||lang()!=='en-US'||!window.LanguageModel;});
 update();
})();
