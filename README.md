# ARA 241 — Lives com a Comunidade

![Demonstração do ARA 241](assets/demo.gif)

<img src="assets/logo.svg" width="96" alt="Logo: palco de live com botão LIVE vermelho">

**Transmissões interativas bem moderadas — o ensaio completo da live antes de apertar o botão.**

O ARA 241 prepara a sua live localmente: confere o roteiro contra a
duração planejada (com início/fim de cada bloco), ordena a fila de
perguntas da comunidade por votos agrupando temas e removendo
duplicadas, e tria o chat com regras de moderação determinísticas
(palavra bloqueada, link, caixa alta, menções excessivas, repetição e
segredo exposto). No fim, um índice de prontidão de 0 a 100 com
recomendações. É Python só com biblioteca padrão, sem dependências.

> **Ressalva honesta:** a triagem é uma ajuda de organização, não um
> moderador automático infalível — ela sinaliza para revisão humana e
> não apaga, bane nem transmite nada. Decisões de moderação continuam
> sendo de pessoas.

## O que ele faz

- **Roteiro no tempo** — blocos com minutos, início/fim cumulativos,
  minutos por tipo e diferença para a duração planejada.
- **Fila de perguntas** — ordenada por votos, com temas contados e
  perguntas repetidas removidas.
- **Mesa de moderação** — cada mensagem sinalizada ganha motivos e uma
  ação sugerida: `ocultar_e_revisar`, `segurar_para_revisao` ou `alertar`.
- **Segredos mascarados** — `token=••••`, `Bearer ••••`, e-mails e
  números longos nunca aparecem por inteiro em saída, UI ou log.
- **Prontidão** — penaliza estouro de roteiro, falta de bloco de
  interação, fila vazia, chat movimentado sem modo lento e mensagens
  para ocultar.

## Formato de entrada (JSON)

```json
{
  "titulo": "Oficina aberta",
  "duracao_min": 45,
  "blocos": [{"nome": "Boas-vindas", "tipo": "abertura", "minutos": 5}],
  "perguntas": [{"autor": "gabi", "texto": "Qual papel?", "tema": "materiais", "votos": 12}],
  "regras": {"palavras_bloqueadas": ["golpe"], "modo_lento_seg": 3},
  "chat": [{"autor": "gabi", "texto": "Cheguei!"}]
}
```

Veja o arquivo completo em `exemplo/live-exemplo.json`.

## Demonstração (valores conferidos)

```console
$ ./bin/ara241 demo
```

A demo embutida (simulação local, data de referência 2026-12-16) é a
live "Bastidores do projeto": roteiro de **60 min** para 60 min
planejados (diferença 0), **4 perguntas** na fila (1 duplicada
removida; topo: "Qual ferramenta de moderação usam?", 51 votos),
**5 de 7 mensagens** do chat sinalizadas (2 para ocultar e revisar) e
**prontidão 90/100**.

![Interface: estúdio preto com neon vermelho](assets/print.png)

![Gráfico do roteiro da demo](assets/grafico.svg)

## Como rodar

Pré-requisito: Python 3.10+. Sem dependências externas.

```bash
./bin/ara241 demo                              # ensaio offline
./bin/ara241 analisar exemplo/live-exemplo.json
./bin/ara241 grafico                           # regenera assets/grafico.svg
./bin/ara241 serve                             # http://127.0.0.1:2410
./bin/ara241 --version
```

## Interface web

`./bin/ara241 serve` sobe o estúdio preto com neon vermelho em
**http://127.0.0.1:2410** (somente localhost): palco com o título da
live e pílula "AO VIVO · LOCAL", prontidão em número grande, roteiro
em linha do tempo com barras, fila de perguntas com votos e mesa de
moderação — mais um formulário para colar o JSON da sua live.

API JSON local:

| Rota | O que devolve |
|---|---|
| `GET /api/health` | `{"ok":true,"agente":"ara241","porta":2410}` |
| `GET /api/demo` | o ensaio da demo (simulação local) |
| `POST /api/analisar` | corpo JSON da live → roteiro, fila, moderação e prontidão |

## Testes

```bash
make test    # unittest: núcleo, moderação, máscaras, gráfico, servidor
make check   # testes + grafico byte a byte + demo + exemplo
```

## Privacidade

Local e privado por construção: o JSON é lido do seu disco, a
interface escuta só em `127.0.0.1`, segredos são mascarados antes de
qualquer saída e não há transmissão, envio, contas nem telemetria.

## Licença

MIT — Copyright (c) 2026 allyxzs. Veja [LICENSE](LICENSE).
