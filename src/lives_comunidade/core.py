"""Núcleo do ARA 241 — Lives com a Comunidade.

Prepara transmissões interativas bem moderadas, 100% local: confere o
roteiro contra a duração planejada, ordena a fila de perguntas por
votos (agrupando temas) e tria o chat com regras de moderação
determinísticas. Nada é transmitido nem enviado: é planejamento e
triagem offline sobre dados que o usuário fornece. Segredos que
aparecerem no chat são mascarados antes de qualquer saída.
"""
import re
import unicodedata

VERSAO = "1.0.0"
PORTA = 2410


class ErroLive(ValueError):
    pass


def _norm(texto):
    texto = unicodedata.normalize("NFKD", str(texto).lower())
    return "".join(c for c in texto if not unicodedata.combining(c)).strip()


def mascarar(texto):
    """Mascara segredos: token=…, senha=…, Bearer …, e-mails e números longos."""
    texto = re.sub(r"(?i)\b(token|senha|password|api[_-]?key|segredo)\s*=\s*\S+",
                   r"\1=••••", str(texto))
    texto = re.sub(r"(?i)\bBearer\s+\S+", "Bearer ••••", texto)
    texto = re.sub(r"\b([\w.+-])[\w.+-]*@([\w-]+\.[\w.-]+)", r"\1•••@\2", texto)
    texto = re.sub(r"\b\d[\d .-]{7,}\d\b",
                   lambda m: "••••" + re.sub(r"\D", "", m.group())[-4:], texto)
    return texto


def _inteiro(valor, campo, minimo=0):
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        raise ErroLive(f"campo {campo} precisa ser número")
    valor = int(valor)
    if valor < minimo:
        raise ErroLive(f"campo {campo} precisa ser >= {minimo}")
    return valor


def analisar_roteiro(dados):
    blocos_brutos = dados.get("blocos") or []
    if not isinstance(blocos_brutos, list) or not blocos_brutos:
        raise ErroLive("informe ao menos um bloco do roteiro em 'blocos'")
    blocos, cursor = [], 0
    for i, b in enumerate(blocos_brutos):
        if not isinstance(b, dict) or not str(b.get("nome", "")).strip():
            raise ErroLive(f"bloco {i + 1} sem nome")
        minutos = _inteiro(b.get("minutos"), f"blocos[{i}].minutos", 1)
        blocos.append({"nome": mascarar(b["nome"]), "tipo": str(b.get("tipo", "conteudo")),
                       "minutos": minutos, "inicio_min": cursor,
                       "fim_min": cursor + minutos})
        cursor += minutos
    planejada = _inteiro(dados.get("duracao_min", cursor), "duracao_min", 1)
    tipos = {}
    for b in blocos:
        tipos[b["tipo"]] = tipos.get(b["tipo"], 0) + b["minutos"]
    return {"blocos": blocos, "duracao_planejada_min": planejada,
            "duracao_roteiro_min": cursor, "diferenca_min": cursor - planejada,
            "minutos_por_tipo": dict(sorted(tipos.items())),
            "tem_interacao": any(b["tipo"] in ("perguntas", "chat", "enquete")
                                 for b in blocos)}


def fila_perguntas(dados):
    perguntas = dados.get("perguntas") or []
    if not isinstance(perguntas, list):
        raise ErroLive("'perguntas' precisa ser uma lista")
    fila, temas, vistos, duplicadas = [], {}, set(), 0
    for i, p in enumerate(perguntas):
        if not isinstance(p, dict) or not str(p.get("texto", "")).strip():
            raise ErroLive(f"pergunta {i + 1} sem texto")
        chave = _norm(p["texto"])
        if chave in vistos:
            duplicadas += 1
            continue
        vistos.add(chave)
        tema = str(p.get("tema", "geral")).strip() or "geral"
        temas[tema] = temas.get(tema, 0) + 1
        fila.append({"autor": mascarar(p.get("autor", "anonimo")),
                     "texto": mascarar(p["texto"]), "tema": tema,
                     "votos": _inteiro(p.get("votos", 0), f"perguntas[{i}].votos")})
    fila.sort(key=lambda p: (-p["votos"], _norm(p["autor"]), _norm(p["texto"])))
    for pos, p in enumerate(fila, 1):
        p["posicao"] = pos
    return fila, dict(sorted(temas.items())), duplicadas


def triar_chat(dados):
    regras = dados.get("regras") or {}
    bloqueadas = [_norm(p) for p in regras.get("palavras_bloqueadas", []) if str(p).strip()]
    chat = dados.get("chat") or []
    if not isinstance(chat, list):
        raise ErroLive("'chat' precisa ser uma lista")
    moderacao, vistos = [], set()
    for i, m in enumerate(chat):
        if not isinstance(m, dict) or not str(m.get("texto", "")).strip():
            raise ErroLive(f"mensagem {i + 1} do chat sem texto")
        texto, norm = str(m["texto"]), _norm(m["texto"])
        motivos = []
        if any(p in norm for p in bloqueadas):
            motivos.append("palavra_bloqueada")
        if re.search(r"(?i)\b(token|senha|password|api[_-]?key)\s*=|Bearer\s+\S+", texto):
            motivos.append("segredo_exposto")
        if re.search(r"https?://|www\.", texto, re.I):
            motivos.append("link")
        letras = [c for c in texto if c.isalpha()]
        if len(letras) >= 10 and sum(c.isupper() for c in letras) / len(letras) > 0.7:
            motivos.append("caixa_alta")
        if texto.count("@") > 3:
            motivos.append("mencoes_excessivas")
        chave = (_norm(m.get("autor", "")), norm)
        if chave in vistos:
            motivos.append("repeticao")
        vistos.add(chave)
        if motivos:
            if "segredo_exposto" in motivos or "palavra_bloqueada" in motivos:
                acao = "ocultar_e_revisar"
            elif "link" in motivos or "repeticao" in motivos:
                acao = "segurar_para_revisao"
            else:
                acao = "alertar"
            moderacao.append({"autor": mascarar(m.get("autor", "anonimo")),
                              "texto": mascarar(texto), "motivos": motivos,
                              "acao": acao})
    return moderacao, len(chat)


def analisar(dados):
    if not isinstance(dados, dict):
        raise ErroLive("entrada precisa ser um objeto JSON")
    roteiro = analisar_roteiro(dados)
    fila, temas, duplicadas = fila_perguntas(dados)
    moderacao, total_chat = triar_chat(dados)
    regras = dados.get("regras") or {}
    modo_lento = _inteiro(regras.get("modo_lento_seg", 0), "regras.modo_lento_seg")
    score, recomendacoes = 100, []
    if roteiro["diferenca_min"] > 0:
        score -= min(30, roteiro["diferenca_min"])
        recomendacoes.append(f"roteiro estoura {roteiro['diferenca_min']} min: "
                             "corte ou alongue a duração planejada")
    elif roteiro["diferenca_min"] < -10:
        score -= 10
        recomendacoes.append("sobra tempo no roteiro: adicione um bloco de perguntas")
    if not roteiro["tem_interacao"]:
        score -= 20
        recomendacoes.append("nenhum bloco de interação (perguntas/chat/enquete)")
    if not fila:
        score -= 10
        recomendacoes.append("fila de perguntas vazia: abra a coleta antes da live")
    if modo_lento == 0 and total_chat >= 20:
        score -= 10
        recomendacoes.append("chat movimentado sem modo lento: considere 5–10 s")
    ocultar = sum(1 for m in moderacao if m["acao"] == "ocultar_e_revisar")
    if ocultar:
        score -= min(20, ocultar * 5)
        recomendacoes.append(f"{ocultar} mensagem(ns) para ocultar e revisar já")
    if not recomendacoes:
        recomendacoes.append("live pronta: roteiro no tempo, fila ordenada e chat triado")
    return {
        "titulo": mascarar(dados.get("titulo", "Live sem título")),
        "simulacao_local": True,
        "roteiro": roteiro,
        "fila_perguntas": fila,
        "perguntas_por_tema": temas,
        "perguntas_duplicadas_removidas": duplicadas,
        "moderacao": moderacao,
        "resumo_chat": {"total": total_chat, "sinalizadas": len(moderacao),
                        "ocultar_e_revisar": ocultar,
                        "modo_lento_seg": modo_lento},
        "prontidao": max(0, score),
        "recomendacoes": recomendacoes,
        "nota": "planejamento e triagem locais; nada foi transmitido ou enviado",
    }


DEMO = {
    "titulo": "Bastidores do projeto — perguntas da comunidade",
    "duracao_min": 60,
    "blocos": [
        {"nome": "Abertura e boas-vindas", "tipo": "abertura", "minutos": 5},
        {"nome": "Novidades da semana", "tipo": "conteudo", "minutos": 20},
        {"nome": "Demonstração ao vivo", "tipo": "conteudo", "minutos": 15},
        {"nome": "Perguntas da comunidade", "tipo": "perguntas", "minutos": 15},
        {"nome": "Encerramento e próximos passos", "tipo": "encerramento", "minutos": 5},
    ],
    "perguntas": [
        {"autor": "lia.dev", "texto": "Como vocês organizam o roteiro?", "tema": "processo", "votos": 42},
        {"autor": "marcos", "texto": "Vai ter gravação depois?", "tema": "acesso", "votos": 35},
        {"autor": "bia", "texto": "Qual ferramenta de moderação usam?", "tema": "processo", "votos": 51},
        {"autor": "rafa", "texto": "Como vocês organizam o roteiro?", "tema": "processo", "votos": 3},
        {"autor": "nina", "texto": "Dá para sugerir tema da próxima?", "tema": "comunidade", "votos": 18},
    ],
    "regras": {"palavras_bloqueadas": ["spamzeiro"], "modo_lento_seg": 5},
    "chat": [
        {"autor": "lia.dev", "texto": "Boa noite, pessoal!"},
        {"autor": "visitante9", "texto": "clica aqui https://exemplo.invalid/ganhe"},
        {"autor": "marcos", "texto": "ADOREI A DEMONSTRAÇÃO DE HOJE"},
        {"autor": "spamzeiro1", "texto": "sou spamzeiro e repito"},
        {"autor": "bia", "texto": "meu token=segredo123 vazou sem querer"},
        {"autor": "visitante9", "texto": "clica aqui https://exemplo.invalid/ganhe"},
        {"autor": "nina", "texto": "Pergunta boa a da Bia!"},
    ],
}


def demo():
    resultado = analisar(DEMO)
    resultado["data_referencia"] = "2026-12-16"
    return resultado


def _esc(texto):
    return (str(texto).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;"))


def grafico_svg():
    d = demo()
    blocos = d["roteiro"]["blocos"]
    cores = {"abertura": "#ff3355", "conteudo": "#ff7a59", "perguntas": "#ffd166",
             "encerramento": "#c9184a"}
    maior = max(b["minutos"] for b in blocos)
    barras, y = [], 108
    for b in blocos:
        largura = int(380 * b["minutos"] / maior)
        barras.append(
            f'<text x="40" y="{y + 15}" font-size="14" fill="#f5f0f0">{_esc(b["nome"])}</text>'
            f'<rect x="300" y="{y}" width="{largura}" height="20" rx="10" '
            f'fill="{cores.get(b["tipo"], "#ff3355")}"/>'
            f'<text x="{310 + largura}" y="{y + 15}" font-size="14" fill="#f5f0f0">'
            f'{b["minutos"]} min</text>')
        y += 38
    altura = y + 46
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="760" height="{altura}" '
        f'viewBox="0 0 760 {altura}" font-family="Arial, sans-serif">\n'
        f'<rect width="760" height="{altura}" fill="#0b0507"/>\n'
        '<circle cx="52" cy="40" r="9" fill="#ff2244"/>\n'
        '<text x="72" y="47" font-size="23" font-weight="bold" fill="#ffffff">'
        'ARA 241 — Lives com a Comunidade</text>\n'
        f'<text x="40" y="78" font-size="15" fill="#ffb3c1">demo local: roteiro de '
        f'{d["roteiro"]["duracao_roteiro_min"]} min · {len(d["fila_perguntas"])} perguntas '
        f'na fila · {d["resumo_chat"]["sinalizadas"]} mensagens sinalizadas · '
        f'prontidão {d["prontidao"]}/100</text>\n'
        + "\n".join(barras) + "\n</svg>\n")
