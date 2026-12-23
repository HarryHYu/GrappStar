/* KEEP TWICE begin. One text, the same in every page (testkit/tests/keep_twice_test.js compares). Source: testkit/tools/keep_twice.js
   Why: when a page is opened as a file, localStorage sometimes answers "empty" for a whole visit although the numbers are there (seen in 1 of 4 to 1 of 10 fast
   reloads, Chromium). A page that then saves writes over everything. So: keep the text in localStorage AND in IndexedDB, count the saves, take the newer one,
   and write nothing before both were asked. read(): what localStorage says now. write(text): keep it. better(text): called when the other store knows more.
   both(mine, theirs): optional, joins two texts when a second open page has saved. state(ok): can this browser keep anything? */
function keepTwice(KEY, better, state, both) {
  "use strict";
  var N = KEY + "#n", n = 0, ready = false, waiting = null, line = Promise.resolve();
  function ls(f) { try { return f(window.localStorage); } catch (e) { return null; } }
  function db(f) {
    var work = new Promise(function (yes, no) {
      var q = window.indexedDB.open("keep_twice:" + KEY, 1);
      q.onupgradeneeded = function () { q.result.createObjectStore("s"); }; q.onerror = q.onblocked = function () { no(q.error); };
      q.onsuccess = function () { var d = q.result, out, t; try { t = d.transaction("s", "readwrite"); } catch (e) { d.close(); no(e); return; }
        t.oncomplete = function () { d.close(); yes(out); }; t.onerror = t.onabort = function () { d.close(); no(t.error); };
        var s = t.objectStore("s"), g = s.get("a"); g.onsuccess = function () { out = f(g.result || null, s); }; };
    });
    return Promise.race([work, new Promise(function (_, no) { setTimeout(function () { no(new Error("slow")); }, 4000); })]);
  }
  function lsWrite(t) { return !!ls(function (l) { l.setItem(KEY, t); l.setItem(N, String(n)); return l.getItem(KEY) === t; }); }
  function write(t) {
    if (!ready) { waiting = t; return; }
    var was = n; n = was + 1; var a = lsWrite(t), mine = n;
    line = line.then(function () { return db(function (o, s) { var x = t, k = mine; if (o && o.n > was && both) { x = both(t, o.t); k = o.n + 1; } else if (o && o.n >= k) k = o.n + 1; s.put({ n: k, t: x }, "a"); return { n: k, t: x }; }); })
      .then(function (r) { if (r.n > n) n = r.n; if (r.t !== t && mine + 1 >= n) { lsWrite(r.t); better(r.t); } state(true); }, function () { state(a); });
  }
  var first = db(function (o) { return o; }).then(function (o) { return { o: o, ok: true }; }, function () { return { o: null, ok: false }; }).then(function (r) {
    var m = +ls(function (l) { return l.getItem(N); }) || 0, here = ls(function (l) { return l.getItem(KEY); }), can = r.ok || !!ls(function (l) { l.setItem(KEY + "#try", "1"); var y = l.getItem(KEY + "#try") === "1"; l.removeItem(KEY + "#try"); return y; });
    n = Math.max(m, r.o ? r.o.n : 0); ready = true; state(can);
    if (r.o && (here === null || r.o.n > m)) { waiting = null; better(r.o.t); }                    /* localStorage was blind or old */
    else if (waiting !== null) { var w = waiting; waiting = null; write(w); } else if (here !== null && !r.o && r.ok) write(here);      /* numbers of the older page: make the second copy */
  });
  return { read: function () { return ls(function (l) { return l.getItem(KEY); }); }, write: write, done: function () { return first.then(function () { return line; }); } };
}
/* KEEP TWICE end */
