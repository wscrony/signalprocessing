function sensorLab() {
  const k=$('[data-freq]'), wave=$('[data-wave]'), lab=$('[data-sensor]');
  const records=new Map();
  const names=['Cosine','Sine'];
  const q=Math.SQRT1_2, a=Math.sqrt(2+Math.SQRT2)/2, b=Math.sqrt(2-Math.SQRT2)/2, u=Math.SQRT2;
  const x=[2,u+a,-q,-u-b,-1,-u-b,-q,u+a,2,u-a,q,-u+b,-3,-u+b,q,u-a];
  const fmt=v=>String(+v.toFixed(5)).replace('-','−');
  function row(target,values) {
    const tr=document.createElement('tr');
    for(const value of values) {
      const td=document.createElement('td'); td.textContent=value; tr.append(td);
    }
    target.append(tr);
  }
  function calculate(f,w,save) {
    const basis=w===0?Math.cos:Math.sin;
    const rows=x.map((v,n)=>{
      const r=basis(2*Math.PI*f*n/16);
      return [n,n/16,v,r,v*r,r*r];
    });
    const sum=i=>rows.reduce((s,r)=>s+r[i],0);
    const top=sum(4), bottom=sum(5);
    if(save) records.set(6*w+f,Math.round(top/bottom*1e9)/1e9);
    return {rows,top,bottom};
  }
  function refresh(check=false) {
    const f=+k.value,w=wave.selectedIndex, id=6*w+f;
    const {rows,top,bottom}=calculate(f,w,check);
    const cells=$('[data-coeff]'), products=$('[data-products]');
    cells.replaceChildren(); products.replaceChildren();
    const found=[];
    for(let j=0;j < 2;j++) {
      row(cells,[names[j],...Array.from({length:6},(_,i)=>records.get(j*6+i+1)??'·')]);
    }
    for(let j=1;j <= 6;j++) if(records.get(j)||records.get(j+6)) found.push(j+' Hz');
    $('[data-formula]').textContent='R = '+(w?'sin':'cos')+'(2π × '+f+' × t). 매 칸 '+fmt(360*f/16)+'°씩 돕니다.';
    for (const data of rows) row(products,data.map(fmt));
    if(records.has(id)) row(products,['합','','','',fmt(top),fmt(bottom)]);
    $('[data-match]').textContent=records.has(id)?
      f+' Hz '+names[w]+' 계수 = '+fmt(top)+' / '+fmt(bottom)+' = '+records.get(id)+
      (records.get(id)===0?'입니다. 다른 기준의 결과도 확인하세요.':'입니다. 이 수만큼 기준 파동을 곱합니다.'):
      '현재 '+f+' Hz '+names[w]+'을 선택했습니다. 먼저 이 후보를 계산하세요.';
    $('[data-found]').textContent=records.size===12?
      '12칸 검사 완료 · '+found.join(', ')+'에서 계수가 남아 총 '+found.length+'개 주파수를 찾았습니다.':
      records.size+' / 12칸 검사 · 전체 성분 수는 아직 모릅니다.';
  }
  k.onchange=wave.onchange=()=>refresh();
  $('[data-probe]').onclick=()=>refresh(true);
  $('[data-again]').onclick=()=>{records.clear(); refresh();};
  $('[data-finish]').onclick=()=>{
    for(let f=1;f <= 6;f++) for(let w=0;w < 2;w++) calculate(f,w,true);
    refresh();
  };
  return page=>{
    lab.hidden=page < 34 || page>41;
    if(!lab.hidden){
      k.value=page===39?'2':page===40?'5':'1';
      wave.selectedIndex=page===40?1:0;
      refresh();
    }
  };
}
const setSensor=sensorLab();
