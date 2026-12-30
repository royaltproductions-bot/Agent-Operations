// The "we listed it December 19" card as pure canvas, for Facebook (which blocks loading files from GitHub).
// Same content as ops/called_it_card.py. Copy the numbers from xavier/early-hits.json before each use.
function drawCard() {
  const c = document.createElement('canvas'); c.width = 1200; c.height = 1500; const x = c.getContext('2d');
  const F = (w, s) => `${w} ${s}px Inter, "Segoe UI", Arial, sans-serif`;
  const T = (t, X, Y, w, s, col, al = 'left', mw) => { x.font = F(w, s); while (mw && x.measureText(t).width > mw) { s -= 1; x.font = F(w, s) } x.fillStyle = col; x.textAlign = al; x.textBaseline = 'middle'; x.fillText(t, X, Y) };
  const R = (X, Y, W, H, r, col, st) => { x.beginPath(); x.roundRect(X, Y, W, H, r); x.fillStyle = col; x.fill(); if (st) { x.strokeStyle = st; x.lineWidth = 4; x.stroke() } };
  const GR = '#3df58c', YL = '#ffd02c', DIM = '#a5b2de', WH = '#fff';
  x.fillStyle = '#08132e'; x.fillRect(0, 0, 1200, 1500);
  T('XAVIER · ARI Operations', 60, 60, 700, 30, WH); T('OUR DEC 19 LIST', 1140, 60, 800, 28, YL, 'right');
  T('WE LISTED IT DECEMBER 19.', 600, 172, 900, 76, WH, 'center', 1080); T('TWO DAYS LATER:', 600, 264, 900, 76, WH, 'center', 1080);
  T('$64.7 MILLION', 600, 402, 900, 160, GR, 'center', 1080); T("showed up in Code Metal's SEC filing.", 600, 506, 700, 42, WH, 'center', 1080);
  T('PICK', 70, 592, 700, 24, DIM); T('FILED', 800, 592, 700, 24, DIM, 'right'); T('MONEY SO FAR', 1130, 592, 700, 24, DIM, 'right');
  const rows = [['Code Metal', 'AI that translates and checks code · ranked 35', 'Dec 21', '$64.7M'], ['ProStar Holdings', 'Maps buried pipes and cables · ranked 165', 'Dec 21', '$8.0M'],
    ['Jaguar Health', 'Stomach drugs from a rainforest tree · ranked 39', 'Dec 29', '$2.0M'], ['Cycle Labs', 'Software testing · ranked 76', 'Dec 28', '$1.3M']];
  rows.forEach(([n, s, d, m], i) => {
    const y = 624 + i * 140;
    R(52, y, 1096, 124, 18, i ? '#15234c' : '#153a3d', i ? null : GR);
    T(n, 80, y + 41, 700, 44, WH); T(s, 80, y + 90, 500, 26, DIM, 'left', 570); T(d, 800, y + 62, 700, 36, WH, 'right'); T(m, 1120, y + 62, 900, 56, GR, 'right');
  });
  T('4 of 200 picks filed in the first 11 days, over the holidays.', 600, 1226, 700, 38, WH, 'center', 1080);
  T('The other 196 have until March 19.', 600, 1280, 700, 38, YL, 'center', 1080);
  T('Some of this money came in before the filing: companies report it afterward.', 600, 1366, 500, 25, DIM, 'center', 1080);
  T('Source: SEC Form D filings, Dec 21 to 29, 2026. Not investment advice.', 600, 1402, 500, 25, DIM, 'center', 1080);
  return c;
}
