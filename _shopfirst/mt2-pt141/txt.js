const { chromium } = require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:800,height:120}});
for (const [t,fs,st] of JSON.parse(process.argv[2])){
await p.setContent(`<html><head><link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,100..900&display=block" rel="stylesheet"></head><body style="margin:0;background:transparent"><div style="font:700 ${fs}px Archivo;font-stretch:${st}%;color:#fff;text-align:center;line-height:120px;letter-spacing:-.01em">${t}</div></body></html>`,{waitUntil:'networkidle'});
await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:`t-${t}-${fs}-${st}.png`,omitBackground:true});}
await b.close();})();
