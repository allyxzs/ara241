import argparse, json, sys
from pathlib import Path
from . import core
from .server import servir

AJUDA="""ARA 241 Lives com a Comunidade — transmissões interativas bem moderadas.

Uso: ara241 <comando> [opções]

Comandos:
  demo                    ensaio offline (simulação local rotulada)
  analisar ARQUIVO.json   roteiro, fila de perguntas e triagem do chat
  grafico [ARQUIVO]       gera assets/grafico.svg (ou o caminho dado)
  serve [--porta N]       estúdio web em 127.0.0.1:2410
  --version / --help

Nada é transmitido nem enviado: planejamento e triagem 100% locais.
Segredos no chat são mascarados (••••) em qualquer saída.
"""

def main(argv=None):
    argv=list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("help","-h","--help"): print(AJUDA); return 0
    if argv[0] in ("--version","version"): print(f"ara241 {core.VERSAO}"); return 0
    comando,resto=argv[0],argv[1:]
    p=argparse.ArgumentParser(prog=f"ara241 {comando}")
    try:
        if comando=="demo":
            print(json.dumps(core.demo(),ensure_ascii=False,indent=2))
        elif comando=="analisar":
            p.add_argument("arquivo"); a=p.parse_args(resto)
            dados=json.loads(Path(a.arquivo).read_text(encoding="utf-8"))
            print(json.dumps(core.analisar(dados),ensure_ascii=False,indent=2))
        elif comando=="grafico":
            p.add_argument("arquivo",nargs="?",default="assets/grafico.svg"); a=p.parse_args(resto)
            destino=Path(a.arquivo); destino.parent.mkdir(parents=True,exist_ok=True)
            destino.write_text(core.grafico_svg(),encoding="utf-8")
            print(f"gráfico em {destino}")
        elif comando=="serve":
            p.add_argument("--porta",type=int,default=2410); a=p.parse_args(resto); servir(a.porta)
        else:
            print(f"comando desconhecido: {comando}\n\n{AJUDA}",file=sys.stderr); return 2
    except (core.ErroLive,OSError,ValueError) as e:
        print(f"erro: {e}",file=sys.stderr); return 1
    return 0
