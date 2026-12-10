// A. Squirrel, drawn as SVG. squirrel({eyes, arms, props, bandana}) returns an <svg> string.
// eyes: 'open' | 'happy' | 'proud' | 'wink'
// arms: 'rest' | 'hold' | 'up' | 'hug'
// props: list of 'pen', 'paper', 'phone', 'acorn-up', 'golden', 'hat', 'backpack', 'badge', 'crown', 'cap'
// Style: flat vector, one shadow tone per surface (light from the upper left), no outlines.
(function () {
  const C = {
    fur: '#c27a40', furSh: '#a3602d', furDk: '#7f4520',
    tail: '#b8703a', tailSh: '#97582b', tailHi: '#d89a5c',
    cream: '#f8e8d0', creamSh: '#ead0ab',
    ink: '#2a1a10', nose: '#3b2416', blush: '#f0a08f', earIn: '#eab59c',
    green: '#2e7d4f', greenSh: '#21603b', gold: '#e8c66a', goldSh: '#c99a33',
  };
  let uid = 0;

  // A surface with a shadow tone: the lit fill is the same shape nudged up-left and clipped to itself.
  function shaded(d, base, shade, id, dx = -6, dy = -5) {
    return `<clipPath id="${id}"><path d="${d}"/></clipPath><path d="${d}" fill="${shade}"/>` +
      `<path d="${d}" fill="${base}" transform="translate(${dx} ${dy})" clip-path="url(#${id})"/>`;
  }
  const mirror = (s) => `<g transform="translate(184 0) scale(-1 1)">${s}</g>`;

  const TAIL = 'M108,202 C150,212 202,196 206,156 C210,124 190,110 192,86 C194,62 216,48 208,24 C200,0 160,-4 142,12 C128,26 132,50 150,52 C162,52 166,40 158,34 C170,40 172,58 164,76 C156,94 144,108 144,130 C144,152 136,172 108,180 Z';
  const TAIL_HI = 'M150,192 C178,184 190,164 188,142 C186,118 170,104 174,82 C177,64 190,54 188,34 C198,52 186,68 186,86 C186,106 202,120 200,144 C198,170 180,188 150,192 Z';
  const BODY = 'M92,110 C121,110 139,133 140,162 C141,190 122,206 92,206 C62,206 43,190 44,162 C45,133 63,110 92,110 Z';
  const BELLY = 'M92,130 C108,130 119,146 119,167 C119,188 107,200 92,200 C77,200 65,188 65,167 C65,146 76,130 92,130 Z';
  const HAUNCH = 'M46,178 C44,158 58,148 72,154 C86,160 88,186 76,198 C64,208 48,198 46,178 Z';
  const FOOT = 'M50,207 C48,199 58,195 72,196 C86,197 94,203 90,208 C86,213 56,214 50,207 Z';
  const HEAD = 'M92,46 C118,46 134,62 136,82 C137,93 134,100 130,105 C136,109 132,117 124,117 C116,125 105,129 92,129 C79,129 68,125 60,117 C52,117 48,109 54,105 C50,100 47,93 48,82 C50,62 66,46 92,46 Z';
  const MUZZLE = 'M92,95 C104,95 115,100 117,108 C119,118 108,126 92,126 C76,126 65,118 67,108 C69,100 80,95 92,95 Z';
  const EAR = 'M60,68 C48,52 46,30 54,14 C68,20 84,38 86,56 Z';
  const EAR_IN = 'M62,59 C55,47 55,34 58,25 C66,31 75,42 77,53 Z';
  const TUFT = 'M53,20 C50,12 51,5 55,0 C56,6 59,9 63,11 C62,15 60,19 58,22 Z';

  function eyesSvg(kind) {
    const eye = (x) => `<ellipse cx="${x}" cy="84" rx="8" ry="10.5" fill="${C.ink}"/><circle cx="${x + 2.8}" cy="79.5" r="3.2" fill="#fff"/><circle cx="${x - 2.6}" cy="89" r="1.4" fill="#fff" opacity=".85"/>`;
    const arc = (x) => `<path d="M${x - 9},87 Q${x},75 ${x + 9},87" stroke="${C.ink}" stroke-width="4.5" fill="none" stroke-linecap="round"/>`;
    const brow = (x) => `<path d="M${x - 9},69 Q${x},64 ${x + 9},69" stroke="${C.furDk}" stroke-width="3.6" fill="none" stroke-linecap="round"/>`;
    if (kind === 'happy') return arc(77) + arc(107) + brow(77) + brow(107);
    if (kind === 'wink') return eye(77) + arc(107) + brow(77) + brow(107);
    if (kind === 'proud') {
      // Half-closed lids and level brows: satisfied, official.
      const lid = (x) => `<ellipse cx="${x}" cy="85" rx="8" ry="9" fill="${C.ink}"/><circle cx="${x + 2.6}" cy="85" r="2.4" fill="#fff"/><path d="M${x - 10},80 H${x + 10} V72 H${x - 10} Z" fill="${C.fur}"/><path d="M${x - 9.5},80.5 Q${x},78 ${x + 9.5},80.5" stroke="${C.ink}" stroke-width="3" fill="none" stroke-linecap="round"/>`;
      return lid(77) + lid(107) + `<path d="M68,70 Q77,67 86,71" stroke="${C.furDk}" stroke-width="3.6" fill="none" stroke-linecap="round"/><path d="M98,71 Q107,67 116,70" stroke="${C.furDk}" stroke-width="3.6" fill="none" stroke-linecap="round"/>`;
    }
    return eye(77) + eye(107) + brow(77) + brow(107);
  }

  function face(eyes, id) {
    const smile = eyes === 'happy'
      ? `<clipPath id="${id('mo')}"><path d="M83,107 Q92,121 101,107 Z"/></clipPath><path d="M83,107 Q92,121 101,107 Z" fill="${C.nose}"/><g clip-path="url(#${id('mo')})"><ellipse cx="92" cy="117" rx="7" ry="4.5" fill="#e98a83"/><rect x="88.6" y="106" width="3.2" height="4.4" rx="1" fill="#fff"/><rect x="92.2" y="106" width="3.2" height="4.4" rx="1" fill="#fff"/></g>`
      : `<path d="M92,104 V107.5 M84,107 Q88,112 92,107.5 Q96,112 100,107" stroke="${C.nose}" stroke-width="2.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/><rect x="88.6" y="108.6" width="3.2" height="4.6" rx="1" fill="#fff"/><rect x="92.2" y="108.6" width="3.2" height="4.6" rx="1" fill="#fff"/>`;
    return eyesSvg(eyes) +
      `<ellipse cx="60" cy="100" rx="6" ry="4" fill="${C.blush}" opacity=".6"/><ellipse cx="124" cy="100" rx="6" ry="4" fill="${C.blush}" opacity=".6"/>` +
      `<path d="M85.5,99.5 C85.5,96 98.5,96 98.5,99.5 C98.5,102.5 94.5,105 92,105 C89.5,105 85.5,102.5 85.5,99.5 Z" fill="${C.nose}"/><ellipse cx="89.5" cy="98.8" rx="2.2" ry="1.2" fill="#fff" opacity=".45"/>` +
      smile;
  }

  // Short forearms with the lit side up-left, ending in paws with two toe creases.
  function paw(x, y, r = 0) {
    return `<g transform="rotate(${r} ${x} ${y})"><ellipse cx="${x}" cy="${y}" rx="10.5" ry="8.5" fill="${C.furSh}"/><ellipse cx="${x - 1.5}" cy="${y - 1.5}" rx="8.5" ry="6.5" fill="${C.fur}"/><path d="M${x - 3},${y + 3} v4 M${x + 3},${y + 3} v4" stroke="${C.furDk}" stroke-width="1.6" stroke-linecap="round"/></g>`;
  }
  function arm(x1, y1, x2, y2) {
    return `<path d="M${x1},${y1} L${x2},${y2}" stroke="${C.furSh}" stroke-width="15" stroke-linecap="round"/><path d="M${x1 - 1.5},${y1 - 1.5} L${x2 - 1.5},${y2 - 1.5}" stroke="${C.fur}" stroke-width="10" stroke-linecap="round"/>`;
  }
  function armsSvg(kind, id) {
    if (kind === 'up') {
      // A short V cheer, drawn behind the head so the shoulders tuck under the cheeks.
      return arm(64, 124, 30, 76) + arm(120, 124, 154, 76) + paw(28, 72, 140) + paw(156, 72, -140);
    }
    if (kind === 'hug') return arm(60, 128, 74, 154) + arm(124, 128, 110, 154) + paw(76, 156, 20) + paw(108, 156, -20);
    if (kind === 'hold') return arm(60, 128, 78, 142) + arm(124, 128, 106, 142) + paw(80, 142, 10) + paw(104, 142, -10);
    return arm(60, 130, 74, 150) + arm(124, 130, 110, 150) + paw(76, 152, 25) + paw(108, 152, -25);
  }

  const ACORN = (cap, capSh, nut, nutSh) =>
    `<path d="M100,10 C104,22 108,30 116,36" stroke="${capSh}" stroke-width="12" fill="none" stroke-linecap="round"/>` +
    `<path d="M38,92 C38,212 100,226 100,226 C100,226 162,212 162,92 Z" fill="${nutSh}"/>` +
    `<path d="M38,92 C38,196 92,218 100,222 C78,196 70,150 74,92 Z" fill="${nut}"/>` +
    `<path d="M58,110 C56,150 70,184 88,204" stroke="#fff" stroke-width="10" fill="none" stroke-linecap="round" opacity=".35"/>` +
    `<path d="M22,92 C22,48 60,34 100,34 C140,34 178,48 178,92 C178,102 168,108 100,108 C32,108 22,102 22,92Z" fill="${cap}"/>` +
    `<path d="M40,60 L74,104 M70,42 L120,106 M110,38 L158,100 M30,84 L60,46 M62,104 L118,38 M112,106 L162,50" stroke="${capSh}" stroke-width="5" opacity=".55"/>`;

  const PROPS = {
    paper: `<g transform="rotate(-8 93 152)"><rect x="68" y="126" width="50" height="60" rx="3" fill="#e6dcc0"/><rect x="66" y="124" width="50" height="60" rx="3" fill="#fdfaf1"/><rect x="70" y="128" width="42" height="52" rx="1.5" fill="none" stroke="${C.green}" stroke-width="1.4"/><path d="M76,138 h30 M78,145 h26 M76,152 h30" stroke="#b9ad8a" stroke-width="2.2" stroke-linecap="round"/><path d="M77,170 q6,-8 11,0 t11,-2" stroke="${C.green}" stroke-width="2.2" fill="none" stroke-linecap="round"/><circle cx="105" cy="170" r="6" fill="${C.gold}"/><circle cx="105" cy="170" r="3.4" fill="none" stroke="${C.goldSh}" stroke-width="1.2"/></g>`,
    pen: `<g transform="rotate(35 120 132)"><rect x="116" y="102" width="8" height="40" rx="3.5" fill="${C.ink}"/><rect x="116" y="106" width="8" height="4" fill="${C.gold}"/><path d="M116,142 l4,11 l4,-11z" fill="${C.gold}"/><path d="M120,145 v6" stroke="${C.goldSh}" stroke-width="1"/></g>`,
    phone: `<rect x="78" y="116" width="30" height="50" rx="6" fill="${C.ink}"/><rect x="81" y="121" width="24" height="39" rx="3" fill="#cfe2b8"/><path d="M81,146 C88,140 92,150 99,142 L105,138 V160 H81 Z" fill="#a9c78f"/><path d="M85,130 C90,136 96,130 101,138" stroke="#fff" stroke-width="2" fill="none" stroke-linecap="round" stroke-dasharray="2 3"/><circle cx="101" cy="138" r="2.6" fill="${C.green}"/><rect x="88" y="117.5" width="10" height="2" rx="1" fill="#555"/>`,
    'acorn-up': `<path d="M58,-14 l2,6 l6,2 l-6,2 l-2,6 l-2,-6 l-6,-2 l6,-2z M126,-22 l1.5,4.5 l4.5,1.5 l-4.5,1.5 l-1.5,4.5 l-1.5,-4.5 l-4.5,-1.5 l4.5,-1.5z" fill="${C.gold}"/><g transform="translate(66,-32) scale(.26)">${ACORN('#8a5c1e', '#6b4412', '#d9a640', '#b88528')}</g>`,
    golden: `<circle cx="94" cy="148" r="40" fill="${C.gold}" opacity=".22"/><circle cx="94" cy="148" r="28" fill="${C.gold}" opacity=".25"/><g transform="translate(70,116) scale(.24)">${ACORN('#c48f22', '#9c6e12', '#f6d374', '#e0b148')}</g><path d="M128,118 l2,6 l6,2 l-6,2 l-2,6 l-2,-6 l-6,-2 l6,-2z M60,128 l1.5,4 l4,1.5 l-4,1.5 l-1.5,4 l-1.5,-4 l-4,-1.5 l4,-1.5z" fill="#fff6cf"/>`,
    hat: `<path d="M58,56 C58,40 66,28 92,28 C118,28 126,40 126,56 Z" fill="${C.green}"/><path d="M92,28 C108,28 118,36 122,48 L126,56 H104 C106,44 102,34 92,28 Z" fill="${C.greenSh}" opacity=".6"/><path d="M80,30 Q92,40 104,30" stroke="${C.greenSh}" stroke-width="3" fill="none"/><rect x="58" y="47" width="68" height="7" fill="${C.gold}"/><ellipse cx="92" cy="57" rx="50" ry="8" fill="${C.greenSh}"/><ellipse cx="92" cy="55" rx="48" ry="6.5" fill="${C.green}"/>`,
    crown: [[58, 60, C.gold], [73, 51, '#f2a7b5'], [92, 47, '#fff'], [111, 51, C.gold], [126, 60, '#f2a7b5']].map(([x, y, c]) => `<g>${[0, 72, 144, 216, 288].map(a => `<ellipse cx="${x}" cy="${y - 5}" rx="3.6" ry="5.5" fill="${c}" transform="rotate(${a} ${x} ${y})"/>`).join('')}<circle cx="${x}" cy="${y}" r="3" fill="${C.goldSh}"/></g>`).join(''),
    backpack: `<path d="M64,118 C62,140 66,158 70,172 M120,118 C122,140 118,158 114,172" stroke="#6b431a" stroke-width="6" fill="none" stroke-linecap="round"/><rect x="66" y="150" width="8" height="5" rx="1.5" fill="${C.gold}"/><rect x="110" y="150" width="8" height="5" rx="1.5" fill="${C.gold}"/>`,
    badge: `<path d="M80,114 L88,132 M104,114 L96,132" stroke="${C.green}" stroke-width="4" stroke-linecap="round"/><rect x="88" y="128" width="8" height="6" rx="1.5" fill="#9aa69d"/><rect x="74" y="132" width="38" height="24" rx="4" fill="${C.greenSh}"/><rect x="74" y="131" width="38" height="23" rx="4" fill="#fdfaf1"/><rect x="74" y="131" width="38" height="7" rx="3" fill="${C.green}"/><text x="93" y="149" font-family="Inter,sans-serif" font-weight="800" font-size="6.6" letter-spacing=".3" text-anchor="middle" fill="${C.green}">WITNESS</text>`,
    cap: `<path d="M66,52 V66 C66,74 118,74 118,66 V52 L92,62 Z" fill="#141d18"/><path d="M92,30 L144,46 L92,62 L40,46 Z" fill="#1d2a22"/><path d="M92,30 L144,46 L92,62 Z" fill="#141d18" opacity=".5"/><circle cx="92" cy="46" r="3" fill="${C.gold}"/><path d="M92,46 L130,50 V72" stroke="${C.gold}" stroke-width="2.4" fill="none" stroke-linecap="round"/><path d="M126,70 h8 l-1,10 h-6 Z" fill="${C.gold}"/>`,
  };
  const BANDANA = `<path d="M60,112 Q92,128 124,112 L124,121 Q92,138 60,121 Z" fill="${C.greenSh}"/><path d="M60,110 Q92,126 124,110 L124,118 Q92,134 60,118 Z" fill="${C.green}"/><path d="M80,126 L92,152 L104,126 Q92,132 80,126 Z" fill="${C.green}"/><path d="M92,129 L92,152 L104,126 Q98,129 92,129 Z" fill="${C.greenSh}"/><circle cx="90" cy="136" r="1.6" fill="#fff" opacity=".7"/><circle cx="95" cy="141" r="1.6" fill="#fff" opacity=".7"/><circle cx="88" cy="131" r="1.2" fill="#fff" opacity=".7"/>`;

  window.squirrel = function ({ eyes = 'open', arms = 'rest', props = [], bandana = true } = {}) {
    const n = ++uid, id = (k) => `sq${n}${k}`;
    const HEADWEAR = ['hat', 'crown', 'acorn-up', 'cap'];
    const back = props.includes('backpack') ? `<rect x="112" y="116" width="40" height="52" rx="12" fill="#6b431a"/><rect x="112" y="114" width="36" height="50" rx="12" fill="#8a5a26"/><rect x="118" y="132" width="26" height="18" rx="5" fill="#6b431a"/><rect x="118" y="130" width="26" height="16" rx="5" fill="#9e6c33"/>` : '';
    const under = props.includes('backpack') ? PROPS.backpack : '';
    const front = props.filter(p => p !== 'backpack' && !HEADWEAR.includes(p)).map(p => PROPS[p]).join('');
    const head = props.filter(p => HEADWEAR.includes(p)).map(p => PROPS[p]).join('');
    const ear = (k, lit) => `<clipPath id="${id(k)}"><path d="${EAR}"/></clipPath><path d="${EAR}" fill="${lit ? C.furSh : C.furDk}"/><path d="${EAR}" fill="${lit ? C.fur : C.furSh}" transform="translate(-3 -2)" clip-path="url(#${id(k)})"/><path d="${EAR_IN}" fill="${C.earIn}"/><path d="${TUFT}" fill="${C.furSh}"/>`;
    return `<svg viewBox="-12 -34 240 250" xmlns="http://www.w3.org/2000/svg">
      <ellipse cx="112" cy="208" rx="78" ry="7" fill="#000" opacity=".08"/>
      ${shaded(TAIL, C.tail, C.tailSh, id('t'), -8, -4)}
      <path d="${TAIL_HI}" fill="${C.tailHi}" opacity=".55"/>
      ${back}
      ${shaded(BODY, C.fur, C.furSh, id('b'))}
      ${shaded(HAUNCH, C.fur, C.furSh, id('h1'), -4, -6)}
      ${mirror(shaded(HAUNCH, C.furSh, C.furDk, id('h2'), 4, -6))}
      ${shaded(BELLY, C.cream, C.creamSh, id('y'), -5, -5)}
      ${shaded(FOOT, C.fur, C.furSh, id('f1'), -2, -3)}
      ${mirror(shaded(FOOT, C.fur, C.furSh, id('f2'), 2, -3))}
      <path d="M62,203 v5 M70,203 v5 M114,203 v5 M122,203 v5" stroke="${C.furDk}" stroke-width="1.6" stroke-linecap="round"/>
      ${under}
      ${bandana ? BANDANA : ''}
      ${arms === 'up' ? armsSvg(arms, id) : ''}
      ${ear('el', true)}${mirror(ear('er', false))}
      ${shaded(HEAD, C.fur, C.furSh, id('d'), -7, -6)}
      ${shaded(MUZZLE, C.cream, C.creamSh, id('m'), -4, -4)}
      ${face(eyes, id)}
      ${arms === 'hold' || arms === 'hug' ? front + armsSvg(arms, id) : (arms === 'up' ? '' : armsSvg(arms, id)) + front}
      ${head}
    </svg>`;
  };
  window.squirrel.props = PROPS;
})();
