# HUD discreto

Desenho: https://www.figma.com/design/UeG2Nc7Btr2LmpAsXH54Ny (1920x1080, com o painel Regras do HUD).

Hoje (`AMartHUD::DrawHUD`, MartPlay.cpp): o cupom do canto superior esquerdo tem 400 px de largura e carrega hora, comida, mochila, objetivo, dica, linhas do pedido e "sem troca. sem nota."; os rostos da equipe ficam no canto inferior esquerdo e já somem quando estão bem.

## O que muda

1. **Cupom:** 250 px (era 400). Fica só: hora, comida x/y, "+N na mochila" e uma linha de objetivo. A dica (`Tip`), as linhas do pedido (`Lines`) e "sem troca. sem nota." só saem da impressora com Tab segurado (`bTab`), como a lista completa de estado da equipe.
2. **Equipe:** como hoje, rosto saudável não aparece. Seu rosto 52 px, os outros 40 px (eram 62 e 48). Caído pulsa vermelho, preso tem grades. A palavra ("Chonky  caído  12 s") fica 5 s e some, menos a contagem de quem está caído.
3. **Pilha da lanterna:** 6 gomos ao lado do seu rosto, só quando abaixo de 100%.
4. **Marcadores:** no máximo 1 na tela (o mais perto), fora do cupom e do centro.
5. **Votação do modo streamer:** canto superior direito, caixa pequena "o chat escolheu / APAGÃO em 10 s", só no modo streamer e só nos 10 s antes do evento.
6. **Dica de tecla:** embaixo no centro, some em 4 s (como `HintAt` já faz).
7. **Movimento:** nada pisca rápido; tudo entra e sai em 0,3 s. Tudo multiplicado por `K`, legível em 1280x720.

## Para ver na Unreal

- Cupom menor sem cortar a hora nem a comida em 1280x720 e em ultrawide.
- Tab mostra a dica e o pedido; soltar Tab recolhe.
- Pilha da lanterna some com 100%.
- Só 1 marcador por vez.
