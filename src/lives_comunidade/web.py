"""Página do ARA 241: estúdio preto com neon vermelho — palco da live,
roteiro em linha do tempo, fila de perguntas e mesa de moderação."""

PAGINA = r"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ARA 241 — Lives com a Comunidade</title>
<style>
*{box-sizing:border-box}body{margin:0;font-family:Inter,system-ui,Arial,sans-serif;color:#f7ecec;
background:radial-gradient(900px 480px at 18% -10%,#5c0a1a 0,transparent 60%),
radial-gradient(700px 420px at 95% 0,#2b0712 0,transparent 55%),#070304;min-height:100vh}
header{display:flex;flex-wrap:wrap;gap:14px;align-items:center;justify-content:space-between;
max-width:1180px;margin:0 auto;padding:26px 20px 8px}
h1{margin:0;font-size:34px;letter-spacing:-.5px}h1 span{color:#ff3355}
.sub{color:#d8a7b0;margin:4px 0 0}
.aovivo{display:inline-flex;gap:8px;align-items:center;background:#ff2244;color:#fff;font-weight:800;
padding:8px 16px;border-radius:999px;box-shadow:0 0 24px #ff224488;letter-spacing:1px}
.aovivo i{width:10px;height:10px;border-radius:50%;background:#fff;animation:pulsa 1.2s infinite}
@keyframes pulsa{50%{opacity:.25}}
nav{display:flex;gap:8px;flex-wrap:wrap;max-width:1180px;margin:10px auto 0;padding:0 20px}
nav button{background:#ffffff14;color:#ffd7de;border:1px solid #ff335555;border-radius:999px;
padding:8px 16px;font:inherit;cursor:pointer;backdrop-filter:blur(8px)}
nav button.ativo{background:linear-gradient(90deg,#ff2244,#ff7a59);color:#fff;border-color:transparent}
main{max-width:1180px;margin:0 auto;padding:18px 20px 40px;display:grid;
grid-template-columns:1.15fr .85fr;gap:18px}
@media(max-width:860px){main{grid-template-columns:1fr}}
.cartao{background:linear-gradient(160deg,#ffffff14,#ffffff08);border:1px solid #ffffff22;
border-radius:22px;padding:20px;backdrop-filter:blur(14px);box-shadow:0 18px 40px #000a}
.cartao h2{margin:0 0 14px;font-size:19px}
.grande{font-size:52px;font-weight:900;line-height:1;color:#fff}
.grande small{font-size:18px;color:#ffb3c1}
.palco{grid-column:1/-1;display:grid;grid-template-columns:1.4fr .6fr;gap:18px;align-items:center;
background:linear-gradient(120deg,#2b0712,#12040a 60%);border-color:#ff335566}
@media(max-width:860px){.palco{grid-template-columns:1fr}}
.tela{aspect-ratio:16/7;border-radius:16px;border:1px solid #ff335577;display:flex;
flex-direction:column;align-items:center;justify-content:center;gap:6px;text-align:center;
background:radial-gradient(420px 180px at 50% 0,#ff224455,transparent),#0b0507;padding:16px}
.tela b{font-size:22px}.tela span{color:#ffb3c1}
.bloco{display:grid;grid-template-columns:74px 1fr auto;gap:12px;align-items:center;padding:10px 0;
border-bottom:1px dashed #ffffff26}
.bloco .quando{color:#ff8fa3;font-variant-numeric:tabular-nums;font-weight:700}
.barra{height:8px;border-radius:99px;background:#ffffff1c;margin-top:6px;overflow:hidden}
.barra i{display:block;height:100%;background:linear-gradient(90deg,#ff2244,#ffb35c);border-radius:99px}
.pilula{display:inline-block;padding:2px 10px;border-radius:999px;background:#ff335522;
border:1px solid #ff335566;color:#ffb3c1;font-size:12px;margin-right:6px}
.pergunta,.sinal{display:flex;gap:12px;padding:11px 0;border-bottom:1px dashed #ffffff26;align-items:flex-start}
.votos{background:#ff2244;color:#fff;border-radius:14px;min-width:52px;text-align:center;
padding:6px 4px;font-weight:900}.votos small{display:block;font-weight:600;font-size:10px}
.sinal .acao{margin-left:auto;white-space:nowrap}
textarea{width:100%;min-height:150px;background:#00000066;color:#ffe9ed;border:1px solid #ffffff33;
border-radius:14px;padding:12px;font:12px ui-monospace,monospace}
button.acao{background:linear-gradient(90deg,#ff2244,#ff7a59);color:#fff;border:0;border-radius:999px;
padding:10px 20px;font:inherit;font-weight:800;cursor:pointer}
.nota{color:#d8a7b0;font-size:13px;line-height:1.5}
</style></head><body>
<header><div><h1>ARA 241 · Lives <span>com a Comunidade</span></h1>
<p class="sub">Transmissões interativas bem moderadas — roteiro, fila e chat triado, 127.0.0.1:2410</p></div>
<span class="aovivo"><i></i>AO VIVO · LOCAL</span></header>
<nav id="abas"></nav>
<main>
<section class="cartao palco"><div class="tela"><span>palco da demo (simulação local)</span>
<b id="titulo">…</b><span id="palco-sub">nada é transmitido: é o ensaio da live</span></div>
<div><div class="grande" id="prontidao">–<small>/100</small></div>
<p class="nota">índice de prontidão</p><p class="nota" id="recomendacao"></p></div></section>
<section class="cartao" id="sec-roteiro"><h2>Roteiro da live</h2><div id="roteiro"></div>
<p class="nota" id="roteiro-nota"></p></section>
<section class="cartao" id="sec-fila"><h2>Fila de perguntas</h2><div id="fila"></div>
<p class="nota" id="temas"></p></section>
<section class="cartao" id="sec-moderacao"><h2>Mesa de moderação</h2><div id="moderacao"></div>
<p class="nota" id="chat-nota"></p></section>
<section class="cartao"><h2>Ensaiar outra live</h2>
<p class="nota">Cole o JSON da sua live (título, duração, blocos, perguntas, regras e chat).
A análise é 100% local e segredos são mascarados (••••).</p>
<textarea id="entrada" aria-label="JSON da live"></textarea>
<p><button class="acao" id="analisar">Analisar ensaio</button></p>
<p class="nota" id="resultado"></p></section>
</main>
<script>
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const abas=[['roteiro','Roteiro'],['fila','Perguntas'],['moderacao','Moderação']];
document.getElementById('abas').innerHTML=abas.map(([id,n],i)=>
 '<button data-alvo="sec-'+id+'" class="'+(i?'':'ativo')+'">'+n+'</button>').join('');
document.querySelectorAll('#abas button').forEach(b=>b.onclick=()=>{
 document.querySelectorAll('#abas button').forEach(x=>x.classList.remove('ativo'));
 b.classList.add('ativo');
 document.getElementById(b.dataset.alvo).scrollIntoView({behavior:'smooth',block:'start'});});
function mostrar(d){
 document.getElementById('titulo').textContent=d.titulo;
 document.getElementById('prontidao').innerHTML=d.prontidao+'<small>/100</small>';
 document.getElementById('recomendacao').textContent=d.recomendacoes.join(' · ');
 const maior=Math.max(...d.roteiro.blocos.map(b=>b.minutos));
 document.getElementById('roteiro').innerHTML=d.roteiro.blocos.map(b=>
  '<div class="bloco"><span class="quando">'+b.inicio_min+'–'+b.fim_min+' min</span><div>'+
  '<b>'+esc(b.nome)+'</b> <span class="pilula">'+esc(b.tipo)+'</span>'+
  '<div class="barra"><i style="width:'+Math.round(100*b.minutos/maior)+'%"></i></div></div>'+
  '<b>'+b.minutos+' min</b></div>').join('');
 document.getElementById('roteiro-nota').textContent='Roteiro de '+d.roteiro.duracao_roteiro_min+
  ' min para uma live de '+d.roteiro.duracao_planejada_min+' min (diferença '+
  d.roteiro.diferenca_min+' min).';
 document.getElementById('fila').innerHTML=d.fila_perguntas.map(p=>
  '<div class="pergunta"><span class="votos">'+p.votos+'<small>votos</small></span><div>'+
  '<b>'+p.posicao+'. '+esc(p.texto)+'</b><br><span class="pilula">'+esc(p.tema)+'</span>'+
  '<span class="nota">'+esc(p.autor)+'</span></div></div>').join('')||'<p class="nota">Fila vazia.</p>';
 document.getElementById('temas').textContent='Temas: '+Object.entries(d.perguntas_por_tema)
  .map(([t,n])=>t+' ('+n+')').join(' · ')+
  (d.perguntas_duplicadas_removidas?' · '+d.perguntas_duplicadas_removidas+' duplicada(s) removida(s)':'');
 document.getElementById('moderacao').innerHTML=d.moderacao.map(m=>
  '<div class="sinal"><div><b>'+esc(m.autor)+'</b><br>'+esc(m.texto)+'<br>'+
  m.motivos.map(x=>'<span class="pilula">'+esc(x)+'</span>').join('')+'</div>'+
  '<span class="pilula acao">'+esc(m.acao)+'</span></div>').join('')||
  '<p class="nota">Nenhuma mensagem sinalizada.</p>';
 document.getElementById('chat-nota').textContent=d.resumo_chat.sinalizadas+' de '+
  d.resumo_chat.total+' mensagens sinalizadas · modo lento de '+
  d.resumo_chat.modo_lento_seg+' s · '+d.nota+'.';
}
fetch('/api/demo').then(r=>r.json()).then(mostrar);
document.getElementById('analisar').onclick=async()=>{
 let corpo; try{corpo=JSON.parse(document.getElementById('entrada').value)}
 catch(e){document.getElementById('resultado').textContent='JSON inválido: '+e.message;return}
 const r=await fetch('/api/analisar',{method:'POST',headers:{'Content-Type':'application/json'},
  body:JSON.stringify(corpo)});
 const d=await r.json();
 document.getElementById('resultado').textContent=d.erro?('⚠️ '+d.erro):
  '✅ Prontidão '+d.prontidao+'/100 · '+d.fila_perguntas.length+' perguntas na fila.';
 if(!d.erro)mostrar(d);
};
</script></body></html>
"""
