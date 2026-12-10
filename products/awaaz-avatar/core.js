"use strict";
function normalizeDigits(text) {
  return String(text).replace(/[٠-٩۰-۹०-९]/g, c => String(c.charCodeAt(0) - (c >= "۰" && c <= "۹" ? 0x6f0 : c >= "०" && c <= "९" ? 0x966 : 0x660)));
}

function parseCommand(input) {
  const original = String(input).trim();
  const text = normalizeDigits(original).replace(/×/g, "*").replace(/÷/g, "/");
  let m = text.match(/^(?:(?:calculate|compute|hisab|hisaab|حساب|गणना|हिसाब)\s+)?(-?\d+(?:\.\d+)?)\s*([+\-*/xX])\s*(-?\d+(?:\.\d+)?)\s*=?$/iu);
  if (m) {
    const a = Number(m[1]), b = Number(m[3]), op = m[2].toLowerCase();
    const result = op === "+" ? a+b : op === "-" ? a-b : op === "/" ? a/b : a*b;
    return Number.isFinite(result) ? {type:"calculation", expression:m[1]+" "+op+" "+m[3], result} : {type:"invalid"};
  }
  m = original.match(/^(?:note|remember|note karo|نوٹ|یاد رکھو|नोट|याद रखो)\s*[:：]?\s+(.+)$/isu);
  if (m && m[1].trim().length <= 500) return {type:"note",value:m[1].trim()};
  m = text.match(/^(?:timer|set timer|ٹائمر|टाइमर)\s+(\d+)\s*(seconds?|secs?|s|minutes?|mins?|m|second|minute|سیکنڈ|منٹ|सेकंड|मिनट)?$/iu);
  if (m) {
    const duration = Number(m[1]) * (/^(minutes?|mins?|m|منٹ|मिनट)$/iu.test(m[2] || "") ? 60 : 1);
    return duration >= 1 && duration <= 3600 ? {type:"timer",seconds:duration} : {type:"invalid"};
  }
  m = text.match(/^(?:draw|show|banao|بناؤ|تصویر|बनाओ|चित्र)\s+(circle|square|triangle|دائرہ|مربع|مثلث|वृत्त|वर्ग|त्रिभुज)$/iu);
  if(m) {
    const shapes = {"دائرہ":"circle","مربع":"square","مثلث":"triangle","वृत्त":"circle","वर्ग":"square","त्रिभुज":"triangle"};
    return {type:"drawing",shape:shapes[m[1]] || m[1].toLowerCase()};
  }
  if (/^(?:time|what time is it|current time|waqt|وقت|समय)[?؟]?$/iu.test(text)) return {type:"time"};
  if (/^(?:help|commands|madad|مدد|मदद)[?؟]?$/iu.test(text)) return {type:"help"};
  return {type:"chat",value:original};
}

globalThis.Awaaz = Object.freeze({parseCommand});
