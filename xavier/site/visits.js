// Counts visits and buy clicks with Abacus, a free public counter. No cookies, no visitor details sent on purpose.
// Totals land in xavier/TRAFFIC.md. To leave your own visits out, run localStorage.nocount=1 in the browser console.
(() => {
  // Search robots open our pages too; they are not visitors.
  const robot = /bot|crawl|spider|slurp|google-?inspection|headless|lighthouse|preview|facebookexternalhit/i.test(navigator.userAgent);
  let off = robot || navigator.webdriver || navigator.globalPrivacyControl || navigator.doNotTrack === "1" || !location.hostname.endsWith(".static.hf.space");
  try { off = off || localStorage.nocount } catch {}
  if (off) return;
  const hit = key => fetch("https://abacus.jasoncameron.dev/hit/xavier-ari-operations/" + key, {keepalive: true, credentials: "omit", referrerPolicy: "no-referrer"}).catch(() => {});
  window.xavierHit = hit;  // lets a page count its own events, such as a finished game
  const file = (location.pathname.split("/").pop() || "index.html").replace(/\.html$/, "");
  const page = /^(401k-auditor-|top-100-)/.test(file) ? "firm-pages" : /^top-401k/.test(file) ? "state-auditors" : /^companies-needing/.test(file) ? "state-audits" : /^most-funded/.test(file) ? "state-funding" : /-stock-dilution-2026$/.test(file) ? "stock-pages" : file;
  hit("page-" + page);
  let from = "";
  try { from = new URL(document.referrer).hostname } catch {}
  if (from !== location.hostname) {
    const known = [["bluesky", /bsky\.app$/], ["x", /(^|\.)(t\.co|x\.com|twitter\.com)$/], ["facebook", /facebook\.com$/], ["google", /(^|\.)google\./], ["bing", /bing\.com$/], ["substack", /substack\.com$/], ["huggingface", /(huggingface\.co|\.hf\.space)$/], ["github", /github\.com$/], ["producthunt", /producthunt\.com$/]];
    // Phone apps often hide where a visitor came from, so our own links can say it: page.html?from=bluesky
    const tag = new URLSearchParams(location.search).get("from");
    const tagged = known.find(k => k[0] === tag) || (tag === "tiktok" && ["tiktok"]);
    hit("from-" + (tagged ? tagged[0] : from ? (known.find(k => k[1].test(from)) || ["other"])[0] : "unknown"));
  }
  document.addEventListener("click", e => {
    const a = e.target.closest && e.target.closest("a[href]");
    if (!a) return;
    if (a.hostname === "buy.stripe.com") hit("buy-" + page);
    else if (a.hostname === "xavierdatalabs.substack.com") hit("email-" + page);
  }, true);
})();
