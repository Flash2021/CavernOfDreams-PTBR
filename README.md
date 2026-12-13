# Cavern of Dreams — Tradução PT-BR

**Tradução PT-BR: Flash21** · versão 1.0 · para a versão Steam do jogo

## Baixar

👉 **[Baixe o instalador na página de Releases](https://github.com/Flash2021/CavernOfDreams-PTBR/releases/latest)** (`CavernOfDreams_Traducao_PTBR_v1.0.exe`).

1. Feche o jogo.
2. Execute o instalador. Ele encontra o jogo sozinho (ou selecione o executável na pasta do jogo).
3. Abra o jogo pela Steam.

Se a Steam restaurar os arquivos do jogo, é só executar o instalador de novo. Para remover, desinstale pelo Windows (Configurações > Aplicativos). Mais detalhes no [LEIAME](instalador/LEIAME.txt).

## Sobre a tradução

Tradução completa para português do Brasil.

- Todos os diálogos, placas, dicas, enciclopédia, nomes de personagens e mundos
- Menus (principal, pausa, opções, controles) e créditos
- Letras acentuadas adicionadas à fonte do menu principal

Cada personagem ganhou um jeito próprio de falar (veja `docs/personagens.md`).

## Apoie o tradutor

A tradução é **gratuita**. Se ela te ajudou e você quiser apoiar o trabalho (totalmente opcional):

**LivePix: https://livepix.gg/flash21**

<img src="apoio_livepix.png" alt="QR code do LivePix de Flash21" width="220">

## O que tem neste repositório

| Pasta | Conteúdo |
|---|---|
| `traducao/` | `en/` (texto original) e `pt/` (tradução: tabelas `*_en.tsv` e textos fixos de cena `_cenas.tsv`) |
| `docs/` | Vozes e sotaques dos personagens |
| `ferramentas/` | Scripts Python (extração, build das tabelas e cenas, fonte com acentos, imagens do instalador) |
| `instalador/` | Script do Inno Setup, LEIAME e imagens |

Os arquivos `.tsv` são texto puro (UTF-8): uma linha por texto, `\n` marca quebra de linha.
Encontrou um erro? Abra uma *issue* dizendo onde aparece e como está.

## Como gerar a tradução a partir do código

Requer Python 3.12 e o jogo instalado.

1. `python ferramentas/build.py` e `python ferramentas/build_cenas.py` — geram os arquivos traduzidos.
2. `python ferramentas/build_fonte.py` — fonte do título com acentos (Pillow, numpy, scipy).
3. `python ferramentas/build_instalador.py` e compile `instalador/CavernOfDreams_PTBR.iss` no Inno Setup 6.

## Aviso

Tradução feita por fãs, gratuita e sem vínculo com as empresas detentoras do jogo.
Os direitos do jogo, dos textos originais e das imagens originais pertencem a Bynine Studio.
Este repositório não contém o jogo: é preciso ter a versão Steam original.
