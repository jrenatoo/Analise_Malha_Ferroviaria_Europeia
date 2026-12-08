// Os três algoritmos são executados no navegador, sem servidor.
const $ = id => document.getElementById(id);
const fmt = n => n.toLocaleString('pt-BR', {maximumFractionDigits:2, minimumFractionDigits:2});
const pair = (a,b) => [a,b].sort().join('|');
const rad = x => x*Math.PI/180;
function haversine(a,b){
  const h = Math.sin(rad(b.lat-a.lat)/2)**2 + Math.cos(rad(a.lat))*Math.cos(rad(b.lat))*Math.sin(rad(b.lon-a.lon)/2)**2;
  return 2*6371*Math.asin(Math.sqrt(Math.min(1,h)));
}
function adjacency(nodes, edges){
  const adj = Object.fromEntries(nodes.map(n=>[n.id,[]]));
  for(const e of edges){adj[e.source].push([e.target,e.weight]);adj[e.target].push([e.source,e.weight]);}
  return adj;
}
// Fila de prioridade simples por ordenação: suficiente para 12 vértices.
function busca(adj, origem, destino, heuristica){
  const dist = {[origem]:0}, anterior = {}, visitados = new Set();
  const fila = [[heuristica(origem),origem]];
  while(fila.length){
    fila.sort((a,b)=>a[0]-b[0] || (a[1]<b[1]?-1:a[1]>b[1]?1:0));
    const [,atual]=fila.shift();
    if(visitados.has(atual)) continue;
    visitados.add(atual);
    if(atual===destino){
      const caminho=[destino];
      while(caminho[caminho.length-1]!==origem) caminho.push(anterior[caminho[caminho.length-1]]);
      return {path:caminho.reverse(),cost:dist[destino],visited:[...visitados]};
    }
    for(const [vizinho,peso] of adj[atual]){
      const novo=dist[atual]+peso;
      if(novo<(dist[vizinho]??Infinity)){
        dist[vizinho]=novo;anterior[vizinho]=atual;
        fila.push([novo+heuristica(vizinho),vizinho]);
      }
    }
  }
  return {path:[],cost:Infinity,visited:[...visitados]};
}
function dijkstra(adj,a,b){return busca(adj,a,b,()=>0);}
function astar(adj,a,b,cidades){return busca(adj,a,b,n=>haversine(cidades[n],cidades[b]));}
function kruskal(nodes,edges){
  const pai=Object.fromEntries(nodes.map(n=>[n.id,n.id]));
  function raiz(n){while(pai[n]!==n)n=pai[n];return n;}
  const mst=[];
  for(const e of [...edges].sort((a,b)=>a.weight-b.weight)){
    const a=raiz(e.source),b=raiz(e.target);
    if(a!==b){mst.push(e);pai[b]=a;}
    if(mst.length===nodes.length-1)break;
  }
  return mst;
}
const sum = edges=>edges.reduce((s,e)=>s+e.weight,0);
let data,cidades,adj,mst,adjMst,results,mode='dijkstra';
// Projeção geográfica simples, igual à usada no mapa-base local.
function pos(n){return [25+(n.lon+12)*730/35,25+(55-n.lat)*470/19];}
const offsets={LIS:[-9,-10,'end'],MAD:[0,19,'middle'],PAR:[-10,-12,'end'],BRU:[-10,-10,'end'],AMS:[0,-13,'middle'],LUX:[13,13,'start'],BER:[0,-13,'middle'],BRN:[-7,19,'end'],VIE:[-11,19,'end'],PRG:[0,-13,'middle'],BTS:[10,-12,'start'],BUD:[12,17,'start']};
function svgEl(tag, attrs){const el=document.createElementNS('http://www.w3.org/2000/svg',tag);for(const [k,v] of Object.entries(attrs))el.setAttribute(k,v);return el;}
function renderMap(){
  $('links').replaceChildren();$('cities').replaceChildren();
  const r=results[mode], chosen=new Set(mst.map(e=>pair(e.source,e.target)));
  const route=new Set(r.path.slice(1).map((n,i)=>pair(r.path[i],n)));
  const visited=new Set(r.visited);
  function line(e, color, width, dash){
    const [x1,y1]=pos(cidades[e.source]),[x2,y2]=pos(cidades[e.target]);
    const el=svgEl('line',{x1,y1,x2,y2,stroke:color,'stroke-width':width,...(dash?{'stroke-dasharray':dash}:{})});
    const tip=svgEl('title',{});tip.textContent=`${cidades[e.source].name} – ${cidades[e.target].name}: ${fmt(e.weight)} km`;el.append(tip);$('links').append(el);
  }
  for(const e of data.edges){const removed=mode==='mst'&&!chosen.has(pair(e.source,e.target));line(e,removed?'#b4c2cb':'#8da5b4',removed?1.7:2.8,removed?'5 5':null);}
  for(const e of data.edges)if(route.has(pair(e.source,e.target)))line(e,'#087f79',4.5);
  for(const n of data.nodes){
    const [x,y]=pos(n),[dx,dy,anchor]=offsets[n.id]||[9,-9,'start'];
    const endpoint=n.id===r.path[0]||n.id===r.path.at(-1);
    const c=svgEl('circle',{cx:x,cy:y,r:endpoint?7:5.5,fill:endpoint?'#087f79':visited.has(n.id)?'#f1c46c':'#386c91'});
    const title=svgEl('title',{});title.textContent=`${n.name}, ${n.country}`;c.append(title);
    const t=svgEl('text',{x:x+dx,y:y+dy,'text-anchor':anchor});t.textContent=n.name;
    $('cities').append(c,t);
  }
}
function renderResults(){
  const labels={dijkstra:'Dijkstra',astar:'A*',mst:'Dijkstra na MST'};
  const items=Object.entries(results).map(([k,r])=>`<div class="result"><div class="result-top"><b>${labels[k]}</b><strong>${fmt(r.cost)} km</strong></div><p>${r.path.map(n=>cidades[n].name).join(' → ')}</p><small>${r.visited.length} nós visitados</small></div>`).join('');
  const aumento=100*(results.mst.cost-results.dijkstra.cost)/results.dijkstra.cost;
  $('results').innerHTML=`<h3 class="results-title">Resultados da simulação</h3>${items}<div class="impact"><span>Aumento do percurso na MST</span><strong>${fmt(aumento)}%</strong><span>${fmt(results.mst.cost-results.dijkstra.cost)} km adicionais no modelo.</span></div>`;
}
function calculate(){
  const a=$('origin').value,b=$('destination').value;
  if(a===b){$('error').textContent='Escolha capitais diferentes.';return;}
  $('error').textContent='';
  results={dijkstra:dijkstra(adj,a,b),astar:astar(adj,a,b,cidades),mst:dijkstra(adjMst,a,b)};
  renderResults();renderMap();
}
async function init(){
  try{
    const res=await fetch('data/graph_europa.json');if(!res.ok)throw Error('JSON não encontrado');data=await res.json();
    cidades=Object.fromEntries(data.nodes.map(n=>[n.id,n]));adj=adjacency(data.nodes,data.edges);mst=kruskal(data.nodes,data.edges);adjMst=adjacency(data.nodes,mst);
    let total=0,count=0;
    for(let i=0;i<data.nodes.length;i++)for(let j=i+1;j<data.nodes.length;j++){
      const a=data.nodes[i].id,b=data.nodes[j].id;const d=dijkstra(adj,a,b).cost,m=dijkstra(adjMst,a,b).cost;total+=(m/d-1)*100;count++;
    }
    const metrics=[['Capitais',data.nodes.length,`${data.edges.length} conexões originais`],['Árvore mínima',mst.length+' arestas',`${data.edges.length-mst.length} conexões removidas`],['Redução do peso',fmt(100*(1-sum(mst)/sum(data.edges)))+'%',`${fmt(sum(data.edges))} → ${fmt(sum(mst))} km`],['Aumento médio das rotas',fmt(total/count)+'%',`${count} pares de capitais`]];
    $('metrics').innerHTML=metrics.map(([a,b,c])=>`<div class="metric"><small>${a}</small><strong>${b}</strong><em>${c}</em></div>`).join('');
    for(const id of ['origin','destination']) for(const n of [...data.nodes].sort((a,b)=>a.name.localeCompare(b.name,'pt-BR'))){const o=document.createElement('option');o.value=n.id;o.textContent=n.name;$(id).append(o);}
    $('origin').value='BRN';$('destination').value='VIE';
    $('route-form').addEventListener('submit',e=>{e.preventDefault();calculate();});
    document.querySelectorAll('[data-mode]').forEach(button=>button.addEventListener('click',()=>{mode=button.dataset.mode;document.querySelectorAll('[data-mode]').forEach(b=>b.setAttribute('aria-pressed',String(b===button)));renderMap();}));
    calculate();
  }catch(e){$('error').textContent='Não foi possível carregar o grafo. Abra a página por um servidor HTTP local ou pelo GitHub Pages.';console.error(e);}
}
if(typeof document!=='undefined')document.addEventListener('DOMContentLoaded',init);
if(typeof module!=='undefined')module.exports={haversine,adjacency,dijkstra,astar,kruskal};
