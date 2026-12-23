# Estado real do desenvolvimento

Atualizado em 23/12/2026. Etapa: protótipo funcional a caminho da vertical slice.
**Último commit validado:** `a4ea489` em `claude/happymart-evacuacao-arte` (PR #27, rascunho). Compilado na UE 5.9, empacotado, CI verde.
**Executável desse commit:** autoteste de 150 s sem erros, média 70 FPS, mínimo 49 (RTX 3060, 1280x720).
**Próxima ação:** ver o topo de [NEXT_TASKS.md](NEXT_TASKS.md).

## Funciona e foi visto na engine
- Andar, correr, agachar, pular; primeira pessoa com lanterna; terceira pessoa na captura; armários e esconderijos.
- Comida na prateleira e na mochila, peso, arremesso, fita, gerador, fusível, porta de serviço, doca, relógio da noite.
- Carrinho com física: empurrar, entrar, dar impulso.
- O Fiscal: vê, ouve, avisa, dá o bote, arrasta, aprende esconderijos, corta a luz.
- O Manequim, o Açougueiro, a Promotora e o Pendurado (desce, sacode).
- Resgate, carregar, kit, debater-se, abrir a jaula, inclusive com o Fiscal ocupado longe.
- Parceiros da máquina (0 a 3) com personalidade e as ordens 1 a 6 e 0.
- Câmara fria: cortina, dentes batendo, ferida de frio, bafo.
- Memória do mercado: sangue, placa, carrinhos e marcas na noite seguinte.
- Título, pausa com volume, sensibilidade, campo de visão, câmera calma e gráficos; legendas das cenas e falas dos parceiros.
- Família na toca, escritório do Dom, dívida e mesa que divide a comida, como cenas e telas.
- Duas cópias do executável no mesmo PC: o convidado andou, entregou, foi pego e arrastado; a noite seguinte abriu para os dois.

## Escrito e testado fora da engine, sem confirmação dentro dela
- Quatro finais: só um foi visto na engine.
- Conversas, pistas e escolhas da campanha inteira.
- Volta do mesmo jogador à sala (`Rejoin`) e entrada atrasada no lugar de um parceiro.
- Lanterna espantando o Pendurado no instante certo.

## Escrito, nunca testado de verdade
- Voz por proximidade (sai da boca, perde força com a distância, gritar chama o Fiscal).
- Sala entre máquinas diferentes; três e quatro humanos.

## Parcial
- **Espectador:** quem morre ou escapa vê automaticamente o primeiro amigo ainda em jogo. Não escolhe quem ver.
- **Câmeras de segurança:** detectam e podem ser desligadas. Ninguém assiste às imagens.
- **Acessibilidade:** legendas das cenas, câmera calma, sensibilidade, campo de visão. Falta controle, trocar teclas, tamanho da legenda, legenda de sons, reduzir clarões.
- **Campanha:** oito capítulos em texto, escolhas e dívida; um só lugar.
- **Toca:** cenário das cenas, sem andar nela.
- **Tropeço:** existe nos carrinhos com o Fiscal. O jogador não tropeça.
- **Bots:** fazem quase tudo, mas não usam o carrinho.

## Falta
Lugares próprios dos capítulos 2 a 7, equipamento com economia, prateleira que tomba, replay da fita, dificuldade, seleção de capítulo, créditos, controle.

## Em andamento agora, sem commit nem compilação
- **Sala do Fiscal:** paredes entre células e jaula única nas regras. A bateria parou em `PromoterHarness` (linha 84) na execução de 23/12 às 10:40, com essa mudança.
- **Menu novo:** só o logo extraído da arte do autor; a cena ainda não existe.
