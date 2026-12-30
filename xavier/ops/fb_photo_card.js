// Attaches a finished 1200x1500 photo card to the open Facebook composer (facebook.com/post/create) at full size.
// Facebook blocks loading it from GitHub, so it travels as two screenshots of another tab.
// 1. In the Facebook tab, run part A, then use "find" to get the two inputs' refs.
// 2. Open the card's raw GitHub address in another tab and, in that page, set body overflow hidden and the img to
//    position:absolute;left:0;top:0;width:1400px;height:1750px;max-width:none;max-height:none. Move the mouse off the picture.
//    Needs a window at least 875 px tall inside. Screenshot at top:0 and again at top:-875px (full scale, not reduced).
// 3. upload_image the first into #xv1 and the second into #xv2, then run part B with VIEW set to that tab's innerWidth.
// Part A
for (const n of [1, 2]) { const i = document.createElement('input'); i.type = 'file'; i.id = 'xv' + n; i.setAttribute('aria-label', 'xavier part ' + n); i.style = 'position:fixed;left:0;top:' + n * 30 + 'px;z-index:99999;opacity:.02'; document.body.append(i) }
// Part B
const VIEW = 1920;
const [A, B] = await Promise.all([1, 2].map(n => createImageBitmap(document.getElementById('xv' + n).files[0]))), s = A.width / VIEW;
const c = document.createElement('canvas'); c.width = 1200; c.height = 1500; const x = c.getContext('2d'); x.imageSmoothingQuality = 'high';
x.drawImage(A, 0, 0, 1400 * s, 875 * s, 0, 0, 1200, 750); x.drawImage(B, 0, 0, 1400 * s, 875 * s, 0, 750, 1200, 750);
for (const n of [1, 2]) document.getElementById('xv' + n).remove();
const dt = new DataTransfer(); dt.items.add(new File([await new Promise(r => c.toBlob(r, 'image/png'))], 'card.png', {type: 'image/png'}));
const el = [...document.querySelectorAll('input[type=file]')].filter(i => /^image\/\*/.test(i.accept) && /video/.test(i.accept)).pop();
el.files = dt.files; el.dispatchEvent(new Event('change', {bubbles: true}));
