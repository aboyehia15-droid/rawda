// كل ما ينطقه «التدريبات العامة» من نور البيان → tools/voice-items-noor.json
require("../qiraa/noor.js");const N=globalThis.NOOR;
const vkey=t=>String(t||"").replace(/[.؟?!:،]+/g,"").replace(/\s+/g," ").trim().normalize("NFC");
const seen=new Map();for(const t of N.phrases()){const k=vkey(t);if(k&&!seen.has(k))seen.set(k,t)}
require("fs").writeFileSync(__dirname+"/voice-items-noor.json",JSON.stringify([...seen]));console.log(seen.size,"items");
