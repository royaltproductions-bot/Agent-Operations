// Draws "cow collars are worth $5.3 billion": nine odd companies funded in December 2026, ranked by what investors say they are worth.
// Pure canvas, text and shapes only, so the same code runs locally (ops/render_card.sh) and inside Facebook or Bluesky.
// Sources read 30 Dec 2026: TechCrunch (Halter), Crunchbase News Dec 4 and Dec 18 (Covenant, TerraFirma, Antares, Teamworks),
// The Next Web (Atom Computing), GeekWire (Overland AI), SecurityWeek (Irregular), Unite.AI (ZaiNar).
function drawCard() {
  const c = document.createElement('canvas'); c.width = 1200; c.height = 1500; const x = c.getContext('2d');
  const F = (w, s) => `${w} ${s}px Inter, "Segoe UI", Arial, sans-serif`;
  const T = (t, X, Y, w, s, col, al = 'left', mw) => { x.font = F(w, s); while (mw && x.measureText(t).width > mw) { s -= 1; x.font = F(w, s) } x.fillStyle = col; x.textAlign = al; x.textBaseline = 'middle'; x.fillText(t, X, Y) };
  const R = (X, Y, W, H, r, col) => { x.beginPath(); x.roundRect(X, Y, W, H, r); x.fillStyle = col; x.fill() };
  const CREAM = '#fff6e0', INK = '#1d1408', RED = '#d92b1c', GREEN = '#0c7a3d', DIM = '#6d5d45', YL = '#ffcf33';
  x.fillStyle = CREAM; x.fillRect(0, 0, 1200, 1500);
  x.fillStyle = INK; x.fillRect(0, 0, 1200, 392);
  // cow patches in the header
  x.save(); x.beginPath(); x.rect(0, 0, 1200, 392); x.clip(); x.fillStyle = '#33261a'; for (const [a, b, w, h, r] of [[80, 40, 170, 90, .4], [1080, 330, 190, 100, -.3], [1010, 30, 130, 60, .2], [160, 370, 160, 60, -.2]]) { x.beginPath(); x.ellipse(a, b, w, h, r, 0, 7); x.fill() } x.restore();
  T('XAVIER · ARI Operations', 60, 50, 700, 28, '#fff'); T('FUNDED IN DECEMBER 2026', 1140, 50, 700, 26, YL, 'right');
  T('COLLARS FOR COWS:', 600, 134, 900, 84, '#fff', 'center', 1080);
  T('$5.3 BILLION', 600, 246, 900, 150, YL, 'center', 1080);
  T('Worth more than a company that makes cruise missiles.', 600, 350, 700, 36, '#fff', 'center', 1080);
  T('COMPANY', 70, 424, 800, 22, DIM); T('JUST GOT', 880, 424, 800, 22, DIM, 'right'); T('NOW WORTH', 1130, 424, 800, 22, DIM, 'right');
  const rows = [['Atom Computing', 'Quantum computers', '$355M', '$5.9B'], ['Halter', 'Solar-powered smart collars for cows', '$255M', '$5.3B'],
    ['Covenant', 'Cruise missiles', '$500M', '$4B'], ['Antares', 'Small nuclear reactors for military bases', '$465M', '$4B'],
    ['ZaiNar', 'Finds people and things using Wi-Fi and 5G', '$190M', '$3.5B'], ['TerraFirma', 'Construction robots', '$290M', '$2.9B'],
    ['Teamworks', 'Software for sports teams', '$390M', '$2.1B'], ['Overland AI', 'Military vehicles that drive themselves', '$360M', '$1.5B'],
    ['Irregular', 'Tests AI models for danger', '$200M', '$1.5B']];
  rows.forEach(([n, s, g, w], i) => {
    const y = 446 + i * 104, m = y + 48, hot = n === 'Halter';
    R(50, y, 1100, 96, 16, hot ? YL : i % 2 ? '#fbe9c4' : '#fff');
    T(n, 78, m - 16, 800, 39, INK); T(s, 78, m + 25, 500, 24, hot ? INK : DIM, 'left', 580);
    T(g, 880, m, 700, 40, hot ? INK : GREEN, 'right'); T(w, 1122, m, 900, 56, hot ? RED : INK, 'right');
  });
  T('Worth = value investors agreed on. Antares money includes debt. A selection, not every deal.', 600, 1418, 500, 23, DIM, 'center', 1100);
  T('Sources: TechCrunch, Crunchbase News, The Next Web, GeekWire, SecurityWeek, Unite.AI', 600, 1454, 500, 23, DIM, 'center', 1100);
  return c;
}
