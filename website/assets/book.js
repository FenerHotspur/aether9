/* The notebook: entries are poured into pages that fit the reader's screen; a page turns in 3D. Without script the plain list stays. */
(function(){
"use strict";
var $=function(i){return document.getElementById(i)},bk=$("bk"),plain=$("bk-plain");if(!bk||!plain)return;
var sp=$("bk-spread"),L=$("bk-l"),R=$("bk-r"),sh=$("bk-sheet"),sf=sh.children[0],sb=sh.children[1],cv=$("bk-cover"),q=$("bk-q"),wh=$("bk-who"),dy=$("bk-day"),no=$("bk-no");
var still=matchMedia("(prefers-reduced-motion:reduce)"),one=matchMedia("(max-width:820px)"),pages=[],days=[],at=0,busy=false,open=false;
var src=[].map.call(plain.querySelectorAll(".bk-day"),function(s){return{d:s.dataset.day,l:s.dataset.label,e:[].slice.call(s.querySelectorAll(".bk-e"))}});
bk.hidden=false;plain.hidden=true;
function pour(){
  var w=wh.value,t=q.value.trim().toLocaleLowerCase("tr");pages=[];days=[];
  var m=document.createElement("div");m.className="bk-pg bk-r bk-measure";sp.appendChild(m);
  var H=m.clientHeight-parseFloat(getComputedStyle(m).paddingTop)-parseFloat(getComputedStyle(m).paddingBottom),box=document.createElement("div");m.appendChild(box);
  function cut(){pages.push(box.innerHTML);days.push(cur);box.innerHTML=""}
  var cur="";
  src.forEach(function(s){
    var es=s.e.filter(function(x){return(!w||w.indexOf(x.dataset.w)>=0)&&(!t||x.textContent.toLocaleLowerCase("tr").indexOf(t)>=0)});
    if(!es.length)return;if(box.innerHTML)cut();cur=s.d;
    var h=document.createElement("h2");h.textContent=s.l;box.appendChild(h);
    es.forEach(function(x){
      var c=x.cloneNode(true);box.appendChild(c);
      if(box.scrollHeight<=H)return;
      box.removeChild(c);if(box.children.length)cut();box.appendChild(c);
      while(box.scrollHeight>H){                      /* one entry longer than a page: cut it at a word */
        var hd=c.querySelector(".bk-h"),tx=c.lastChild.textContent.split(" "),lo=1,hi=tx.length;
        while(lo<hi){var k=(lo+hi+1)>>1;c.lastChild.textContent=tx.slice(0,k).join(" ");if(box.scrollHeight<=H)lo=k;else hi=k-1}
        c.lastChild.textContent=tx.slice(0,lo).join(" ");if(lo>=tx.length)break;cut();
        c=x.cloneNode(true);if(hd)c.querySelector(".bk-h").textContent=hd.textContent.replace(/ \(cont\.\)$/,"")+" (cont.)";c.lastChild.textContent=tx.slice(lo).join(" ");box.appendChild(c)}
    })});
  if(box.innerHTML)cut();sp.removeChild(m);
  if(!pages.length){pages=["<p class='bk-none'>Nothing in the notebook with these words.</p>"];days=[""]}
}
function step(){return one.matches?1:2}
function show(){
  if(step()===2)at-=at%2;at=Math.max(0,Math.min(at,pages.length-1));
  if(one.matches){L.innerHTML="";R.innerHTML=pages[at]}else{L.innerHTML=pages[at]||"";R.innerHTML=pages[at+1]||""}
  no.textContent="Page "+(at+1)+(step()===2&&pages[at+1]?"–"+(at+2):"")+" of "+pages.length;
  $("bk-prev").disabled=at===0&&!open;$("bk-next").disabled=open&&at+step()>=pages.length;if(days[at])dy.value=days[at]}
function turn(d){
  if(!open){openIt();return}
  var n=at+d*step();if(busy||n<0||n>=pages.length)return;
  if(still.matches){at=n;show();return}
  busy=true;var fwd=d>0;
  if(one.matches){sh.className="bk-sheet one "+(fwd?"go":"come");sf.innerHTML=fwd?pages[at]:pages[n];if(fwd){at=n;show()}}
  else{sh.className="bk-sheet "+(fwd?"go":"come");
    if(fwd){sf.innerHTML=pages[at+1]||"";sb.innerHTML=pages[n]||"";R.innerHTML=pages[n+1]||""}
    else{sf.innerHTML=pages[n+1]||"";sb.innerHTML=pages[at]||"";L.innerHTML=pages[n]||""}}
  sh.style.display="block";
  setTimeout(function(){at=n;show();sh.style.display="none";busy=false},620)}
function openIt(){open=true;bk.classList.add("open");pour();show();$("bk-next").textContent="Turn the page"}
function again(keep){if(!open)openIt();var d=days[at];pour();at=keep?Math.max(0,days.indexOf(d)):0;show()}
cv.onclick=openIt;$("bk-next").onclick=function(){turn(1)};$("bk-prev").onclick=function(){turn(-1)};
q.oninput=function(){again(false)};wh.onchange=function(){again(true)};
dy.onchange=function(){var v=dy.value;if(!open)openIt();if(days.indexOf(v)<0){q.value="";wh.value="";pour()}at=Math.max(0,days.indexOf(v));show();dy.value=v};
$("bk-stage").onkeydown=function(e){if(e.target===cv)return;if(e.key==="ArrowRight"){turn(1);e.preventDefault()}if(e.key==="ArrowLeft"){turn(-1);e.preventDefault()}};
var x0=null;sp.addEventListener("touchstart",function(e){x0=e.touches[0].clientX},{passive:true});
sp.addEventListener("touchend",function(e){if(x0===null)return;var d=e.changedTouches[0].clientX-x0;x0=null;if(Math.abs(d)>45)turn(d<0?1:-1)},{passive:true});
sp.addEventListener("click",function(e){if(getSelection().toString())return;var b=sp.getBoundingClientRect(),f=(e.clientX-b.left)/b.width;if(f>.8)turn(1);else if(f<.2)turn(-1)});
var rt,rw=innerWidth;addEventListener("resize",function(){if(innerWidth===rw||!open)return;rw=innerWidth;clearTimeout(rt);rt=setTimeout(function(){again(true)},180)});
if(document.fonts&&document.fonts.ready)document.fonts.ready.then(function(){if(open)again(true)});
no.textContent=src.length+" days";$("bk-next").textContent="Open";$("bk-prev").disabled=true;dy.value=src[src.length-1].d;
})();
