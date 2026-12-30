// Draws "Moderna beat every AI stock": the six best S&P 500 stocks of 2026 next to six household names that sank.
// Pure canvas, so the same code runs locally (ops/render_card.sh) and inside Facebook.
// Sources read 30 Dec 2026: historyofmarket.com (total return, Dec 31, 2025 close to Dec 29, 2026 close; top six match chartrow.com),
// Benzinga (Moderna cancer vaccine, Tesla +743% in 2020), Invezz (why FICO, Coinbase, Intuit and Lululemon fell).
function drawCard() {
  const c = document.createElement('canvas'); c.width = 1200; c.height = 1500; const x = c.getContext('2d');
  const F = (w, s) => `${w} ${s}px Inter, "Segoe UI", Arial, sans-serif`;
  const T = (t, X, Y, w, s, col, al = 'left', mw) => { x.font = F(w, s); while (mw && x.measureText(t).width > mw) { s -= 1; x.font = F(w, s) } x.fillStyle = col; x.textAlign = al; x.textBaseline = 'middle'; x.fillText(t, X, Y) };
  const R = (X, Y, W, H, r, col) => { x.beginPath(); x.roundRect(X, Y, W, H, r); x.fillStyle = col; x.fill() };
  const BG = '#07110c', GR = '#22e07a', RD = '#ff5360', DIM = '#a3b5aa', WH = '#fff', INK = '#04140b';
  x.fillStyle = BG; x.fillRect(0, 0, 1200, 1500);
  x.fillStyle = GR; x.fillRect(0, 0, 1200, 470);
  // rising line behind the headline
  x.save(); x.globalAlpha = .16; x.strokeStyle = '#003d1d'; x.lineWidth = 26; x.lineJoin = 'round'; x.beginPath(); [[-20, 440], [250, 415], [430, 430], [620, 370], [760, 385], [900, 170], [1010, 210], [1220, 40]].forEach(([a, b], i) => i ? x.lineTo(a, b) : x.moveTo(a, b)); x.stroke(); x.restore();
  T('XAVIER · ARI Operations', 60, 50, 700, 28, INK); T('S&P 500 STOCKS IN 2026', 1140, 50, 800, 26, INK, 'right');
  T('MODERNA BEAT EVERY AI STOCK', 600, 134, 900, 80, INK, 'center', 1080);
  T('+751%', 600, 276, 900, 210, INK, 'center', 1080);
  T('The COVID shot company is back, on hopes for a cancer vaccine.', 600, 418, 700, 36, INK, 'center', 1080);
  const col = (X, title, k, rows) => {
    T(title, X + 265, 522, 900, 32, k, 'center', 520);
    rows.forEach(([n, s, v], i) => {
      const y = 556 + i * 130, m = y + 59;
      R(X, y, 530, 118, 18, i || k === RD ? '#13211a' : '#0f4a2a');
      T(n, X + 26, m - 19, 800, 38, WH, 'left', 280); T(s, X + 26, m + 25, 500, 23, DIM, 'left', 300); T(v, X + 508, m, 900, 54, k, 'right', 185);
    });
  };
  col(50, 'THE SIX BEST', GR, [['Moderna', 'Vaccines', '+751%'], ['Sandisk', 'Memory chips', '+192%'], ['Dell', 'AI servers', '+187%'], ['Okta', 'Login security', '+180%'], ['Palo Alto Networks', 'Cybersecurity', '+176%'], ['Fortinet', 'Cybersecurity', '+162%']]);
  col(620, 'BIG NAMES THAT SANK', RD, [['FICO', 'Your credit score', '-63%'], ['Intuit', 'TurboTax, QuickBooks', '-58%'], ['Coinbase', 'Crypto trading', '-57%'], ['Reddit', 'You know this one', '-53%'], ['Lululemon', 'Leggings', '-53%'], ['Nike', 'Sneakers', '-46%']]);
  T('The whole S&P 500: +9%. Moderna is on pace to beat Tesla’s 743% in 2020, this century’s record.', 600, 1372, 700, 30, WH, 'center', 1100);
  T('Dec 31, 2025 to Dec 29, 2026, dividends included. The right side is a selection, not the six worst. Not advice.', 600, 1418, 500, 23, DIM, 'center', 1100);
  T('Sources: History of Market, Benzinga, Invezz', 600, 1454, 500, 23, DIM, 'center', 1100);
  return c;
}
