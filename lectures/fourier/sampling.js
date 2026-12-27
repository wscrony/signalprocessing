function samplingLab() {
  const area = $('[data-area]'), plot = $('[data-plot]'), c = plot.getContext('2d');
  const count = $('[data-n]'), mode = $('[data-mode]'), scrub = $('[data-scrub]'), play = $('[data-run]');
  const fmt = x => String(+x.toFixed(6)).replace('-', '−');
  const C = t => Math.cos(2*Math.PI*t);
  const Y = t => 3*C(t) + 4*Math.sin(4*Math.PI*t);
  const product = t => C(t)*Y(t), square = t => C(t)**2;
  let timer;
  function stop() {
    clearInterval(timer); timer = null;
    play.textContent = '한 칸씩 재생';
  }
  function paint() {
    if (area.hidden || !plot.clientWidth) return;
    const n = +count.value, m = +scrub.value, dt = 1/n, t = (m-1)/n;
    const numerator = mode.value === 'product', f = numerator ? product : square;
    const w = plot.clientWidth, h = 340, scale = Math.min(3,window.devicePixelRatio || 1);
    plot.width = Math.round(w*scale); plot.height = Math.round(h*scale);
    c.scale(scale,scale);
    const X = u => 33+(w-56)*u;
    function line(x,y,u,v,color,width=1) {
      c.strokeStyle=color; c.lineWidth=width;
      c.beginPath(); c.moveTo(x,y); c.lineTo(u,v); c.stroke();
    }
    function text(x,y,str,align='left') {
      c.fillStyle='#143055'; c.textAlign=align; c.font='bold 13px sans-serif';
      c.fillText(str,x,y);
    }
    function chart(top,fn,lo,hi,bar) {
      const V = z => top+104*(hi-z)/(hi-lo);
      c.fillStyle='#fff3de'; c.fillRect(X(t),top,X(dt)-X(0),104);
      if (bar) {
        for (let i=0;i < m;i++) {
          const v=V(fn(i/n));
          c.fillStyle=i===m-1?'#ffc981':fn(i/n) < 0?'#ffdad6':'#cfe2ff';
          c.fillRect(X(i/n),v,X(dt)-X(0),V(0)-v);
        }
      }
      for (let i=0;i <= n;i++) line(X(i/n),top,X(i/n),top+104,'#d8e3ef',.65);
      for (const z of new Set([lo,0,hi])) {
        line(X(0),V(z),X(1),V(z),z===0?'#8499b3':'#d8e3ef');
        text(26,V(z)+4,fmt(z),'right');
      }
      c.beginPath();
      for(let j=0;j <= 640;j++) c.lineTo(X(j/640),V(fn(j/640)));
      c.strokeStyle=bar?'#007264':'#164add'; c.lineWidth=2.4; c.stroke();
      for(let i=0;i < m;i++) {
        const x=X(i/n),y=V(fn(i/n)),color=i===m-1?'#c43e04':'#132e56';
        if(bar) line(x,y,X((i+1)/n),y,color,2.5);
        c.beginPath(); c.arc(x,y,i===m-1?5:n>32?1.5:3.4,0,Math.PI*2);
        c.fillStyle=color;c.fill();
      }
      line(X(t),top,X(t),top+104,'#c43e04',1.4);
    }
    text(12,19,'C(t) = cos(2πt)'); text(w-12,19,'1 Hz  ·  1초','right');
    chart(35,C,-1,1,false);
    text(12,171,numerator?'y(t) C(t)':'C²(t)'); text(w-12,171,'밑변  1/'+n+'초','right');
    chart(187,f,numerator?-3:0,numerator?7:1,true);
    for(let i=0;i < 5;i++) text(X(i/4),311,fmt(i/4)+(i===4?'초':''),'center');
    const left=X(t),right=X(m/n);
    line(left,326,right,326,'#c43e04',2);
    for(const x of [left,right]) line(x,320,x,332,'#c43e04',2);
    let top=0,bottom=0;
    const rows = document.createDocumentFragment();
    for(let i=0;i < m;i++) {
      const u=i/n, tr=document.createElement('tr');
      top+=product(u);bottom+=square(u);
      for(const num of [i,u,C(u),Y(u),square(u),product(u),square(u)*dt,product(u)*dt]) {
        const td=document.createElement('td'); td.textContent=fmt(num);tr.append(td);
      }
      rows.append(tr);
    }
    $('[data-rows]').replaceChildren(rows);
    $('[data-count]').textContent=m+' / '+n+'번 측정';
    $('[data-width]').textContent='1초 ÷ '+n+'칸 = '+fmt(dt)+'초씩';
    $('[data-read]').textContent=m+'번째 칸은 '+fmt(t)+'초에서 시작합니다. C = '+fmt(C(t))+
      (numerator?', y = '+fmt(Y(t))+'입니다. y = 3C + 4 sin(4πt)입니다.':'입니다.');
    const rounded = x => Math.abs(x-Number(x.toFixed(6))) > 1e-10;
    const sign = x => rounded(x)?' ≈ ':' = ';
    const unit = numerator?'':'초';
    $('[data-cell]').textContent='이 칸의 넓이'+sign(f(t))+fmt(f(t))+' × (1/'+n+')'+
      (rounded(f(t))?' ≈ ':sign(f(t)*dt))+fmt(f(t)*dt)+unit;
    $('[data-sum]').textContent=(numerator?'Σ yC':'Σ C²')+sign(numerator?top:bottom)+fmt(numerator?top:bottom)+
      '  ·  넓이 합'+sign((numerator?top:bottom)*dt)+fmt((numerator?top:bottom)*dt)+unit;
    $('[data-ratio]').textContent=m===n?'a = ('+fmt(top)+' × 1/'+n+') / ('+fmt(bottom)+' × 1/'+n+') = '+fmt(top/bottom):
      '아직 한 주기를 재는 중입니다. '+(n-m)+'칸 남았습니다.';
    $('[data-limit]').textContent=n===2?'두 점 모두 C² = 1입니다. 두 칸의 넓이는 1초로, 실제 0.5초의 두 배입니다.':
      numerator?'가로축 아래 넓이는 뺍니다. 이 예에서 분자의 적분은 1.5입니다.':
      '한 칸의 왼쪽에서 읽은 높이를 오른쪽 끝까지 유지합니다. N을 늘려도 위 곡선은 한 바퀴만 돕니다.';
  }
  function reset() {
    stop(); scrub.max=count.value; scrub.value=count.value; paint();
  }
  count.onchange=reset;
  scrub.oninput=()=>{stop();paint();};
  mode.onchange=paint; $('[data-all]').onclick=reset;
  play.onclick=()=>{
    if(timer) {stop();return;}
    if(+scrub.value===+count.value) scrub.value='1';
    paint(); play.textContent='일시 정지';
    timer=setInterval(()=>{
      if(!section.isConnected || area.hidden) {stop();return;}
      scrub.stepUp();paint();
      if(+scrub.value>=+count.value) stop();
    }, Math.max(110,Math.min(1150,9200/+count.value)));
  };
  new ResizeObserver(paint).observe(plot);
  return page=>{
    stop();area.hidden=page < 21 || page>30;
    if (area.hidden) return;
    count.value=String(({26:8,27:32,28:128,29:32,30:32})[page] || 4);
    mode.value=page===30?'product':'square';reset();
  };
}
const setLabPage = samplingLab();
