"use strict";
(function(root){
  const normalize = s => String(s).normalize("NFKC").replace(/[\u0660-\u0669\u06f0-\u06f9\u0966-\u096f]/g,c=>String(c.charCodeAt(0)-(c.charCodeAt(0)>=0x966?0x966:c.charCodeAt(0)>=0x6f0?0x6f0:0x660)));
  const trim = s => s.trim();
  function parseCommand(input){
    const raw=String(input).trim(), text=normalize(raw).replace(/\u00d7/g,"*").replace(/\u00f7/g,"/");
    if(!raw||raw.length>1000)return {type:"invalid"};
    // Explicit Roman Urdu utterances only; never infer an action from arbitrary chat.
    const spoken=text.replace(/[.!?]+$/u, "").trim();
    let roman=spoken.match(/^(?:(?:mujhe|please)\s+)?(\d+(?:\.\d+)?)\s+(?:aur|or)\s+(\d+(?:\.\d+)?)\s+(jama|plus|add|zarb|multiply)\s+(?:kar do|karo|kar dein)$/iu);
    if(roman)return parseCommand(roman[1]+(["jama","plus","add"].includes(roman[3].toLowerCase())?" + ":" * ")+roman[2]);
    roman=spoken.match(/^(?:(?:mujhe|please)\s+)?(\d+(?:\.\d+)?)\s+ko\s+(\d+(?:\.\d+)?)\s+se\s+(multiply|zarb|divide|taqseem|minus)\s+(?:kar do|karo|kar dein)$/iu);
    if(roman)return parseCommand(roman[1]+(["multiply","zarb"].includes(roman[3].toLowerCase())?" * ":roman[3].toLowerCase()==="minus"?" - ":" / ")+roman[2]);
    roman=spoken.match(/^(?:(?:mujhe|please)\s+)?(\d+)\s+(seconds?|secs?|minutes?|mins?|second|minute)\s+ka\s+timer\s+(?:lagao|laga do|set karo|set kar do)$/iu);
    if(roman)return parseCommand("timer "+roman[1]+" "+roman[2]);
    roman=spoken.match(/^(?:(?:mujhe|please)\s+)?(circle|square|triangle|daira)\s+(?:banao|bana do|bana ke dikhao|bana kar dikhao)$/iu);
    if(roman)return {type:"drawing",shape:roman[1].toLowerCase()==="daira"?"circle":roman[1].toLowerCase()};
    if(/^(?:(?:mujhe|please)\s+)?(?:waqt|time)\s+(?:batao|bata do|bata dein)$/iu.test(spoken))return {type:"time"};
    let m=text.match(/^(?:(?:calculate|compute|what is|hisab|hisaab|\u062d\u0633\u0627\u0628|\u0917\u0923\u0928\u093e|\u0939\u093f\u0938\u093e\u092c)\s+)?(-?\d+(?:\.\d+)?)\s*([+\-*/xX]|plus|minus|times|divided by|multiply by|\u062c\u0645\u0639|\u0636\u0631\u0628|\u091c\u094b\u0921\u093c|\u0917\u0941\u0923\u093e)\s*(-?\d+(?:\.\d+)?)\s*(?:[=?\u061f])?$/iu);
    if(m){const a=Number(m[1]),b=Number(m[3]),op=m[2].toLowerCase(),result=["+","plus","\u062c\u0645\u0639","\u091c\u094b\u0921\u093c"].includes(op)?a+b:["-","minus"].includes(op)?a-b:["/","divided by"].includes(op)?a/b:a*b;return Number.isFinite(result)?{type:"calculation",expression:m[1]+" "+op+" "+m[3],result}:{type:"invalid"};}
    m=raw.match(/^(?:note karo|make a note|note|remember|\u0646\u0648\u0679|\u06cc\u0627\u062f \u0631\u06a9\u06be\u0648|\u0928\u094b\u091f|\u092f\u093e\u0926 \u0930\u0916\u094b)(?:\s*[:\uff1a]\s*|\s+)(.+)$/isu);
    if(m)return m[1].trim().length&&m[1].trim().length<=500?{type:"note",value:m[1].trim()}:{type:"invalid"};
    m=text.match(/^(?:timer|set (?:a )?timer(?: for)?|\u0679\u0627\u0626\u0645\u0631|\u091f\u093e\u0907\u092e\u0930)\s+(\d+)\s*(seconds?|secs?|s|minutes?|mins?|m|second|minute|\u0633\u06cc\u06a9\u0646\u0688|\u0645\u0646\u0679|\u0938\u0947\u0915\u0902\u0921|\u092e\u093f\u0928\u091f)?$/iu);
    if(m){const seconds=Number(m[1])*(/^(minutes?|mins?|m|\u0645\u0646\u0679|\u092e\u093f\u0928\u091f)$/iu.test(m[2]||"")?60:1);return seconds>=1&&seconds<=3600?{type:"timer",seconds}:{type:"invalid"};}
    m=text.match(/^(?:draw|show|banao|\u0628\u0646\u0627\u0624|\u062a\u0635\u0648\u06cc\u0631|\u092c\u0928\u093e\u0913|\u091a\u093f\u0924\u094d\u0930)\s+(?:a\s+)?(circle|square|triangle|\u062f\u0627\u0626\u0631\u06c1|\u0645\u0631\u0628\u0639|\u0645\u062b\u0644\u062b|\u0935\u0943\u0924\u094d\u0924|\u0935\u0930\u094d\u0917|\u0924\u094d\u0930\u093f\u092d\u0941\u091c)$/iu);
    if(m){const shapes={"\u062f\u0627\u0626\u0631\u06c1":"circle","\u0645\u0631\u0628\u0639":"square","\u0645\u062b\u0644\u062b":"triangle","\u0935\u0943\u0924\u094d\u0924":"circle","\u0935\u0930\u094d\u0917":"square","\u0924\u094d\u0930\u093f\u092d\u0941\u091c":"triangle"};return {type:"drawing",shape:shapes[m[1]]||m[1].toLowerCase()};}
    m=raw.match(/^(?:diagram|flowchart|\u062e\u0627\u06a9\u06c1|\u0906\u0930\u0947\u0916)\s*[:\uff1a]\s*(.+)$/isu);
    if(m){const items=m[1].split(/\s*(?:->|\u2192|>)\s*/u).map(trim);return items.length>=2&&items.length<=8&&items.every(v=>v.length>0&&v.length<=40)?{type:"diagram",items}:{type:"invalid"};}
    m=text.match(/^(?:chart|\u0686\u0627\u0631\u0679|\u091a\u093e\u0930\u094d\u091f)\s*[:\uff1a]\s*(.+)$/isu);
    if(m){const entries=m[1].split(/[,\u060c]/u).map(trim),values=entries.map(v=>Number(v));return values.length>=2&&values.length<=12&&entries.every(v=>/^\d+(?:\.\d+)?$/.test(v))&&values.every(v=>Number.isFinite(v)&&v<=1e9)&&values.some(v=>v>0)?{type:"chart",values}:{type:"invalid"};}
    if(/^(?:time|what time is it|current time|waqt|\u0648\u0642\u062a|\u0938\u092e\u092f)[?\u061f]?$/iu.test(text))return {type:"time"};
    if(/^(?:help|commands|madad|\u0645\u062f\u062f|\u092e\u0926\u0926)[?\u061f]?$/iu.test(text))return {type:"help"};
    return {type:"chat",value:raw};
  }
  root.Awaaz=Object.freeze({parseCommand});
})(globalThis);
