// A tiny headless-Chromium harness over the DevTools protocol, for checking a
// page the way a reader sees it. No dependencies (Node 22+).
//
//   import { open } from "./cdp.mjs";
//   const page = await open("http://localhost:5173/", { width: 1440 });
//   await page.shot("/tmp/x/hero.png", { selector: "#install", scale: 1 });
//   await page.click(640, 300);                 // a real pointer click
//   console.log(await page.ev("document.title"));
//   await page.close();
//
// Each call gets its own profile directory and port, so runs never touch the
// user's own browser; `close()` kills exactly that process.
import { spawn } from "node:child_process";
import { mkdtempSync, writeFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

export async function open(url, { width = 1440, height = 1000, port = 9300 + Math.floor(Math.random() * 600), wait = 5000, browser = "chromium" } = {}) {
  const profile = mkdtempSync(join(process.env.TMPDIR || tmpdir(), "web-craft-"));
  const chrome = spawn(browser, ["--headless=new", `--remote-debugging-port=${port}`, `--window-size=${width},${height}`, `--user-data-dir=${profile}`, "about:blank"], { stdio: "ignore" });
  let targets;
  for (let k = 0; k < 40 && !targets; k++) {
    await sleep(150);
    targets = await fetch(`http://127.0.0.1:${port}/json`).then((r) => r.json()).catch(() => undefined);
  }
  const ws = new WebSocket(targets.find((t) => t.type === "page").webSocketDebuggerUrl);
  await new Promise((r) => (ws.onopen = r));
  let id = 0;
  const pending = new Map();
  ws.onmessage = (e) => {
    const m = JSON.parse(e.data);
    pending.get(m.id)?.(m);
  };
  const send = (method, params = {}) =>
    new Promise((r) => {
      const i = ++id;
      pending.set(i, r);
      ws.send(JSON.stringify({ id: i, method, params }));
    });
  const ev = async (expression) => {
    const r = await send("Runtime.evaluate", { expression, returnByValue: true, awaitPromise: true });
    if (r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails));
    return r.result.result.value;
  };
  await send("Emulation.setDeviceMetricsOverride", { width, height, deviceScaleFactor: 1, mobile: width < 700 });
  await send("Page.navigate", { url });
  await sleep(wait);

  return {
    send,
    ev,
    sleep,
    /** A screenshot of a selector's box (page coordinates), or of `clip`, or of the viewport. */
    async shot(path, { selector, clip, pad = 10, scale = 1 } = {}) {
      if (selector) {
        clip = await ev(`(() => { const b = document.querySelector(${JSON.stringify(selector)}).getBoundingClientRect(); return { x: b.left - ${pad}, y: b.top + scrollY - ${pad}, width: b.width + ${2 * pad}, height: b.height + ${2 * pad} }; })()`);
      }
      clip ??= await ev(`({ x: 0, y: scrollY, width: innerWidth, height: innerHeight })`);
      // Capturing beyond the viewport lays the page out again in a taller
      // viewport, which moves fixed elements (a sticky header lands mid-shot).
      // Only do it when the clip really does not fit on screen.
      const view = await ev(`({ top: scrollY, height: innerHeight })`);
      const fits = clip.y >= view.top && clip.y + clip.height <= view.top + view.height;
      const r = await send("Page.captureScreenshot", { format: "png", clip: { ...clip, scale }, captureBeyondViewport: !fits });
      writeFileSync(path, Buffer.from(r.result.data, "base64"));
    },
    /** A real click at viewport coordinates, so hit-testing decides what it lands on. */
    async click(x, y) {
      for (const type of ["mousePressed", "mouseReleased"]) await send("Input.dispatchMouseEvent", { type, x, y, button: "left", buttons: type === "mousePressed" ? 1 : 0, clickCount: 1 });
    },
    async move(x, y, held = false) {
      await send("Input.dispatchMouseEvent", { type: "mouseMoved", x, y, buttons: held ? 1 : 0, button: held ? "left" : "none" });
    },
    /** Freeze every running animation at a fraction of its run, to screenshot a mid-frame. */
    async freeze(fraction = 0.5, match = "") {
      await ev(`document.getAnimations().forEach(a => { if (${JSON.stringify(match)} && a.animationName !== ${JSON.stringify(match)}) return; const t = a.effect.getTiming(); a.pause(); a.currentTime = (t.delay || 0) + ${fraction} * t.duration; })`);
    },
    async close() {
      ws.close();
      chrome.kill();
      await sleep(300);
      rmSync(profile, { recursive: true, force: true });
    },
  };
}
