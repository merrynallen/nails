/* Studio-style hand renders with custom nail art.
   handSvg({hand:'left'|'right', shape, length, skin, nails:[thumb,index,middle,ring,little]}) -> SVG string.
   Each nail: {base, accent, colours[], finish{chrome,matte,glitter,jelly,cateye,ombre}, gems, art (preset name), svg (custom art markup)}.
   Custom art is drawn in a 100 x 160 box: x 0..100 across the nail, y 0 = free edge (tip), y 160 = cuticle. */
const TIPS={Square:'M10 80 L10 22 L50 22 ',Squoval:'M10 80 L10 29 Q10 22 17 22 L43 22 Q50 22 50 29 ',Round:'M10 80 L10 34 Q10 16 30 16 Q50 16 50 34 ',Oval:'M10 80 L10 40 C10 18 22 8 30 8 C38 8 50 18 50 40 ',Almond:'M10 80 L10 44 C10 28 24 12 30 6 C36 12 50 28 50 44 ',Coffin:'M10 80 L10 42 L20 10 L40 10 L50 42 ',Stiletto:'M10 80 L10 46 C12 32 26 12 30 2 C34 12 48 32 50 46 '};
const TIPTOP={Square:22,Squoval:22,Round:16,Oval:8,Almond:6,Coffin:10,Stiletto:2};
const CLOSE='L50 80 Q30 96 10 80Z',LK={'Short':.8,'Medium':1,'Long':1.25,'Extra long':1.5};
const PRESET=(art,a,b,c)=>({
 blobs:`<circle cx="30" cy="70" r="20" fill="${a}"/><circle cx="72" cy="40" r="15" fill="${b}"/><circle cx="52" cy="118" r="14" fill="${c}"/>`,
 swirl:`<path d="M-10 140 C30 70 70 150 110 60" stroke="${a}" stroke-width="16" fill="none" stroke-linecap="round"/><path d="M-10 90 C30 30 70 100 110 10" stroke="${b}" stroke-width="9" fill="none" stroke-linecap="round"/>`,
 block:`<rect x="-5" y="-5" width="110" height="80" fill="${a}"/><circle cx="50" cy="100" r="24" fill="${b}"/>`,
 dots:[...Array(12)].map((_,i)=>`<circle cx="${20+(i%3)*30}" cy="${18+Math.floor(i/3)*34}" r="${i%2?6:9}" fill="${[a,b,c][i%3]}"/>`).join(''),
 wave:`<path d="M-5 60 Q25 35 50 60 T105 60 V-5 H-5Z" fill="${a}"/><path d="M-5 76 Q25 51 50 76 T105 76" stroke="${b}" stroke-width="7" fill="none"/>`,
 french:`<path d="M-5 -5 H105 V40 Q50 75 -5 40Z" fill="${a}"/>`,
 line:`<path d="M62 150 L62 95" stroke="${a}" stroke-width="5" stroke-linecap="round"/><circle cx="62" cy="86" r="7" fill="${b}"/>`}[art]||'');
let UID=0;
function nailGroup(n,shape,len){const u='n'+(UID++),k=LK[len]||1,tip=TIPS[shape]||TIPS.Oval,d=tip+CLOSE,F=n.finish||{};
 const top=(TIPTOP[shape]??8),boxH=88-top,P=(n.colours&&n.colours.length?n.colours:[n.accent,n.base]).concat([n.accent,n.base]);
 const art=n.svg?n.svg:PRESET(n.art,P[0],P[1],P[2]);
 let defs=`<clipPath id="c${u}"><path d="${d}"/></clipPath>
  <linearGradient id="cv${u}" x1="0" x2="1"><stop offset="0" stop-color="#000" stop-opacity=".32"/><stop offset=".22" stop-color="#000" stop-opacity="0"/><stop offset=".78" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".36"/></linearGradient>
  <linearGradient id="cu${u}" x1="0" y1="0" x2="0" y2="1"><stop offset=".72" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#5a2a1a" stop-opacity=".28"/></linearGradient>
  <filter id="bl${u}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="1.1"/></filter>`;
 let fill=n.base;
 if(F.ombre){defs+=`<linearGradient id="om${u}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${n.accent}"/><stop offset=".9" stop-color="${n.base}"/></linearGradient>`;fill=`url(#om${u})`}
 let over='';
 if(F.cateye)over+=`<path d="M4 90 L56 0" stroke="#fff" stroke-opacity=".55" stroke-width="7" filter="url(#bl${u})"/><path d="M4 90 L56 0" stroke="#fff" stroke-opacity=".25" stroke-width="18" filter="url(#bl${u})"/>`;
 if(F.chrome){defs+=`<linearGradient id="ch${u}" x1="0" y1="0" x2="1" y2=".6"><stop offset="0" stop-color="#fff" stop-opacity=".85"/><stop offset=".3" stop-color="#fff" stop-opacity=".05"/><stop offset=".55" stop-color="#fff" stop-opacity=".6"/><stop offset=".8" stop-color="#000" stop-opacity=".15"/><stop offset="1" stop-color="#fff" stop-opacity=".5"/></linearGradient>`;over+=`<rect x="0" y="-60" width="60" height="160" fill="url(#ch${u})"/>`}
 if(F.glitter)over+=[...Array(60)].map((_,i)=>`<circle cx="${(i*37)%44+8}" cy="${top+((i*53)%Math.max(10,Math.round(boxH)))}" r="${i%4?.45:.9}" fill="${i%3?'#fff':'#f3dd8a'}" opacity=".95"/>`).join('');
 const gl=F.matte?.1:.6;
 const gloss=`<path d="M19 ${top+14} Q17 ${(top+80)/2} 19 76" stroke="#fff" stroke-width="3.2" stroke-linecap="round" opacity="${gl}" filter="url(#bl${u})"/><ellipse cx="38" cy="${top+12}" rx="2.2" ry="1.2" fill="#fff" opacity="${gl}"/>`;
 const gems=n.gems?[[22,70,3.2],[30,66,4],[38,70,3.2]].map(([x,y,r],i)=>{defs+=`<radialGradient id="g${u}${i}" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#fff"/><stop offset=".5" stop-color="#e3f1ff"/><stop offset="1" stop-color="#8fa4c0"/></radialGradient>`;return`<circle cx="${x}" cy="${y}" r="${r}" fill="url(#g${u}${i})" stroke="#6d7f99" stroke-width=".4"/><path d="M${x} ${y-r*.8} l.6 ${r*.6} ${r*.6} .6 -${r*.6} .6 -.6 ${r*.6} -.6 -${r*.6} -${r*.6} -.6 ${r*.6} -.6z" fill="#fff" opacity=".9"/>`}).join(''):'';
 const artBox=`<g transform="translate(10 ${top}) scale(${40/100} ${boxH/160})">${art}</g>`;
 return {defs,body:`<g transform="translate(0 80) scale(1 ${k}) translate(0 -80)">
 <path d="${d}" fill="#000" opacity=".18" transform="translate(.8 1.6)" filter="url(#bl${u})"/>
 <path d="${d}" fill="${fill}"${F.jelly?' fill-opacity=".7"':''}/>
 <g clip-path="url(#c${u})">${artBox}${over}<rect x="0" y="-60" width="60" height="160" fill="url(#cv${u})"/><rect x="0" y="${top}" width="60" height="${92-top}" fill="url(#cu${u})"/></g>
 ${gloss}${gems}<path d="${d}" fill="none" stroke="#000" stroke-opacity=".22" stroke-width=".5"/><path d="M10.5 80.5 Q30 96.5 49.5 80.5" fill="none" stroke="#a8644c" stroke-opacity=".55" stroke-width="1.1"/></g>`}}
function handSvg(o){UID=0;const skin=o.skin||['#c98d72','#efc4aa'],left=o.hand!=='right';
 const L=[{f:4,cx:215,ty:430,w:92,r:-10},{f:3,cx:350,ty:300,w:104,r:-4},{f:2,cx:490,ty:250,w:110,r:1},{f:1,cx:628,ty:305,w:106,r:7},{f:0,cx:790,ty:600,w:124,r:-32}];
 let defs=`<linearGradient id="sk" x1="0" x2="1"><stop offset="0" stop-color="${skin[0]}"/><stop offset=".45" stop-color="${skin[1]}"/><stop offset=".6" stop-color="${skin[1]}"/><stop offset="1" stop-color="${skin[0]}"/></linearGradient>
 <radialGradient id="bg" cx=".5" cy=".35" r=".85"><stop offset="0" stop-color="#fbfaf8"/><stop offset="1" stop-color="#d9d4ce"/></radialGradient>
 <filter id="sh" x="-30%" y="-10%" width="160%" height="130%"><feGaussianBlur in="SourceAlpha" stdDeviation="14"/><feOffset dx="8" dy="16"/><feComponentTransfer><feFuncA type="linear" slope=".35"/></feComponentTransfer><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>`;
 let body=`<rect width="1000" height="1100" fill="url(#bg)"/><g filter="url(#sh)">`;
 body+=`<path d="${left?"M170 1100 C190 930 230 830 300 780 L720 770 C820 830 930 900 980 1100Z":"M830 1100 C810 930 770 830 700 780 L280 770 C180 830 70 900 20 1100Z"}" fill="url(#sk)"/>`;
 for(const p of L){const cx=left?p.cx:1000-p.cx,r=left?p.r:-p.r,n=o.nails[p.f]||{},w=p.w,s=(w*.76)/40;
  const g=nailGroup(n,o.shape,o.length);defs+=g.defs;
  body+=`<g transform="translate(${cx} ${p.ty}) rotate(${r})">
   <rect x="${-w/2}" y="0" width="${w}" height="900" rx="${w/2}" fill="url(#sk)"/>
   <path d="M${-w*.28} ${w*2.4} q${w*.28} ${w*.12} ${w*.56} 0" stroke="#a86a52" stroke-opacity=".35" stroke-width="2.5" fill="none"/>
   <path d="M${-w*.3} ${w*4.3} q${w*.3} ${w*.14} ${w*.6} 0" stroke="#a86a52" stroke-opacity=".3" stroke-width="3" fill="none"/>
   <g transform="translate(${-30*s} ${-52*s+w*.08}) scale(${s})">${g.body}</g></g>`}
 body+='</g>';
 return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1100" width="1000" height="1100"><defs>${defs}</defs>${body}</svg>`}
window.handSvg=handSvg;
/* One nail close-up: a single finger, centred, nail fully in frame. */
function nailCloseSvg(o){UID=500;const skin=o.skin||['#c98d72','#efc4aa'],n=o.nail||{},w=150,s=(w*.76)/40,k=LK[o.length]||1,t0=TIPTOP[o.shape]??8;
 const topLocal=-52*s+w*.08+(80-(80-t0)*k)*s,ty=34-topLocal,g=nailGroup(n,o.shape,o.length);
 return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 380" width="300" height="380"><defs>${g.defs}
 <linearGradient id="sk1" x1="0" x2="1"><stop offset="0" stop-color="${skin[0]}"/><stop offset=".45" stop-color="${skin[1]}"/><stop offset=".6" stop-color="${skin[1]}"/><stop offset="1" stop-color="${skin[0]}"/></linearGradient>
 <radialGradient id="bg1" cx=".5" cy=".3" r=".9"><stop offset="0" stop-color="#fbfaf8"/><stop offset="1" stop-color="#d9d4ce"/></radialGradient>
 <filter id="sh1" x="-40%" y="-10%" width="180%" height="130%"><feGaussianBlur in="SourceAlpha" stdDeviation="10"/><feOffset dx="6" dy="12"/><feComponentTransfer><feFuncA type="linear" slope=".3"/></feComponentTransfer><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>
 <rect width="300" height="380" fill="url(#bg1)"/><g filter="url(#sh1)"><g transform="translate(150 ${ty})">
 <rect x="${-w/2}" y="0" width="${w}" height="700" rx="${w/2}" fill="url(#sk1)"/>
 <path d="M${-w*.28} ${w*2.1} q${w*.28} ${w*.12} ${w*.56} 0" stroke="#a86a52" stroke-opacity=".35" stroke-width="2.5" fill="none"/>
 <g transform="translate(${-30*s} ${-52*s+w*.08}) scale(${s})">${g.body}</g></g></g></svg>`}
window.nailCloseSvg=nailCloseSvg;

