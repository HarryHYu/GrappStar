/* When the phone has forgotten everything. make.py puts this into the page, inside its one function (S, D, T, el, btn, save, draw come from template.html).
   Why: opened inside another page (the Claude app, a chat) an iPhone throws the ticks away when the app is closed; some browsers do it after a week; the app and the browser do not know each other's ticks. testkit/tests/lose_test.js, webkit.org/tracking-prevention.
   A forgotten page looked like the first day: "print 01a now" although it was printed, the drill test again although its door was known. So: nothing is offered before one question is answered, and all ticks fit into one line of text. */
var FRAMED=(function(){try{return window.self!==window.top}catch(e){return true}})(),start=null,chosen={},clash=null,keepsay="";
function ticks(){return Object.keys(S).filter(function(k){return/^[tp]:/.test(k)&&S[k]===1}).sort()}
function blank(){return!S.back&&!S.way&&!S.door&&!S.part&&!S.fin&&!ticks().length&&!Object.keys(S).some(function(k){return/^[ai]:/.test(k)||k=="req"})}
/* on the 24th everybody is new: the big line of the first day stays first */
function asks(){return blank()&&iso(new Date())>"2026-12-24"}
/* what stands in the store now, perhaps written by a second open page. A page that saw nothing at its start never writes over it */
function stored(){try{var x=JSON.parse(localStorage.getItem(KEY)||"null");return x&&typeof x=="object"&&!Array.isArray(x)?x:null}catch(e){return null}}
function again(){var x=stored();if(x&&JSON.stringify(x)!=JSON.stringify(S)){S=x;return true}return false}
window.addEventListener("storage",function(e){if(e.key==KEY&&again()&&!fin&&!asking&&!told&&!start)draw()});

/* ---- the code: one line that a person can read too, and the chat. Names, not numbers, so that a newer page still knows them */
function sum_(t){var h=7;t=t.replace(/[^a-z0-9]/gi,"").toLowerCase();for(var i=0;i<t.length;i++)h=(h*31+t.charCodeAt(i))%46649;return("00"+h.toString(36)).slice(-3)}
function inner(){var o=[],a=Object.keys(S).filter(function(k){return/^a:/.test(k)}).sort();
 if(S.way)o.push("way "+S.way);if(S.door)o.push("drill "+S.door+(S.why&&S.why!=S.door?" "+S.why:""));if(S.part)o.push("part "+S.part);if(S.fin)o.push("half "+S.fin.join(" "));if(S.wet)o.push("wet "+S.wet);if(S.noread)o.push("read yes");if(S.late===0||S.late===1)o.push("late "+S.late);if(S.req)o.push("asked "+S.req);var g=Object.keys(S).filter(function(k){return/^i:p:/.test(k)}).sort();if(g.length)o.push("started "+g.map(function(k){return k.slice(4)+"="+S[k]}).join(" "));
 [["t:","done "],["p:","printed "]].forEach(function(x){var l=ticks().filter(function(k){return k.indexOf(x[0])==0}).map(function(k){return k.slice(2)});if(l.length)o.push(x[1]+l.join(" "))});
 if(a.length)o.push("said "+a.map(function(k){return k.slice(2)+"="+S[k]}).join(" "));return o.join("; ")}
function code(){var t=inner();return"TODAY PAGE "+iso(new Date())+": "+t+"; end "+sum_(t)}
/* null: no code of this page. {bad:1}: a piece is missing. Else what stands in it */
function readcode(t){t=String(t).replace(/^\s*>+/gm," ").replace(/\s+/g," ");var m=t.match(/TODAY PAGE (\d{4}-\d\d-\d\d): (.*?); ?end ([a-z0-9]{3})(?![a-z0-9])/i);if(!m)return/TODAY PAGE/i.test(t)?{bad:1}:null;if(sum_(m[2])!=m[3].toLowerCase())return{bad:1};
 var o={at:m[1]},no=[];m[2].split(";").forEach(function(p){var w=p.trim().split(" "),k=w.shift();
  if(k=="way"&&/^(both|diamond)$/.test(w[0]))o.way=w[0];else if(k=="drill"&&D.doors.some(function(d){return d.id==w[0]})){o.door=w[0];o.why=w[1]&&D.fin[w[1]]?w[1]:w[0]}else if(k=="part"&&D.fin[w[0]])o.part=w[0];
  else if(k=="half"&&w.every(function(x){return D.fin[x]}))o.fin=w;else if(k=="wet"&&/^\d{4}-\d\d-\d\d$/.test(w[0]))o.wet=w[0];else if(k=="read")o.noread=1;else if(k=="late"&&/^[01]$/.test(w[0]))o.late=+w[0];else if(k=="asked"&&/^\d{4}-\d\d-\d\d$/.test(w[0]))o.req=w[0];else if(k=="started")w.forEach(function(x){x=x.split("=");if(T["p:"+x[0]]&&/^[\w:+.-]{1,40}$/.test(x[1]||""))o["i:p:"+x[0]]=x[1]});
  else if(k=="done"||k=="printed")w.forEach(function(x){var id=(k=="done"?"t:":"p:")+x;if(T[id])o[id]=1;else no.push(x)});
  else if(k=="said")w.forEach(function(x){x=x.split("=");if(D.ask[x[0]]&&D.ask[x[0]].a.some(function(y){return y.k==x[1]}))o["a:"+x[0]]=x[1]})});o.no=no;return o}
/* the ticks of both together. What is here stays; only two different answers of the drill test are asked */
function take(o,door){var n=0;Object.keys(o).forEach(function(k){if(/^[tp]:/.test(k)&&!S[k]){S[k]=1;n++}else if(/^(a:.*|i:.*|way|wet|noread|req|late)$/.test(k)&&S[k]===undefined)S[k]=o[k]});
 var d=door||(S.door?null:o.door);if(d){S.door=d;S.why=d==o.door?o.why:d;delete S.part;delete S.fin}else if(!S.door){if(o.part&&!S.part)S.part=o.part;if(o.fin&&!S.fin)S.fin=o.fin}
 S.back=S.back||iso(new Date());save();return n}
function readbox(box,after){var a=el("textarea");a.className="codein";a.rows=4;a.setAttribute("aria-label","Your code");var s=el("p","");s.setAttribute("role","status");s.className="codesay";
 var b=btn("done","Read my code",function(){var o=readcode(a.value);if(!o||o.bad){s.innerHTML=o?"<b>The code is not whole.</b> Copy it again, from TODAY PAGE to the end.":"<b>That is not a code of this page.</b> It begins with TODAY PAGE.";return}
  if(o.door&&S.door&&o.door!=S.door){clash=o;after(-1);return}after(take(o))});b.dataset.code="read";box.append(el("p","dim","Paste the text here. It begins with TODAY PAGE. Other words round it do not matter."),a,b,s)}
function name(k){return D.doors.filter(function(d){return d.id==k})[0].t}
function clashcard(done_){var c=el("div","card top");c.id="clash";c.append(el("h3","big","Two answers for the drill test. Which one is right?"));var o=el("div","doors");[["here",S.door,"On this phone"],["code",clash.door,"In the code"]].forEach(function(x){var b=btn("",name(x[1]),function(){var q=clash;clash=null;done_(take(q,x[0]=="code"?q.door:null))});b.append(el("small","",x[2]));b.dataset.clash=x[0];o.append(b)});c.append(o);return c}
function copied(b,s){var t=code(),ok=false,a=el("textarea");a.value=t;a.style.cssText="position:fixed;top:0;left:0;width:1px;height:1px;opacity:0";a.readOnly=true;document.body.append(a);a.focus({preventScroll:true});a.select();try{ok=document.execCommand("copy")}catch(e){}a.remove();
 function end(y){keepsay=y?"<b>Copied.</b> Paste it into the chat, or into a message to yourself, now.":"Copying is not allowed here. Press long on the line and choose Copy.";if(y){S.kept=inner();save()}s.innerHTML=keepsay;drawKeep()}
 try{navigator.clipboard.writeText(t).then(function(){end(true)},function(){end(ok)})}catch(e){end(ok)}}
function codebox(lead){var c=el("div","codebox");if(lead)c.append(el("p","",lead));var t=el("p","code",code()),s=el("p","");s.setAttribute("role","status");s.className="codesay";s.innerHTML=keepsay;c.append(t,btn("next2","Copy my code",function(){copied(this,s)}),s);return c}
function out_(){return!blank()&&inner()!=S.kept&&!!inner()}

/* ---- the one question at the start */
function started(){return!asks()&&!start}
function planned(){var n=iso(new Date()),seen={},o=[];D.plan.filter(function(p){return p.days[0]<=n&&p.job!="drill"}).sort(function(a,b){return a.days[0]<b.days[0]?1:-1}).forEach(function(p){if(!seen[p.job]){seen[p.job]=1;o.push("t:"+p.job)}});["adult","plans"].forEach(function(j){if(!seen[j])o.push("t:"+j)});return o}
function printed(){var n=iso(new Date()),c=D.cart.filter(function(x){return Math.min.apply(0,Object.keys(x.start).map(function(k){return+x.start[k].replace(/-/g,"")}))<=+n.replace(/-/g,"")}).map(function(x){return x.id});return D.prints.filter(function(p){return p.id!="spares_01a"&&(!p.wait||c.indexOf(p.id)>=0||p.id=="four_drill_ends"&&n>="2026-12-29")}).map(function(p){return"p:"+p.id})}
/* what a done thing needs was done too: the second garden morning is not possible without the first, its print and the plans */
function withneeds(k,o){if(!T[k]||o[k])return;o[k]=1;(T[k].needs||[]).forEach(function(x){if(x!="t:drill")withneeds(x,o)});if(k=="t:plans")o["t:adult"]=1}
function drawStart(){var o=$("start");if(!o){o=el("section");o.id="start";$("way").parentNode.insertBefore(o,$("way"))}
 var on=!started()||!!clash&&!!start;o.hidden=!on;$("rest").hidden=on;if(!on)return false;o.innerHTML="";$("way").hidden=$("do").hidden=$("first").hidden=true;$("news").innerHTML="";
 function end(){start=null;chosen={};keepsay="";draw();scrollTo(0,0)}
 if(clash){o.append(clashcard(end));return true}
 o.append(el("h2","","What is done already?"));
 if(start=="code"){readbox(o,function(n){if(n<0){start="code";drawStart()}else end()})}
 else if(start=="list"){
  o.append(el("p","dim","Tap everything that is done. Not sure? Leave it out, you can tell it later."));var L=el("div","doors");
  function add(k,t,s){var b=btn("",(chosen[k]?"\u2713 ":"")+t,function(){if(chosen[k])delete chosen[k];else chosen[k]=1;var y=scrollY;drawStart();scrollTo(0,y)});if(s)b.append(el("small","",s));b.setAttribute("aria-pressed",!!chosen[k]);b.dataset.was=k;L.append(b)}
  L.append(el("h4","","The drill test by hand"));D.doors.forEach(function(d){var b=btn("",(chosen.door==d.id?"\u2713 ":"")+d.t,function(){chosen.door=chosen.door==d.id?null:d.id;var y=scrollY;drawStart();scrollTo(0,y)});b.append(el("small","",d.say));b.setAttribute("aria-pressed",chosen.door==d.id);b.dataset.wasdoor=d.id;L.append(b)});
  L.append(el("h4","","Done"));planned().forEach(function(k){if(T[k])add(k,k=="t:adult"?"The request for the cable plans is sent":k=="t:plans"?"The cable plans are here, the spot is shown":T[k].t)});L.append(el("h4","","Printed"));printed().forEach(function(k){add(k,T[k].t)});o.append(L);
  o.append(btn("done","That is all",function(){var x={};Object.keys(chosen).forEach(function(k){if(/^[tp]:/.test(k))withneeds(k,x)});Object.keys(x).forEach(function(k){S[k]=1});if(chosen.door){S.door=S.why=chosen.door}if(Object.keys(x).some(function(k){return T[k].way=="both"}))S.way="both";S.back=iso(new Date());save();end()}))}
 else{o.append(el("p","","This page has no ticks here. It is new on this phone, or the phone has forgotten them. Your papers and photos are not touched."));var A=el("div","doors");
  [["none","Nothing yet. I begin","",function(){S.back=iso(new Date());save();end()}],["list","Something is done. I show you","Tap it in a list, about one minute",function(){start="list";drawStart();scrollTo(0,0)}],["code","I have my code","The line that begins with TODAY PAGE. Look in the chat",function(){start="code";drawStart();scrollTo(0,0)}]].forEach(function(x){var b=btn("",x[1],x[3]);if(x[2])b.append(el("small","",x[2]));b.dataset.start=x[0];A.append(b)});o.append(A)}
 if(start){var b=btn("tick","Back",function(){start=null;chosen={};drawStart()});b.style.marginTop="12px";o.append(b)}return true}

/* ---- where the code stands: under "What have I done?", and in sight as long as the answer of the drill test is not copied */
function drawKeep(){var o=$("dones"),old=$("mycode");if(old)old.remove();var c=el("div","card");c.id="mycode";
 if(clash&&!start)c.append(clashcard(function(){draw();$("did").open=true}));
 else{c.append(el("h3","","Your code"),el("p","dim","One line with all your ticks. If the phone forgets them, or on another phone: paste it in, and all is back."),codebox());var d=el("details");d.append(el("summary","","Read a code in"));readbox(d,function(n){if(n<0)drawKeep();else{keepsay=n?"<b>"+n+" ticks read in.</b>":"<b>All of it was here already.</b>";draw();$("did").open=true}});c.append(d)}
 o.prepend(c);
 var w=$("keepdoor");if(w)w.remove();if(S.door&&out_()&&(S.kept||"").indexOf("drill "+S.door)<0&&!fin&&!asking&&!told&&started()){w=el("div","warn lead");w.id="keepdoor";w.append(codebox("<b>Keep your answer of the drill test.</b> This phone may forget it."));if($("nocard"))$("list").append(w);else $("now").append(w)}      /* the three lines of a NO come first */
 $("keep").textContent=!keeps?"THIS PHONE DOES NOT KEEP TICKS: they are gone when you close the page. Copy your code before.":(FRAMED?"This place may forget your ticks as soon as the app or the browser is closed. ":"Your ticks stay in this browser on this phone. Some phones empty it after a week without a visit, and the Claude app and the browser do not know each other's ticks. ")+"Copy your code, it stands under What have I done.";
 var u=$("undo");if(u&&out_()&&!$("copyhere")){var h=btn("tick","Copy my code",function(){copied(this,z)}),z=el("span","dim");h.id="copyhere";u.append(" ",h," ",z)}}
/* every redraw of the job list takes the lines in it away: put them back */
var drawDo0=drawDo;drawDo=function(){drawDo0();drawKeep()};
/* the page may not call somebody a late starter before it has asked what is done */
var lateset0=lateset;lateset=function(){if(started())lateset0()};
