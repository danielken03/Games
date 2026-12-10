import board_common as C

CSS = C.CSS + r'''
.golfwrap{position:relative;display:flex;justify-content:center;touch-action:none;user-select:none;-webkit-user-select:none}
#course{display:block;touch-action:none;border-radius:14px}
.holebar{display:flex;justify-content:space-between;align-items:center;margin:0 2px 8px;font-weight:700;color:var(--muted);font-size:.9rem}
.holebar b{color:var(--ink);font-family:var(--display);font-size:1.1rem}
.card{width:100%;border-collapse:collapse;font-size:.82rem;margin-top:10px}
.card th,.card td{padding:5px 4px;text-align:center;border-bottom:1px solid var(--line)}
.card th{color:var(--faint);font-weight:700}
.card td.me{font-weight:800}
.card .under{color:var(--online)}.card .over{color:var(--danger)}
.solo .row2{display:flex;gap:10px}.solo .row2 .btn{flex:1}
'''

SOLO_PANEL = r'''    <div class="panel solo">
      <h2>Play solo</h2>
      <div class="seg" role="radiogroup" aria-label="Course length">
        <button type="button" role="radio" id="len9" aria-checked="true">9 holes</button>
        <button type="button" role="radio" id="len18" aria-checked="false">18 holes</button>
      </div>
      <div class="row2"><button class="btn" id="playsolo" type="button">Play 9 holes</button><button class="btn ghost" id="sololb" type="button" style="flex:none;width:auto">Leaderboard</button></div>
      <p class="hint" id="solobest" style="margin:0;text-align:center;color:var(--faint);font-size:.85rem"></p>
    </div>
'''

GAME_HTML = r'''  <!-- game -->
  <section id="game" hidden>
    <div class="players" id="players">
      <div class="pl" id="plme"><svg class="mk" id="mkme" viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="34" fill="#fff"/></svg><div class="who"><div class="nm" id="nmme">You</div><small id="smme"></small></div><b class="sc" id="scme">0</b></div>
      <span class="vs">vs</span>
      <div class="pl r" id="plopp"><svg class="mk" id="mkopp" viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="34" fill="#ffd166"/></svg><div class="who"><div class="nm" id="nmopp">Opponent</div><small id="smopp"></small></div><b class="sc" id="scopp">0</b></div>
    </div>
    <div class="holebar"><span>Hole <b id="holen">1</b> / <span id="holes">9</span></span><span>Par <b id="par">2</b></span><span>Strokes <b id="strokes">0</b></span></div>
    <p class="status" id="status" aria-live="polite"></p>
    <p class="substatus" id="substatus"></p>
    <div class="golfwrap"><canvas id="course" aria-label="Mini golf hole"></canvas></div>
    <div id="cardwrap"></div>
    <div class="actions" id="actions" hidden>
      <button class="btn" id="again" type="button">Play again</button>
      <button class="btn ghost" id="leave2" type="button">Leave</button>
    </div>
    <p class="sub" id="sub" aria-live="polite"></p>
    <div class="actions" id="playactions"><button class="btn ghost" id="leave" type="button">Leave game</button></div>
  </section>
'''

HOWTO = r'''<dialog id="howto" aria-labelledby="howtitle"><div class="dlg">
  <button class="x" type="button" id="howclose" aria-label="Close">×</button>
  <h3 id="howtitle">How to play</h3>
  <ul>
    <li>Before your first shot on a hole, drag your ball anywhere inside the starting box.</li>
    <li>To putt, touch anywhere and pull back like a slingshot. The line shows the direction and how hard, but not the bounces: it goes straight through walls, so you have to read them yourself.</li>
    <li>Let go to putt. Let go with a tiny pull to cancel.</li>
    <li>Sand slows the ball a lot. Water costs a stroke and puts you back where you were.</li>
    <li>The cup only catches a ball that is going slowly enough. Hit it too hard and it jumps the hole; clip the edge and it can lip out and curve away.</li>
    <li><b>Solo:</b> the same 9 or 18 holes every time. Fewest strokes goes on the leaderboard (a hole ends at 10 strokes).</li>
    <li><b>Online:</b> you both play each hole at the same time; a hole ends at 3 over par. 5 holes picked at random from the course. Fewest total strokes wins.</li>
  </ul>
  <p class="ai"><b>Disclaimer:</b> this game was made with the help of AI.</p>
</div></dialog>'''

GAME_JS = r'''// ---------- the game ----------
// Holes are drawn in course units: 300 wide, 520 tall. The ball has radius 7, the cup radius 11.
const CW=300,CH=520,BR=7,CUP=11;
// the course: 18 holes designed by Daniel (Dec 2026). Each hole: par, an outline the ball stays inside, solid walls, round bumpers [x,y,r], sand, water,
// the starting box [x1,y1,x2,y2] and the cup. Online games play 5 random holes (pickHoles).
const HOLES=[
  {"par":2,"out":[[30,30],[270,30],[270,490],[30,490]],"start":[60,420,240,470],"cup":[150,95],"walls":[],"bump":[],"sand":[],"water":[]},
  {"par":3,"out":[[30,490],[30,265],[30,150],[30,95],[60,65],[90,40],[150,40],[270,40],[270,165],[210,165],[150,165],[150,490]],"start":[45,420,135,475],"cup":[215,105],"walls":[],"bump":[],"sand":[],"water":[]},
  {"par":2,"out":[[30,30],[270,30],[270,490],[30,490]],"start":[60,420,240,470],"cup":[150,90],"walls":[],"bump":[[110,250,18],[190,250,18],[150,320,18]],"sand":[],"water":[]},
  {"par":3,"out":[[30,30],[270,30],[270,490],[30,490]],"start":[50,430,250,475],"cup":[220,80],"walls":[[[30,330],[190,330],[190,345],[30,345]],[[110,190],[270,190],[270,205],[110,205]]],"bump":[],"sand":[],"water":[]},
  {"par":3,"out":[[30,30],[270,30],[270,490],[30,490]],"start":[60,420,240,470],"cup":[150,85],"walls":[[[110,129],[150,130],[190,129],[190,141],[110,141]]],"bump":[],"sand":[[[30,170],[270,170],[270,260],[30,260]]],"water":[]},
  {"par":2,"out":[[30,30],[270,30],[270,490],[30,490]],"start":[60,420,240,470],"cup":[150,90],"walls":[],"bump":[],"sand":[],"water":[[[30,230],[130,230],[130,300],[30,300]],[[170,230],[270,230],[270,300],[170,300]]]},
  {"par":2,"out":[[110,30],[190,30],[270,110],[245,260],[270,410],[190,490],[110,490],[30,410],[55,260],[30,110]],"start":[90,415,210,465],"cup":[150,85],"walls":[[[130,230],[150,210],[170,230],[190,250],[170,270],[150,290],[130,270],[110,250]]],"bump":[],"sand":[],"water":[]},
  {"par":4,"out":[[30,490],[30,280],[160,280],[160,200],[30,200],[30,30],[270,30],[270,130],[190,130],[190,340],[110,340],[110,490]],"start":[40,430,100,480],"cup":[230,80],"walls":[],"bump":[],"sand":[],"water":[[[30,30],[90,30],[90,60],[80,80],[65,90],[30,90]]]},
  {"par":3,"out":[[30,490],[30,445],[40,395],[30,300],[85,265],[70,225],[110,150],[110,30],[190,30],[190,150],[230,225],[220,265],[270,300],[260,395],[270,445],[270,490]],"start":[70,430,230,475],"cup":[150,70],"walls":[],"bump":[[150,300,20],[95,360,14],[205,360,14]],"sand":[[[120,180],[180,180],[180,215],[120,215]]],"water":[]},
  {"par":2,"out":[[270,490],[30,490],[30,30],[270,30]],"start":[60,420,240,470],"cup":[150,95],"walls":[],"bump":[],"sand":[],"water":[[[30,295],[145,295],[145,355],[30,355]],[[155,170],[270,170],[270,230],[155,230]]]},
  {"par":4,"out":[[150,490],[150,210],[190,210],[150,210],[150,140],[150,210],[30,210],[30,40],[150,40],[150,85],[150,40],[270,40],[270,210],[235,210],[270,210],[270,490]],"start":[165,420,255,475],"cup":[70,180],"walls":[],"bump":[[220,90,20]],"sand":[],"water":[]},
  {"par":2,"out":[[270,490],[30,490],[30,30],[270,30]],"start":[60,420,240,470],"cup":[150,90],"walls":[],"bump":[[195,265,30],[105,265,30],[150,325,70],[130,305,10],[170,305,10],[150,340,20],[140,340,6]],"sand":[],"water":[]},
  {"par":6,"out":[[270,490],[30,490],[30,30],[270,30]],"start":[50,430,250,475],"cup":[80,80],"walls":[],"bump":[[245,350,16],[205,350,16],[165,350,16],[125,350,16],[55,350,16],[55,260,16],[95,260,16],[135,260,16],[175,260,16],[245,260,16],[245,170,16],[205,170,16],[55,170,16],[95,170,16]],"sand":[[[185,30],[270,30],[270,105],[185,105]]],"water":[]},
  {"par":2,"out":[[30,330],[30,338],[30,346],[30,354],[30,358],[30,368],[32,378],[33,389],[36,399],[39,409],[43,418],[48,428],[54,437],[60,445],[66,453],[74,460],[82,467],[90,472],[99,478],[108,482],[118,485],[128,488],[138,489],[149,490],[159,490],[169,488],[179,486],[189,483],[198,479],[207,474],[216,468],[224,462],[231,455],[238,447],[245,439],[250,430],[255,421],[260,412],[263,402],[266,392],[268,381],[269,371],[270,361],[270,350],[269,340],[267,329],[265,319],[262,309],[258,299],[253,290],[248,281],[242,272],[236,264],[228,257],[221,250],[212,244],[203,239],[194,234],[185,231],[175,228],[165,226],[155,225],[151,225],[146,225],[143,224],[139,223],[135,222],[132,221],[128,219],[125,216],[121,214],[118,210],[115,207],[112,203],[109,199],[107,194],[105,190],[103,185],[102,180],[101,174],[100,169],[100,163],[100,158],[101,152],[102,147],[103,142],[105,137],[106,132],[109,127],[111,123],[114,119],[117,116],[120,112],[124,109],[127,107],[131,105],[134,103],[138,102],[142,101],[145,100],[149,100],[153,100],[156,101],[160,101],[164,102],[167,104],[171,106],[174,108],[178,111],[181,114],[184,117],[187,121],[190,125],[192,129],[194,134],[196,139],[198,144],[199,149],[200,155],[200,161],[200,163],[200,171],[200,179],[200,187],[270,187],[270,179],[270,171],[270,162],[270,157],[269,147],[268,137],[266,127],[263,117],[259,107],[255,98],[250,88],[244,80],[237,72],[230,64],[223,57],[215,51],[206,45],[197,40],[187,37],[178,34],[168,31],[157,30],[147,30],[137,31],[127,33],[117,35],[107,39],[98,43],[89,48],[81,54],[73,61],[65,68],[59,76],[53,85],[47,94],[43,103],[39,113],[36,123],[33,133],[31,143],[30,154],[30,164],[30,175],[32,185],[34,195],[36,205],[40,215],[44,225],[49,234],[54,243],[61,251],[68,259],[75,266],[83,272],[91,278],[100,283],[110,287],[120,291],[130,293],[140,295],[149,295],[151,295],[155,295],[159,296],[163,297],[166,298],[170,300],[173,302],[177,305],[180,308],[183,311],[186,315],[189,319],[192,323],[194,328],[196,332],[197,338],[199,343],[199,348],[200,354],[200,359],[200,365],[199,370],[198,375],[196,380],[195,385],[193,390],[190,395],[187,399],[185,402],[181,406],[178,409],[175,412],[171,414],[168,416],[164,417],[160,419],[157,419],[153,420],[149,420],[146,420],[142,419],[138,418],[135,417],[131,415],[128,413],[124,411],[121,408],[118,405],[115,401],[112,397],[109,393],[107,389],[105,384],[103,379],[102,374],[101,368],[100,363],[100,357],[100,354],[100,346],[100,338],[100,330]],"start":[40,335,90,385],"cup":[235,158],"walls":[],"bump":[],"sand":[],"water":[]},
  {"par":5,"out":[[270,490],[30,490],[30,30],[270,30]],"start":[60,420,240,470],"cup":[150,90],"walls":[],"bump":[],"sand":[],"water":[[[98,384],[102,385],[106,387],[110,388],[115,390],[119,391],[124,392],[129,393],[134,395],[138,396],[143,396],[149,397],[154,398],[159,399],[164,399],[169,399],[174,400],[180,400],[185,400],[187,400],[193,400],[200,399],[206,398],[212,396],[218,394],[224,392],[230,389],[235,386],[241,382],[245,378],[250,374],[254,369],[258,364],[261,359],[264,353],[266,347],[268,341],[269,335],[270,329],[270,323],[270,317],[269,311],[268,305],[266,299],[263,293],[261,288],[257,283],[253,278],[249,273],[245,269],[240,265],[235,261],[229,258],[224,255],[218,252],[212,250],[206,249],[199,248],[193,247],[187,247],[182,247],[177,247],[177,273],[182,273],[187,273],[191,273],[196,274],[200,274],[205,275],[209,277],[213,279],[217,281],[221,283],[224,285],[228,288],[231,291],[233,294],[236,297],[238,301],[240,304],[241,308],[242,312],[243,316],[244,319],[244,323],[244,327],[243,331],[243,335],[241,339],[240,342],[238,346],[236,349],[234,353],[231,356],[228,359],[225,361],[221,364],[217,366],[213,368],[209,370],[205,371],[201,373],[196,373],[192,374],[187,374],[185,374],[180,374],[176,374],[171,373],[166,373],[162,373],[157,372],[152,371],[148,371],[143,370],[139,369],[135,368],[130,367],[126,366],[122,365],[118,364],[114,362],[110,361],[107,360]],[[127,247],[122,247],[117,247],[113,247],[108,247],[104,246],[99,246],[95,244],[91,243],[87,241],[83,239],[79,237],[75,234],[72,232],[69,229],[66,226],[64,222],[62,219],[60,215],[59,212],[57,208],[57,204],[56,200],[56,196],[56,192],[57,189],[58,185],[59,181],[60,177],[62,174],[64,170],[67,167],[69,164],[72,161],[76,158],[79,156],[83,154],[87,152],[91,150],[95,148],[100,147],[104,147],[109,146],[118,146],[123,146],[127,146],[132,147],[137,147],[141,148],[146,148],[150,149],[155,150],[159,151],[164,151],[168,152],[172,154],[176,155],[180,156],[184,157],[188,158],[192,160],[201,135],[197,134],[193,132],[188,131],[184,130],[179,128],[174,127],[169,126],[164,125],[160,124],[155,123],[149,122],[144,122],[139,121],[134,121],[129,120],[124,120],[118,120],[107,120],[101,121],[94,122],[88,123],[82,125],[76,128],[71,131],[65,134],[60,138],[55,142],[51,146],[47,151],[43,156],[39,161],[37,166],[34,172],[32,178],[31,184],[30,190],[30,196],[30,202],[31,208],[32,214],[34,220],[36,226],[39,232],[42,237],[46,242],[50,247],[55,251],[59,255],[65,259],[70,262],[76,265],[82,267],[88,269],[94,271],[100,272],[107,273],[113,273],[117,273],[122,273],[127,273]]]},
  {"par":4,"out":[[175,110],[270,410],[190,490],[110,490],[30,410],[130,110],[30,30],[150,15],[270,30]],"start":[90,420,210,470],"cup":[100,50],"walls":[[[180,375],[120,375],[90,345],[120,315],[180,315],[210,345]]],"bump":[],"sand":[],"water":[]},
  {"par":6,"out":[[190,490],[190,340],[25,340],[25,280],[25,245],[25,155],[90,155],[110,155],[200,155],[200,130],[30,130],[30,30],[105,30],[105,80],[150,80],[210,80],[210,30],[270,30],[270,70],[270,110],[270,130],[270,200],[140,200],[140,280],[270,280],[270,490]],"start":[200,430,260,480],"cup":[60,60],"walls":[[[90,200],[115,200],[115,280],[90,280]]],"bump":[],"sand":[[[210,30],[270,30],[270,80],[210,80]]],"water":[]},
  {"par":4,"out":[[30,490],[30,300],[30,30],[110,30],[190,30],[270,30],[270,300],[270,490]],"start":[50,430,250,475],"cup":[235,215],"walls":[[[190,249],[270,249],[270,261],[190,261]],[[205,185],[205,255],[190,255],[190,185]],[[125,184],[205,184],[205,196],[125,196]],[[100,184],[180,184],[180,196],[100,196]]],"bump":[[225,305,40],[65,65,30]],"sand":[[[125,130],[165,110],[205,130],[215,160],[205,190],[165,210],[125,190],[115,160]]],"water":[[[30,225],[80,255],[105,295],[95,355],[70,400],[30,445]],[[190,30],[270,30],[270,90],[190,90]]]}
];
function segsOf(h){const s=[];const add=poly=>{for(let i=0;i<poly.length;i++){const a=poly[i],b=poly[(i+1)%poly.length];s.push([a[0],a[1],b[0],b[1]])}};add(h.out);for(const w of h.walls||[])add(w);return s}
function inPoly(x,y,poly){let c=false;for(let i=0,j=poly.length-1;i<poly.length;j=i++){const [xi,yi]=poly[i],[xj,yj]=poly[j];if((yi>y)!==(yj>y)&&x<(xj-xi)*(y-yi)/(yj-yi)+xi)c=!c}return c}
// ---------- physics ----------
// Units are course units per second. Sand adds heavy rolling drag on top of the green's.
const FRICTION=170,SAND=1500,SAND_DRAG=3.5,WALL_E=.72,MAXV=820;
// The cup is a real hole: while the ball's centre is over it, the ball starts to fall (z grows).
// If it reaches the far side still near the surface, the rim kicks it back out (a lip-out).
// A rolling ball also feels the edge of the rim as it passes, so near misses curve. A ball at rest on the edge stays there.
const GRAV=1960,DROP=6.5,CATCH=3.2,CATCH_V=430,RIM=3,RIM_PULL=1500,IN_PULL=250;
function putt(h,x,y,ang,pw,rec){
  const segs=h._segs||(h._segs=segsOf(h));let vx=Math.cos(ang)*pw*MAXV,vy=Math.sin(ang)*pw*MAXV;const dt=1/240,frames=[];let res='rest',z=0,vz=0;
  const [cx,cy]=h.cup;
  for(let st=0;st<240*20;st++){let v=Math.hypot(vx,vy);
    const cd0=Math.hypot(x-cx,y-cy);
    if(v<3){if(cd0<CUP){res='in';x=cx;y=cy}else res='rest';break}
    const sand=(h.sand||[]).some(p=>inPoly(x,y,p));
    let nv=Math.max(0,v-(sand?SAND:FRICTION)*dt);if(sand)nv*=Math.exp(-SAND_DRAG*dt);vx*=nv/v;vy*=nv/v;
    // the slope into the cup: a gentle pull along the rim, a stronger one once the ball is dropping
    if(cd0<CUP+RIM&&cd0>.01){const ux=(cx-x)/cd0,uy=(cy-y)/cd0,acc=cd0<CUP?IN_PULL*z:RIM_PULL*(1-(cd0-CUP)/RIM)*Math.min(1,v/200);vx+=ux*acc*dt;vy+=uy*acc*dt}
    x+=vx*dt;y+=vy*dt;
    for(const [x1,y1,x2,y2] of segs){const ex=x2-x1,ey=y2-y1,L=ex*ex+ey*ey;let u=((x-x1)*ex+(y-y1)*ey)/L;u=Math.max(0,Math.min(1,u));
      const px=x1+u*ex,py=y1+u*ey,dx=x-px,dy=y-py,d=Math.hypot(dx,dy);if(d<BR&&d>0){const nx=dx/d,ny=dy/d;x=px+nx*BR;y=py+ny*BR;const vn=vx*nx+vy*ny;if(vn<0){vx-=(1+WALL_E)*vn*nx;vy-=(1+WALL_E)*vn*ny}}}
    for(const [bx,by,r] of h.bump||[]){const dx=x-bx,dy=y-by,d=Math.hypot(dx,dy);if(d<r+BR&&d>0){const nx=dx/d,ny=dy/d;x=bx+nx*(r+BR);y=by+ny*(r+BR);const vn=vx*nx+vy*ny;if(vn<0){vx-=1.85*vn*nx;vy-=1.85*vn*ny}}}
    const cd=Math.hypot(x-cx,y-cy);
    if(cd<CUP){vz+=GRAV*dt;z+=vz*dt;
      if(z>=DROP){res='in';if(rec)frames.push([x,y]);x=cx;y=cy;break}}
    else if(z>0){// it crossed the hole without dropping all the way: it meets the far rim
      v=Math.hypot(vx,vy);
      if(z>=CATCH&&v<CATCH_V){res='in';if(rec)frames.push([x,y]);x=cx;y=cy;break}
      // lip-out: the rim pops it up and out, slower the deeper it had sunk, and knocked off line a little
      const nx=(x-cx)/cd,ny=(y-cy)/cd,keep=Math.max(.25,1-z/DROP*.9),vn=vx*nx+vy*ny;
      vx=(vx-vn*nx*.6)*keep;vy=(vy-vn*ny*.6)*keep;z=0;vz=0}
    if((h.water||[]).some(p=>inPoly(x,y,p))){res='water';if(rec)frames.push([x,y]);break}
    if(rec&&st%4===0)frames.push([x,y])}
  if(rec)frames.push([x,y]);return {x,y,res,frames}}

// ---------- drawing ----------
const cv=$('course'),ctx=cv.getContext('2d');let S=1,dpr=1;
function size(){const w=Math.min(innerWidth-32,460),hgt=Math.max(380,innerHeight-300);S=Math.min(w/CW,hgt/CH);dpr=Math.min(3,window.devicePixelRatio||1);
  cv.style.width=CW*S+'px';cv.style.height=CH*S+'px';cv.width=Math.round(CW*S*dpr);cv.height=Math.round(CH*S*dpr)}
addEventListener('resize',()=>{if(g){size();draw()}});
const P=(x,y)=>[x*S*dpr,y*S*dpr];
function path(poly){ctx.beginPath();poly.forEach(([x,y],i)=>{const [a,b]=P(x,y);i?ctx.lineTo(a,b):ctx.moveTo(a,b)});ctx.closePath()}
function draw(){
  if(!g)return;const h=HOLES[g.order[g.hole]],k=S*dpr;ctx.clearRect(0,0,cv.width,cv.height);
  // green with mowing stripes and a white border
  path(h.out);ctx.save();ctx.clip();ctx.fillStyle='#2f9e55';ctx.fillRect(0,0,cv.width,cv.height);
  ctx.fillStyle='rgba(255,255,255,.045)';for(let y=0;y<CH;y+=40){const [a,b]=P(0,y);ctx.fillRect(a,b,cv.width,20*k)}
  for(const s of h.sand||[]){path(s);ctx.fillStyle='#e6cf95';ctx.fill()}
  for(const w of h.water||[]){path(w);ctx.fillStyle='#2f86d0';ctx.fill();ctx.strokeStyle='rgba(255,255,255,.25)';ctx.lineWidth=1.5*dpr;for(let y=w[0][1]+10;y<w[2][1];y+=14){ctx.beginPath();const [a,b]=P(w[0][0]+6,y),[c]=P(w[1][0]-6,y);ctx.moveTo(a,b);ctx.lineTo(c,b);ctx.stroke()}}
  // the starting box
  const [sx1,sy1]=P(h.start[0],h.start[1]),[sx2,sy2]=P(h.start[2],h.start[3]);ctx.fillStyle='rgba(255,255,255,.1)';ctx.fillRect(sx1,sy1,sx2-sx1,sy2-sy1);
  ctx.setLineDash([5*dpr,5*dpr]);ctx.strokeStyle='rgba(255,255,255,.55)';ctx.lineWidth=1.5*dpr;ctx.strokeRect(sx1,sy1,sx2-sx1,sy2-sy1);ctx.setLineDash([]);
  ctx.restore();
  ctx.lineJoin='round';path(h.out);ctx.strokeStyle='#f4f4f0';ctx.lineWidth=6*dpr;ctx.stroke();
  for(const w of h.walls||[]){path(w);ctx.fillStyle='#f4f4f0';ctx.fill()}
  for(const [bx,by,r] of h.bump||[]){const [a,b]=P(bx,by);ctx.beginPath();ctx.arc(a,b,r*k,0,7);ctx.fillStyle='#f4f4f0';ctx.fill();ctx.strokeStyle='#c9c9c2';ctx.lineWidth=3*dpr;ctx.stroke()}
  // the cup and its flag
  {const [a,b]=P(...h.cup);ctx.beginPath();ctx.arc(a,b,CUP*k,0,7);ctx.fillStyle='#101010';ctx.fill();ctx.strokeStyle='rgba(255,255,255,.5)';ctx.lineWidth=1.5*dpr;ctx.stroke();
    if(!g.flagDown){ctx.strokeStyle='#ddd';ctx.lineWidth=2*dpr;ctx.beginPath();ctx.moveTo(a,b);ctx.lineTo(a,b-44*k);ctx.stroke();ctx.fillStyle='#e5484d';ctx.beginPath();ctx.moveTo(a,b-44*k);ctx.lineTo(a+22*k,b-37*k);ctx.lineTo(a,b-30*k);ctx.fill()}}
  // the other player's ball, then yours
  const ball=(x,y,col,alpha)=>{const [a,b]=P(x,y);ctx.globalAlpha=alpha;ctx.fillStyle='rgba(0,0,0,.3)';ctx.beginPath();ctx.arc(a+1.5*dpr,b+2*dpr,BR*k,0,7);ctx.fill();
    const gr=ctx.createRadialGradient(a-2*k,b-2.5*k,1,a,b,BR*k);gr.addColorStop(0,'#fff');gr.addColorStop(1,col);ctx.fillStyle=gr;ctx.beginPath();ctx.arc(a,b,BR*k,0,7);ctx.fill();ctx.globalAlpha=1};
  if(g.opp&&g.opp.hole===g.hole&&!g.opp.sunk)ball(g.opp.x,g.opp.y,'#ffd166',.8);
  if(!g.me.sunk)ball(g.me.x,g.me.y,'#d8d8d8',1);
  // the aiming line: straight, through walls, longer with more power
  if(aimNow){const [a,b]=P(g.me.x,g.me.y),L=(24+aimNow.p*190)*k,ca=Math.cos(aimNow.a),sa=Math.sin(aimNow.a);
    ctx.strokeStyle='rgba(255,255,255,.75)';ctx.lineWidth=3*dpr;ctx.lineCap='round';ctx.beginPath();ctx.moveTo(a+ca*(BR+2)*k,b+sa*(BR+2)*k);ctx.lineTo(a+ca*L,b+sa*L);ctx.stroke();
    ctx.fillStyle=`hsl(${120-aimNow.p*120},85%,60%)`;ctx.beginPath();ctx.arc(a+ca*L,b+sa*L,4*dpr,0,7);ctx.fill()}}

// ---------- a round ----------
let g=null,aimNow=null,soloLen=9;
try{soloLen=+localStorage.getItem('golf-len')===18?18:9}catch(e){}
function paintSolo(){$('len9').setAttribute('aria-checked',soloLen===9?'true':'false');$('len18').setAttribute('aria-checked',soloLen===18?'true':'false');$('playsolo').textContent=`Play ${soloLen} holes`;
  let b=null;try{b=JSON.parse(localStorage.getItem('golf-best2-'+soloLen))}catch(e){}$('solobest').textContent=b?`Your best for ${soloLen} holes: ${b} strokes`:''}
for(const n of [9,18])$('len'+n).onclick=()=>{soloLen=n;try{localStorage.setItem('golf-len',n)}catch(e){}paintSolo()};
paintSolo();
$('sololb').onclick=()=>TimesLB.open('golf',soloLen===18?'h18':'h9');
function startSolo(){stopWaiting(true);saveName();g={mode:'solo',oppName:'',round:1,wins:{me:0,opp:0}};showGame();newRound()}
function startNet(j){window.__oppAv=j.opp&&j.opp.av;if(window.Acct)Acct.match(API,j.mid);g={mode:'net',mid:String(j.mid||''),link:netLink(j.mid),seat:j.seat||'a',oppName:(j.opp&&j.opp.name)||'Opponent',round:1,wins:{me:0,opp:0}};showGame();newRound();blip(660,.12,'triangle')}
$('playsolo').onclick=startSolo;
function showGame(){$('menu').hidden=true;$('game').hidden=false;document.body.classList.add('playing');$('nmme').textContent=myName;$('nmopp').textContent=g.oppName;
  $('players').hidden=g.mode==='solo';
  if(window.Acct){const p=Acct.profile;Acct.badge($('nmme'),p&&p.av,!!p);Acct.badge($('nmopp'),window.__oppAv,g.mode==='net')}size()}
function leaveGame(){if(g&&g.link){g.link.send({t:'leave'});const l=g.link;setTimeout(()=>l.close(),50)}g=null;aimNow=null;
  $('game').hidden=true;$('menu').hidden=false;document.body.classList.remove('playing');paintSolo();hello()}
$('leave').onclick=leaveGame;$('leave2').onclick=leaveGame;
const capOf=h=>g.mode==='solo'?10:h.par+3;
function newRound(){
  // solo plays the course in order; online plays 5 random holes, picked the same way on both sides from the match id and round
  if(g.mode==='solo')g.order=[...Array(soloLen).keys()];else g.order=pickHoles(g.mid+':'+g.round,5);
  Object.assign(g,{hole:0,cards:{me:[],opp:[]},over:false,busy:false,myRe:false,oppRe:false});
  $('actions').hidden=true;$('playactions').hidden=false;$('sub').textContent='';$('again').disabled=false;$('cardwrap').innerHTML='';
  startHole()}
function startHole(){const h=HOLES[g.order[g.hole]],sx=(h.start[0]+h.start[2])/2,sy=(h.start[1]+h.start[3])/2;
  g.me={x:sx,y:sy,strokes:0,sunk:false,done:false};g.flagDown=false;
  g.opp=g.mode==='solo'?null:{hole:g.hole,x:sx-18,y:sy,strokes:0,sunk:false,done:false};
  if(g.opp&&g.mode==='net'&&g.pendingOpp&&g.pendingOpp.h===g.hole){Object.assign(g.opp,g.pendingOpp.s);g.pendingOpp=null}
  paint();draw()}
// a tiny seeded shuffle, so both players get the same holes in the same order
function pickHoles(seed,n){let h=2166136261;for(const c of seed){h^=c.charCodeAt(0);h=Math.imul(h,16777619)>>>0}
  const rnd=()=>{h=(h+0x6D2B79F5)>>>0;let t=h;t=Math.imul(t^t>>>15,t|1);t^=t+Math.imul(t^t>>>7,t|61);return((t^t>>>14)>>>0)/4294967296};
  const a=[...HOLES.keys()];for(let i=a.length-1;i>0;i--){const j=Math.floor(rnd()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a.slice(0,n)}
function total(c){return c.reduce((a,b)=>a+b,0)}
function paint(){const h=HOLES[g.order[g.hole]];
  $('holen').textContent=g.hole+1;$('holes').textContent=g.order.length;$('par').textContent=h.par;$('strokes').textContent=g.me.strokes;
  $('scme').textContent=total(g.cards.me)+(g.me.done?0:g.me.strokes);if(g.opp)$('scopp').textContent=total(g.cards.opp)+(g.opp.done?0:g.opp.strokes);
  $('smme').textContent=g.me.done?'finished hole':'';$('smopp').textContent=g.opp&&g.opp.done?'finished hole':'';
  const st=$('status');st.className='status';
  if(g.over)return;
  if(g.me.done){st.textContent=g.me.sunk?(g.me.strokes===1?'Hole in one!':g.me.strokes-h.par<0?'Under par!':'In the cup!'):'Out of strokes';$('substatus').textContent=g.opp&&!g.opp.done?`Waiting for ${g.oppName} to finish…`:''}
  else{st.textContent=g.busy?'':(g.me.strokes?'Your putt':'Place your ball, then putt');$('substatus').textContent=g.me.strokes?'':'Drag the ball inside the box to move it.'}}
// ---------- your putts ----------
let drag=null;
const ptOf=e=>{const r=cv.getBoundingClientRect();return [(e.clientX-r.left)/S,(e.clientY-r.top)/S]};
cv.addEventListener('pointerdown',e=>{if(!g||g.over||g.busy||g.me.done)return;cv.setPointerCapture(e.pointerId);const [x,y]=ptOf(e),h=HOLES[g.order[g.hole]];
  if(!g.me.strokes&&Math.hypot(x-g.me.x,y-g.me.y)<BR*3.2)drag={mode:'place'};else drag={mode:'aim',x0:e.clientX,y0:e.clientY}});
cv.addEventListener('pointermove',e=>{if(!drag)return;const h=HOLES[g.order[g.hole]];
  if(drag.mode==='place'){const [x,y]=ptOf(e);g.me.x=Math.max(h.start[0]+BR,Math.min(h.start[2]-BR,x));g.me.y=Math.max(h.start[1]+BR,Math.min(h.start[3]-BR,y));draw();return}
  // pull back like a slingshot: the putt goes the opposite way
  const dx=drag.x0-e.clientX,dy=drag.y0-e.clientY,d=Math.hypot(dx,dy),p=Math.min(1,d/170);aimNow=d<6?null:{a:Math.atan2(dy,dx),p};draw()});
const endDrag=cancel=>{if(!drag)return;const was=drag;drag=null;if(was.mode==='aim'&&aimNow&&!cancel&&aimNow.p>.04){const s=aimNow;aimNow=null;myPutt(s)}else{aimNow=null;draw()}};
cv.addEventListener('pointerup',()=>endDrag(false));cv.addEventListener('pointercancel',()=>endDrag(true));
function animate(frames,set,done){const gg=g;let f=0;const tick=()=>{if(g!==gg)return;if(f<frames.length){set(frames[f]);f+=1;draw();requestAnimationFrame(tick)}else done()};requestAnimationFrame(tick)}
function myPutt(s){const h=HOLES[g.order[g.hole]],from={x:g.me.x,y:g.me.y};g.busy=true;g.me.strokes++;paint();blip(320+s.p*200,.07,'triangle',.07);
  const r=putt(h,g.me.x,g.me.y,s.a,s.p,true);
  if(g.mode==='net')g.link.send({t:'move',r:g.round,m:{h:g.hole,a:s.a,p:s.p,fx:from.x,fy:from.y}});
  animate(r.frames,([x,y])=>{g.me.x=x;g.me.y=y},()=>{g.busy=false;
    if(r.res==='water'){g.me.strokes++;g.me.x=from.x;g.me.y=from.y;blip(160,.3,'sine',.06);toastMsg('Splash! One stroke penalty.')}
    if(r.res==='in'){g.me.sunk=true;g.me.done=true;g.flagDown=true;blip(660,.12,'triangle',.08);setTimeout(()=>blip(990,.18,'triangle',.08),110)}
    else if(g.me.strokes>=capOf(h)){g.me.done=true;g.me.strokes=capOf(h)}
    if(g.mode==='net')g.link.send({t:'move',r:g.round,m:{h:g.hole,st:{x:g.me.x,y:g.me.y,strokes:g.me.strokes,sunk:g.me.sunk,done:g.me.done}}});
    paint();draw();checkHole()})}
function toastMsg(t){$('substatus').textContent=t}
// when both players are done with a hole, write the scores down and move on
function checkHole(){if(!g.me.done||(g.opp&&!g.opp.done))return;
  g.cards.me.push(g.me.strokes);if(g.opp)g.cards.opp.push(g.opp.strokes);paintCard();
  const gg=g;setTimeout(()=>{if(g!==gg)return;if(g.hole+1<g.order.length){g.hole++;startHole()}else finish()},1400)}
function paintCard(){const n=g.order.length,par=g.order.map(i=>HOLES[i].par);
  const cell=(v,p)=>v==null?'<td></td>':`<td class="${v<p?'under':v>p?'over':''}">${v}</td>`;
  // a compact scorecard, nine holes per table
  let h='';for(let s=0;s<n;s+=9){const idx=[...Array(Math.min(9,n-s)).keys()].map(i=>i+s);
    h+=`<table class="card"><tr><th>Hole</th>${idx.map(i=>`<th>${i+1}</th>`).join('')}</tr><tr><th>Par</th>${idx.map(i=>`<td>${par[i]}</td>`).join('')}</tr>`+
      `<tr><th>You</th>${idx.map(i=>cell(g.cards.me[i],par[i])).join('')}</tr>`+(g.opp?`<tr><th>${esc(g.oppName.split(' ')[0])}</th>${idx.map(i=>cell(g.cards.opp[i],par[i])).join('')}</tr>`:'')+'</table>'}
  $('cardwrap').innerHTML=h}
const esc=t=>String(t).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function finish(){g.over=true;const me=total(g.cards.me),par=g.order.reduce((a,i)=>a+HOLES[i].par,0),st=$('status');
  $('actions').hidden=false;$('playactions').hidden=true;
  if(g.mode==='solo'){const d=me-par;st.textContent=`${me} strokes`;st.className='status win';
    let best=null;try{best=JSON.parse(localStorage.getItem('golf-best2-'+g.order.length))}catch(e){}const isBest=!best||me<best;if(isBest)try{localStorage.setItem('golf-best2-'+g.order.length,me)}catch(e){}
    $('substatus').textContent=(d===0?'Even par':d<0?`${-d} under par`:`${d} over par`)+(isBest?' · New personal best!':` · Your best: ${best}`);
    if(window.Acct&&Acct.profile){TimesLB.submit('golf',g.order.length===18?'h18':'h9',me).then(r=>{if(r&&r.rank)$('sub').textContent=`#${r.rank} on the ${g.order.length}-hole leaderboard`})}
    else $('sub').textContent='Sign in on the home screen to get on the leaderboard.';
    if(window.Acct)Acct.best('golf','h'+g.order.length+'v2',me,true);return}
  const op=total(g.cards.opp),w=me<op?'me':me>op?'opp':null;
  if(window.Acct)Acct.record('golf','online',!w?'d':w==='me'?'w':'l');
  if(w==='me'){g.wins.me++;st.textContent='You win!';st.className='status win';blip(660,.15,'triangle',.08)}else if(w){g.wins.opp++;st.textContent=g.oppName+' wins';st.className='status lose'}else st.textContent='Tie!';
  $('substatus').textContent=`${me} to ${op}`;$('scme').textContent=g.wins.me;$('scopp').textContent=g.wins.opp;
  if(g.mode==='net'&&g.oppLeft){$('again').disabled=true;$('sub').textContent=g.oppName+' left.'}}
$('again').onclick=()=>{if(!g)return;if(g.mode!=='net'){g.round++;newRound();return}
  g.myRe=true;g.link.send({t:'rematch',r:g.round});if(g.oppRe){g.round++;newRound()}else{$('again').disabled=true;$('sub').textContent='Waiting for '+g.oppName+'…'}};
// ---------- the other player ----------
function onMessage(m){
  if(!g||!m)return;
  if(m.t==='move'&&m.r===g.round&&m.m){const v=m.m;
    if(v.st){const s={x:+v.st.x,y:+v.st.y,strokes:+v.st.strokes|0,sunk:!!v.st.sunk,done:!!v.st.done};
      if(v.h===g.hole&&g.opp){Object.assign(g.opp,s);g.oppAnim=false;paint();draw();checkHole()}else if(v.h>g.hole)g.pendingOpp={h:v.h,s};return}
    // their putt: play it out here so you can watch, then the final spot arrives
    if(v.h===g.hole&&g.opp&&Number.isFinite(v.a)&&v.p>0&&v.p<=1){const h=HOLES[g.order[g.hole]];g.opp.x=+v.fx;g.opp.y=+v.fy;const r=putt(h,g.opp.x,g.opp.y,v.a,v.p,true);
      animate(r.frames,([x,y])=>{if(g.opp){g.opp.x=x;g.opp.y=y}},()=>{})}}
  else if(m.t==='rematch'&&m.r===g.round){g.oppRe=true;if(g.over){if(g.myRe){g.round++;newRound()}else $('sub').textContent=g.oppName+' wants a rematch!'}}
  else if(m.t==='leave'){g.oppLeft=true;if(!g.over){if(window.Acct)Acct.oppLeft();g.over=true;g.wins.me++;const st=$('status');st.textContent=g.oppName+' left: you win';st.className='status win';$('actions').hidden=false;$('playactions').hidden=true}
    $('again').disabled=true;$('sub').textContent=g.oppName+' left.'}}
setInterval(()=>{if(g&&g.mode==='net'&&!g.oppLeft){const l=g.link;if(l.gone||(l.oppAge!=null&&l.oppAge>25000))onMessage({t:'leave'})}},1000);
'''

ICON = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#191919"/><path d="M14 54V20L26 8H50V54Z" fill="#2f9e55" stroke="#f4f4f0" stroke-width="3" stroke-linejoin="round"/><circle cx="38" cy="22" r="4" fill="#101010"/><path d="M38 22V8" stroke="#ddd" stroke-width="1.6"/><path d="M38 8L46 10.5L38 13Z" fill="#e5484d"/><circle cx="26" cy="44" r="3.4" fill="#fff"/><path d="M27 41L35 27" stroke="#fff" stroke-width="1.6" stroke-linecap="round" opacity=".75"/></svg>'''
