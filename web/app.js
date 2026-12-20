const $=id=>document.getElementById(id);
const fields=[
 ['vibration','Vibration · mm/s',0,12,0.1,5.9],
 ['temperature','Temperature · °C',20,120,1,86],
 ['load','Load · %',0,100,1,85],
 ['hours','Hours since service',0,3000,10,2100],
 ['threshold','Alert threshold',0.05,0.95,0.01,0.4]
];
const controls=[];
for(const [name,label,min,max,step,value] of fields) {
  const el=document.createElement('label');
  el.textContent=label;
  const out=document.createElement('output'),input=document.createElement('input');
  Object.assign(input,{type:'range',name,min,max,step,value});
  controls.push({input,out});
  el.append(out,input);$('inputs').append(el);
}
const percent=x=>x===null?'—':(x*100).toFixed(1)+'%';
let seq=0,timer;
function refresh() {
  const current=++seq, body={};
  for(const {input,out} of controls) {
    out.value=input.value;
    body[input.name]=Number(input.value);
  }
  clearTimeout(timer);
  timer=setTimeout(async()=>{
    try {
      const response=await fetch('/api/predict',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
      if(!response.ok) throw Error('Check the readings and try again.');
      const r=await response.json();
      if(current!==seq) return;
      $('status').textContent='';
      $('score').textContent=percent(r.score);
      $('level').style.width=percent(r.score);
      $('level').style.background=r.alert?'#bf561f':'#167863';
      $('cut').style.left=percent(r.threshold);
      $('flag').textContent=r.alert?'Alert triggered':'Below threshold';
      $('threshold').textContent='The vertical marker shows the '+percent(r.threshold)+' alert threshold.';
      $('features').innerHTML=Object.entries(r.importance).sort((a,b)=>b[1]-a[1]).map(([name,v])=>
        '<div>'+name+'<i style="width:'+percent(v)+'"></i><b>'+percent(v)+'</b></div>').join('');
      const m=r.evaluation;
      $('metrics').innerHTML=[['Precision',percent(m.precision)],['Recall',percent(m.recall)],['ROC AUC',m.auc.toFixed(3)]].map(([k,v])=>'<article><small>'+k+'</small><b>'+v+'</b></article>').join('');
      $('confusion').innerHTML='<tr><td>Fault</td><td>'+m.tp+' caught</td><td>'+m.fn+' missed</td></tr><tr><td>No fault</td><td>'+m.fp+' false alarms</td><td>'+m.tn+' correct</td></tr>';
    } catch(e) { if(current===seq) $('status').textContent=e.message; }
  },100);
}
function preset(values){values.forEach((v,i)=>controls[i].input.value=v);refresh();}
$('inputs').oninput=refresh;
$('normal').onclick=()=>preset([1.3,51,30,250]);
$('high').onclick=()=>preset([7.8,101,95,2900]);
refresh();
