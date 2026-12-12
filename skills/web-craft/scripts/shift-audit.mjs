// Clicks every tab of every [role=tablist] on a page and samples where the
// markers below it sit, every 40 ms for 1 s after each click. Reports how far
// they moved during the switch and after it settled. Both must be 0px.
//
//   node shift-audit.mjs http://localhost:5173/ 1440 "section h2, footer"
//
// The third argument selects the markers (default: every h2 plus the footer).
import { open } from "./cdp.mjs";

const [, , url = "http://localhost:5173/", width = "1440", markers = "h2, footer"] = process.argv;
const page = await open(url, { width: +width });
const out = await page.ev(`(async () => {
  document.querySelectorAll('video').forEach(v => { v.pause(); v.removeAttribute('autoplay'); });
  const marks = () => [...document.querySelectorAll(${JSON.stringify(markers)})].map(h => h.getBoundingClientRect().top + scrollY);
  const report = [];
  for (const list of document.querySelectorAll('[role=tablist]')) {
    const tabs = [...list.querySelectorAll('[role=tab]')];
    if (!tabs.length || !list.offsetParent) continue;
    const name = (list.getAttribute('aria-label') || list.className).slice(0, 40);
    const top = list.getBoundingClientRect().top + scrollY;
    const base = marks();
    const below = base.map((y, i) => (y > top ? i : -1)).filter(i => i >= 0);
    let during = 0, settled = 0;
    for (const order of [tabs, [...tabs].reverse()]) for (const tab of order) {
      const before = marks();
      tab.click();
      for (let k = 0; k < 25; k++) {
        await new Promise(r => setTimeout(r, 40));
        const now = marks();
        for (const i of below) during = Math.max(during, Math.abs(now[i] - before[i]));
      }
      const after = marks();
      for (const i of below) settled = Math.max(settled, Math.abs(after[i] - base[i]));
    }
    report.push(name + ': ' + tabs.length + ' tabs, moved during switch ' + Math.round(during) + 'px, settled ' + Math.round(settled) + 'px');
  }
  return report;
})()`);
console.log(`width ${width}\n` + out.join("\n"));
await page.close();
