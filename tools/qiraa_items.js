// يجمع كل ما ينطقه «أقرأ وأكتب» → tools/voice-items-qiraa.json  (المفتاح = النص بلا علامات ترقيم، والنص المنطوق)
require("../qiraa/data.js");const Q=globalThis.QD;
const vkey=t=>String(t||"").replace(/[.؟?!:،]+/g,"").replace(/\s+/g," ").trim().normalize("NFC");
const seen=new Map();
for(const t of Q.phrases()){const k=vkey(t);if(!k||seen.has(k))continue;
  // حرف ساكن وحده لا يُنطق: نسبقه بهمزة مفتوحة كما في حزمة حامد الأصلية (بْ ← أَبْ)
  const g=Q.graphemes(k);const say=(g.length===1&&/ْ/.test(k))?"أَ"+k:t.replace(/:/g,"،");seen.set(k,say)}
require("fs").writeFileSync(__dirname+"/voice-items-qiraa.json",JSON.stringify([...seen],null,0));
console.log(seen.size,"items");
