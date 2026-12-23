# Which pages keep something the student typed?

Checked on 24 December 2026 (UTC 23 December). **The fault:** when a page is opened as a file, `localStorage` sometimes answers "empty" for a whole visit, although the numbers are there. Seen here in 1 of 3 to 1 of 10 fast reloads, in Chromium on a computer. **Not tried on a real phone.** A page that saves during such a visit writes over the older numbers.

"Old version" was tried with a visit that was made blind on purpose. "Now" = `keep_twice_test.js`: 24 fast reloads for each page, a visit made blind on purpose, and one more save after it.

| Page | What it keeps | Old version: blind visit, nothing typed | Old version: after the next save | Now |
|---|---|---|---|---|
| `testkit/enter.html` | **measurements** | safe | **overwritten** | repaired |
| `docs/next_version/anchor_tests/results/ENTER_PULLS.html` | **measurements** | **overwritten** | **overwritten** | repaired, own test |
| `docs/learn/judges/judges.html` | answers, **the student's own numbers** | **overwritten** | **overwritten** | repaired |
| `docs/learn/practice/index.html` | progress, own key words | safe | **overwritten** | repaired |
| `docs/build/wire_guide_launcher.html` and its copy in `docs/student` | ticks: which wires are measured | **overwritten** | **overwritten** | repaired |
| `kedge/pack_v37/wire_guide.html`, `kedge/pack_v38/wire_guide.html` | the same for the dart | **overwritten** (38 tried, 37 has the same lines) | **overwritten** | repaired |
| `base/print_sets/BUILD_IN_3D.html` | how far you are | **overwritten** | **overwritten** | repaired, one blind visit tried by hand |
| `docs/build/fix_it/fix_it.html` | only which question is open | | | left alone |
| `jetson/grappstar/ui/static/app.js` | only a stop order for the next load (`sessionStorage`) | | | left alone, no typed input |
| `site/`, `kedge/vendor` | nothing typed | | | left alone |

Older copies inside zip files and in `kedge/dist_*` were not opened.

## How it works now

`testkit/tools/keep_twice.js` is one short text that stands in every repaired page. It keeps everything in two stores of the browser, counts the saves, takes the newer one, and writes nothing before both were asked. Change it there, copy it into the pages (or run their build scripts), then run `node testkit/tests/keep_twice_test.js`. It fails if one page has an older text.

**What it cannot do:** a private window forgets everything when it is closed, and some phones empty the browser after some days. No page can prevent that. So both pages for measurements now say that the numbers live only on this phone, and ask for a copy **tonight**.
