#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif (1100x640) com PIL.
Estúdio preto/vermelho neon: palco, roteiro em barras, fila e moderação.
Números reais da demo do agente."""
import os, sys
sys.path.insert(0,os.path.join(os.path.dirname(__file__),"..","src"))
from PIL import Image, ImageDraw, ImageFont
from lives_comunidade import core
RAIZ=os.path.join(os.path.dirname(__file__),".."); L,A=1100,640
def fonte(t,b=False):
    for nome in ("DejaVuSans-Bold.ttf" if b else "DejaVuSans.ttf",):
        for pasta in ("/usr/share/fonts/truetype/dejavu/","/usr/share/fonts/"):
            if os.path.exists(pasta+nome): return ImageFont.truetype(pasta+nome,t)
    return ImageFont.load_default()
def cena(pulso):
    d=core.demo(); img=Image.new("RGB",(L,A),(10,4,7)); dr=ImageDraw.Draw(img,"RGBA")
    dr.ellipse([-220,-260,520,240],fill=(92,10,26,120)); dr.ellipse([760,-220,1260,220],fill=(70,8,24,90))
    dr.rounded_rectangle([36,30,150,72],21,fill=(255,34,68))
    r=6+pulso; dr.ellipse([58-r,51-r,58+r,51+r],fill=(255,255,255))
    dr.text((76,40),"AO VIVO",font=fonte(19,True),fill=(255,255,255))
    dr.text((170,34),"ARA 241 · Lives com a Comunidade",font=fonte(31,True),fill=(255,255,255))
    dr.text((172,72),"roteiro · fila de perguntas · moderação — 127.0.0.1:2410",font=fonte(17),fill=(216,167,176))
    # palco
    dr.rounded_rectangle([36,110,700,330],24,fill=(27,7,14),outline=(255,51,85),width=2)
    dr.ellipse([240,120,500,300],fill=(255,34,68,45))
    dr.text((70,150),"Bastidores do projeto",font=fonte(30,True),fill=(255,255,255))
    dr.text((70,192),"perguntas da comunidade",font=fonte(21),fill=(255,179,193))
    dr.text((70,262),f"roteiro {d['roteiro']['duracao_roteiro_min']} min · diferença {d['roteiro']['diferenca_min']} min",font=fonte(19),fill=(255,230,235))
    # prontidão
    dr.rounded_rectangle([724,110,1064,330],24,fill=(255,255,255,18),outline=(255,255,255,50),width=1)
    dr.text((756,136),"PRONTIDÃO",font=fonte(16,True),fill=(255,143,163))
    dr.text((752,166),str(d["prontidao"]),font=fonte(92,True),fill=(255,255,255))
    dr.text((900,224),"/100",font=fonte(30,True),fill=(255,179,193))
    dr.text((756,282),"2 mensagens para ocultar",font=fonte(18),fill=(255,230,235))
    # roteiro barras
    dr.rounded_rectangle([36,356,620,604],24,fill=(255,255,255,16),outline=(255,255,255,45))
    dr.text((64,376),"Roteiro da live",font=fonte(22,True),fill=(255,255,255)); y=418
    for b in d["roteiro"]["blocos"]:
        dr.text((64,y),b["nome"][:30],font=fonte(16),fill=(247,236,236))
        dr.rounded_rectangle([64,y+24,64+int(440*b["minutos"]/20),y+36],6,fill=(255,51,85))
        dr.text((540,y),f"{b['minutos']} min",font=fonte(16,True),fill=(255,179,193)); y+=40
    # fila + moderação
    dr.rounded_rectangle([644,356,1064,604],24,fill=(255,255,255,16),outline=(255,255,255,45))
    dr.text((672,376),"Fila de perguntas",font=fonte(22,True),fill=(255,255,255)); y=418
    for p in d["fila_perguntas"]:
        dr.rounded_rectangle([672,y,724,y+30],9,fill=(255,34,68))
        dr.text((684,y+5),str(p["votos"]),font=fonte(16,True),fill=(255,255,255))
        dr.text((736,y+5),p["texto"][:34],font=fonte(15),fill=(247,236,236)); y+=40
    dr.text((672,y+2),f"moderação: {d['resumo_chat']['sinalizadas']} de {d['resumo_chat']['total']} sinalizadas",font=fonte(17,True),fill=(255,209,102))
    return img
def main():
    os.makedirs(os.path.join(RAIZ,"assets"),exist_ok=True)
    cena(2).save(os.path.join(RAIZ,"assets","print.png"))
    quadros=[cena(i%4) for i in range(12)]
    quadros[0].save(os.path.join(RAIZ,"assets","demo.gif"),save_all=True,append_images=quadros[1:],duration=140,loop=0)
    print("print.png e demo.gif gerados (1100x640, 12 quadros)")
if __name__=="__main__": main()
