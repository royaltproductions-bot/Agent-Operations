// Draws "Google got hacked on Christmas": seven well-known companies that told the SEC about a serious cyber incident in 2026.
// Pure canvas, so the same code runs locally (ops/render_card.sh) and inside Facebook.
// Sources read 30 Dec 2026: StockTitan's copy of Alphabet's 8-K (Dec 29), BleepingComputer (AGCO), The Record (International Bancshares),
// Insurance Journal (Boston Scientific), The Star (Amgen), Healthcare Dive (Stryker), The Block (Bitcoin Depot).
// The 21 companies: 19 with a first Item 1.05 report through Dec 8 (Stingrai's list) plus Stryker's 8-K/A and Alphabet's Dec 29 filing.
function drawCard() {
  const c = document.createElement('canvas'); c.width = 1200; c.height = 1500; const x = c.getContext('2d');
  const F = (w, s) => `${w} ${s}px Inter, "Segoe UI", Arial, sans-serif`;
  const T = (t, X, Y, w, s, col, al = 'left', mw) => { x.font = F(w, s); while (mw && x.measureText(t).width > mw) { s -= 1; x.font = F(w, s) } x.fillStyle = col; x.textAlign = al; x.textBaseline = 'middle'; x.fillText(t, X, Y) };
  const R = (X, Y, W, H, r, col) => { x.beginPath(); x.roundRect(X, Y, W, H, r); x.fillStyle = col; x.fill() };
  const BG = '#0b0c10', RED = '#ff2e3f', DIM = '#a4a9b8', ROW = '#171a22', WH = '#fff';
  x.fillStyle = BG; x.fillRect(0, 0, 1200, 1500);
  x.fillStyle = RED; x.fillRect(0, 0, 1200, 408);
  // open padlock behind the headline
  x.save(); x.globalAlpha = .13; x.strokeStyle = '#000'; x.lineWidth = 46; x.beginPath(); x.arc(985, 150, 100, Math.PI, Math.PI * 1.93); x.stroke(); x.beginPath(); x.moveTo(885, 148); x.lineTo(885, 230); x.stroke(); R(830, 215, 310, 250, 30, '#000'); x.restore();
  x.fillStyle = BG; x.fillRect(0, 408, 1200, 80);
  T('XAVIER · ARI Operations', 60, 50, 700, 28, WH); T('SEC FILING, DEC 29', 1140, 50, 800, 26, WH, 'right');
  T('GOOGLE GOT HACKED', 600, 154, 900, 112, WH, 'center', 1090);
  T('ON CHRISTMAS', 600, 278, 900, 140, '#14060a', 'center', 1090);
  T('It has company. Look who else had to tell the SEC in 2026.', 600, 372, 700, 34, WH, 'center', 1090);
  T('COMPANY', 80, 446, 800, 23, DIM); T('WHEN IT HAPPENED', 1120, 446, 800, 23, DIM, 'right');
  const rows = [['Google', 'Code for two Gemini 4 AI models copied', 'Dec 24-25'], ['International Bancshares', 'Texas bank: Social Security and account numbers stolen', 'Nov 25-26'],
    ['AGCO', 'Massey Ferguson tractors: farm-tech orders held up', 'Nov 15'], ['Boston Scientific', 'Heart devices: factories and shipping disrupted', 'Aug 25'],
    ['Amgen', 'Drugmaker: patient information taken', 'July'], ['Bitcoin Depot', 'Bitcoin ATMs: about $3.7 million in crypto stolen', 'March 23'], ['Stryker', 'Hospital beds, implants: about 40,000 laptops wiped', 'March 11']];
  rows.forEach(([n, s, w], i) => {
    const y = 472 + i * 122, m = y + 56, hot = !i;
    R(50, y, 1100, 112, 18, hot ? RED : ROW);
    T(n, 80, m - 20, 800, 46, WH); T(s, 80, m + 28, 500, 27, hot ? WH : DIM, 'left', 780); T(w, 1120, m, 900, 44, hot ? WH : '#ff7a85', 'right');
  });
  T('At least 21 companies reported a serious cyber incident this way in 2026.', 600, 1362, 700, 30, WH, 'center', 1100);
  T('Google says it found no sign that customer or user data was touched.', 600, 1408, 500, 24, DIM, 'center', 1100);
  T('Sources: SEC filings via StockTitan, BleepingComputer, The Record, Insurance Journal, The Star, Healthcare Dive, The Block, Stingrai', 600, 1446, 500, 20, DIM, 'center', 1100);
  return c;
}
