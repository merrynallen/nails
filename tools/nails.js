/* Nail mock-up drawing, shared with the intake form */
const tips={
 Square:'M10 80 L10 22 L50 22 ',
 Squoval:'M10 80 L10 29 Q10 22 17 22 L43 22 Q50 22 50 29 ',
 Round:'M10 80 L10 34 Q10 16 30 16 Q50 16 50 34 ',
 Oval:'M10 80 L10 40 C10 18 22 8 30 8 C38 8 50 18 50 40 ',
 Almond:'M10 80 L10 44 C10 28 24 12 30 6 C36 12 50 28 50 44 ',
 Coffin:'M10 80 L10 42 L20 10 L40 10 L50 42 ',
 Stiletto:'M10 80 L10 46 C12 32 26 12 30 2 C34 12 48 32 50 46 '};
const close='L50 80 Q30 96 10 80Z';
const LENK={'Short':.8,'Medium':1,'Long':1.25,'Extra long':1.5};
const nailSvg=(sp,uid)=>{const d=(tips[sp.shape]||tips.Oval)+close,k=LENK[sp.len]||1,tf=`translate(0 80) scale(1 ${k}) translate(0 -80)`,F=sp.finish||{};
 const P=(sp.pal&&sp.pal.length?sp.pal:[sp.accent,sp.base]).concat([sp.accent,sp.base]),a=P[0],b=P[1],c3=P[2];
 let defs=`<clipPath id="c${uid}"><path d="${d}"/></clipPath>`,fill=sp.base,under='',art='',over='';
 if(F.ombre&&sp.art!=='french'){defs+=`<linearGradient id="g${uid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${sp.accent}"/><stop offset=".85" stop-color="${sp.base}"/></linearGradient>`;fill=`url(#g${uid})`}
 if(F.cateye)under=`<path d="M4 86 L56 6" stroke="#fff" stroke-opacity=".5" stroke-width="9"/><path d="M4 86 L56 6" stroke="#fff" stroke-opacity=".35" stroke-width="18"/>`;
 switch(sp.art){
  case'blobs':art=`<circle cx="22" cy="44" r="8" fill="${a}"/><circle cx="38" cy="28" r="6" fill="${b}"/><circle cx="31" cy="62" r="5.5" fill="${c3}"/><circle cx="19.5" cy="41" r="2" fill="#fff" opacity=".85"/><circle cx="36" cy="26" r="1.6" fill="#fff" opacity=".85"/><circle cx="29" cy="60" r="1.5" fill="#fff" opacity=".85"/>`;break;
  case'swirl':art=`<path d="M2 72 C20 40 34 76 58 36" stroke="${a}" stroke-width="7" fill="none" stroke-linecap="round"/><path d="M2 50 C22 22 36 52 58 14" stroke="${b}" stroke-width="4" fill="none" stroke-linecap="round"/>`;break;
  case'block':art=`<rect x="0" y="-60" width="60" height="86" fill="${a}"/><circle cx="30" cy="50" r="11" fill="${b}"/><circle cx="27" cy="47" r="2.6" fill="#fff" opacity=".7"/>`;break;
  case'dots':art=[...Array(9)].map((_,i)=>`<circle cx="${17+(i%3)*13}" cy="${20+Math.floor(i/3)*17}" r="${i%2?2.6:3.8}" fill="${[a,b,c3][i%3]}"/>`).join('');break;
  case'wave':art=`<path d="M0 36 Q15 24 30 36 T60 36 V-60 H0Z" fill="${a}"/><path d="M0 45 Q15 33 30 45 T60 45" stroke="${b}" stroke-width="3.5" fill="none"/>`;break;
  case'french':art=`<path d="M0 -60 H60 V30 Q30 46 0 30Z" fill="${sp.accent}"/>`;break;
  case'line':art=`<path d="M36 74 L36 50" stroke="${sp.accent}" stroke-width="2.4" stroke-linecap="round"/><circle cx="36" cy="45" r="3.2" fill="${a}"/>`;break}
 if(F.chrome){defs+=`<linearGradient id="h${uid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".75"/><stop offset=".45" stop-color="#fff" stop-opacity="0"/><stop offset=".7" stop-color="#fff" stop-opacity=".45"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>`;over+=`<rect x="0" y="-60" width="60" height="160" fill="url(#h${uid})"/>`}
 if(F.glitter)over+=[...Array(26)].map((_,i)=>`<circle cx="${(i*37)%52+4}" cy="${(i*53)%80}" r="${i%3?.9:1.4}" fill="${i%2?'#fff':'#e8d38a'}" opacity=".9"/>`).join('');
 const shine=F.matte?'':`<path d="M17 72 L17 48" stroke="#fff" stroke-width="3" stroke-linecap="round" opacity=".45"/>`;
 const gems=sp.gems?`<circle cx="23" cy="70" r="2.8" fill="#fff" stroke="#bbb" stroke-width=".6"/><circle cx="30" cy="66" r="3.4" fill="#e9f7ff" stroke="#bbb" stroke-width=".6"/><circle cx="37" cy="70" r="2.8" fill="#fff" stroke="#bbb" stroke-width=".6"/><path d="M30 60 l1 2.4 2.4 1-2.4 1-1 2.4-1-2.4-2.4-1 2.4-1z" fill="#fff"/>`:'';
 const top=Math.round(80-86*k),VH=118-top;
 return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 ${top} 60 ${VH}" width="60" height="${VH}"><defs>${defs}</defs><rect x="6" y="52" width="48" height="130" rx="22" fill="#f4e3dc"/><g transform="${tf}"><path d="${d}" fill="${fill}"${F.jelly?' fill-opacity=".72"':''}/><g clip-path="url(#c${uid})">${under}${art}${over}</g>${shine}${gems}<path d="${d}" fill="none" stroke="#000" stroke-opacity=".12" stroke-width=".8"/></g></svg>`};
window.nailSvg=nailSvg;window.SHAPES=Object.keys(tips);window.LENS=Object.keys(LENK);
