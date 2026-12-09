// A. Squirrel, drawn as SVG. squirrel({eyes, arms, props, bandana}) returns an <svg> string.
// eyes: 'open' | 'happy' | 'proud' | 'wink'
// arms: 'rest' | 'hold' | 'up' | 'hug'
// props: list of 'pen', 'paper', 'phone', 'acorn-up', 'golden', 'hat', 'backpack', 'badge', 'crown'
(function () {
  const FUR = '#b8733f', FUR_D = '#9c5f33', TAIL = '#a5663a', TAIL_L = '#c98a55', BELLY = '#f3dcc0',
        INK = '#1d2a22', PINK = '#f0a8a0', GREEN = '#2e7d4f', GOLD = '#e8c66a';

  function eyesSvg(kind) {
    if (kind === 'happy') return `<path d="M70,84 q7,-9 14,0" stroke="${INK}" stroke-width="4" fill="none" stroke-linecap="round"/><path d="M98,84 q7,-9 14,0" stroke="${INK}" stroke-width="4" fill="none" stroke-linecap="round"/>`;
    if (kind === 'proud') return `<ellipse cx="77" cy="84" rx="6.5" ry="7.5" fill="${INK}"/><ellipse cx="105" cy="84" rx="6.5" ry="7.5" fill="${INK}"/><rect x="68" y="74" width="18" height="8" fill="${FUR}"/><rect x="96" y="74" width="18" height="8" fill="${FUR}"/><path d="M69,81 L86,82 M96,82 L113,81" stroke="${INK}" stroke-width="3" stroke-linecap="round"/><circle cx="79" cy="85" r="2" fill="#fff"/><circle cx="107" cy="85" r="2" fill="#fff"/>`;
    if (kind === 'wink') return `<ellipse cx="77" cy="82" rx="6.5" ry="8" fill="${INK}"/><circle cx="79.5" cy="79.5" r="2.4" fill="#fff"/><path d="M98,84 q7,-8 14,0" stroke="${INK}" stroke-width="4" fill="none" stroke-linecap="round"/>`;
    return `<ellipse cx="77" cy="82" rx="6.5" ry="8" fill="${INK}"/><ellipse cx="105" cy="82" rx="6.5" ry="8" fill="${INK}"/><circle cx="79.5" cy="79.5" r="2.4" fill="#fff"/><circle cx="107.5" cy="79.5" r="2.4" fill="#fff"/>`;
  }

  function armsSvg(kind) {
    const paw = (x, y, r = 0) => `<ellipse cx="${x}" cy="${y}" rx="11" ry="8.5" fill="${FUR_D}" transform="rotate(${r} ${x} ${y})"/>`;
    if (kind === 'up') return `<path d="M62,138 C34,112 34,52 66,14" stroke="${FUR_D}" stroke-width="15" fill="none" stroke-linecap="round"/><path d="M124,138 C152,112 152,52 118,14" stroke="${FUR_D}" stroke-width="15" fill="none" stroke-linecap="round"/>` + paw(68, 12, 60) + paw(116, 12, -60);
    if (kind === 'hug') return paw(72, 150, 20) + paw(116, 150, -20);
    if (kind === 'hold') return paw(74, 140, 10) + paw(112, 140, -10);
    return paw(70, 146, 25) + paw(116, 146, -25);
  }

  const PROPS = {
    paper: `<g transform="rotate(-8 93 150)"><rect x="70" y="128" width="46" height="56" rx="3" fill="#fbf8ef" stroke="#cdbf95" stroke-width="2"/><path d="M77,142 h32 M77,151 h26 M77,160 h30" stroke="#b9ad8a" stroke-width="2.5"/><path d="M80,174 q8,-8 14,0 t14,-2" stroke="${GREEN}" stroke-width="2.5" fill="none"/></g>`,
    pen: `<g transform="rotate(35 120 132)"><rect x="116" y="104" width="7" height="40" rx="3" fill="${INK}"/><path d="M116,144 l3.5,9 l3.5,-9z" fill="${GOLD}"/></g>`,
    phone: `<rect x="79" y="118" width="28" height="46" rx="5" fill="${INK}"/><rect x="82" y="122" width="22" height="36" rx="3" fill="#a9c78f"/>`,
    'acorn-up': `<g transform="translate(66,-32) scale(.26)"><path d="M100,8 C104,22 108,30 116,36" stroke="#8a5c10" stroke-width="12" fill="none" stroke-linecap="round"/><path d="M38,92 C38,212 100,226 100,226 C100,226 162,212 162,92 Z" fill="#d9a640"/><path d="M22,92 C22,48 60,34 100,34 C140,34 178,48 178,92 C178,102 168,106 100,106 C32,106 22,102 22,92Z" fill="#8a5c10"/></g>`,
    golden: `<circle cx="94" cy="150" r="34" fill="${GOLD}" opacity=".3"/><g transform="translate(70,118) scale(.24)"><path d="M38,92 C38,212 100,226 100,226 C100,226 162,212 162,92 Z" fill="#f0c75a"/><path d="M60,104 C58,160 78,196 96,212" stroke="#fff6cf" stroke-width="12" fill="none" stroke-linecap="round" opacity=".6"/><path d="M22,92 C22,48 60,34 100,34 C140,34 178,48 178,92 C178,102 168,106 100,106 C32,106 22,102 22,92Z" fill="#c48f22"/></g>`,
    hat: `<path d="M56,58 C58,34 124,34 126,58 Z" fill="${GREEN}"/><rect x="46" y="55" width="90" height="9" rx="4.5" fill="#1f5c3a"/>`,
    crown: `<circle cx="58" cy="60" r="8" fill="${GOLD}"/><circle cx="72" cy="52" r="8" fill="#f2a7b5"/><circle cx="90" cy="49" r="8" fill="#fff"/><circle cx="108" cy="52" r="8" fill="${GOLD}"/><circle cx="122" cy="60" r="8" fill="#f2a7b5"/>`,
    backpack: `<path d="M66,118 L70,170 M120,118 L116,170" stroke="#7a4e1d" stroke-width="6" stroke-linecap="round"/>`,
    badge: `<path d="M84,112 L90,132 M102,112 L96,132" stroke="${GREEN}" stroke-width="4"/><rect x="77" y="130" width="34" height="18" rx="3" fill="#fbf8ef" stroke="${GREEN}" stroke-width="2"/><text x="94" y="142" font-family="Inter" font-weight="800" font-size="6" text-anchor="middle" fill="${GREEN}">WITNESS</text>`,
    cap: `<path d="M91,30 L140,46 L91,62 L42,46 Z" fill="#1d2a22"/><path d="M66,52 V64 C66,72 116,72 116,64 V52 L91,62 Z" fill="#1d2a22"/><path d="M128,48 V70" stroke="${GOLD}" stroke-width="3"/><circle cx="128" cy="72" r="4" fill="${GOLD}"/>`,
    bandana: `<path d="M64,112 Q93,124 122,112 L112,128 Q93,140 74,128 Z" fill="${GREEN}"/><path d="M86,126 L93,146 L100,126 Z" fill="#1f5c3a"/>`,
  };

  window.squirrel = function ({ eyes = 'open', arms = 'rest', props = [], bandana = true } = {}) {
    const back = props.includes('backpack') ? `<rect x="118" y="112" width="34" height="46" rx="10" fill="#7a4e1d"/><rect x="124" y="124" width="22" height="14" rx="4" fill="#9a6a2c"/>` : '';
    const under = props.filter(p => ['backpack'].includes(p)).map(p => PROPS[p]).join('');
    const front = props.filter(p => !['backpack', 'hat', 'crown', 'acorn-up', 'cap'].includes(p)).map(p => PROPS[p]).join('');
    const head = props.filter(p => ['hat', 'crown', 'acorn-up', 'cap'].includes(p)).map(p => PROPS[p]).join('');
    return `<svg viewBox="-12 -34 240 250" xmlns="http://www.w3.org/2000/svg">
      <path d="M128,196 C190,186 196,100 164,74 C138,54 108,72 118,100 C126,122 152,116 150,96" fill="none" stroke="${TAIL}" stroke-width="40" stroke-linecap="round"/>
      <path d="M134,190 C182,178 186,106 162,84 C144,70 124,80 128,100" fill="none" stroke="${TAIL_L}" stroke-width="12" stroke-linecap="round" opacity=".55"/>
      ${back}
      <ellipse cx="72" cy="202" rx="16" ry="8" fill="${FUR_D}"/><ellipse cx="116" cy="202" rx="16" ry="8" fill="${FUR_D}"/>
      <ellipse cx="94" cy="156" rx="46" ry="50" fill="${FUR}"/>
      <ellipse cx="93" cy="166" rx="26" ry="32" fill="${BELLY}"/>
      ${under}
      <path d="M58,58 L50,22 L76,48 Z" fill="${FUR}"/><path d="M60,50 L55,31 L70,46 Z" fill="${PINK}"/>
      <path d="M128,58 L138,22 L112,48 Z" fill="${FUR}"/><path d="M126,50 L132,31 L117,46 Z" fill="${PINK}"/>
      <circle cx="91" cy="88" r="40" fill="${FUR}"/>
      <ellipse cx="91" cy="104" rx="22" ry="15" fill="${BELLY}"/>
      ${eyesSvg(eyes)}
      <ellipse cx="66" cy="99" rx="7" ry="4.5" fill="${PINK}" opacity=".7"/><ellipse cx="116" cy="99" rx="7" ry="4.5" fill="${PINK}" opacity=".7"/>
      <ellipse cx="91" cy="97" rx="5" ry="3.8" fill="#5a3418"/>
      <path d="M85,104 q3,4 6,0 q3,4 6,0" stroke="#5a3418" stroke-width="2.2" fill="none" stroke-linecap="round"/>
      ${bandana ? PROPS.bandana : ''}
      ${arms === 'up' ? head : ''}
      ${arms === 'hold' || arms === 'hug' ? front + armsSvg(arms) : armsSvg(arms) + front}
      ${arms === 'up' ? '' : head}
    </svg>`;
  };
})();
