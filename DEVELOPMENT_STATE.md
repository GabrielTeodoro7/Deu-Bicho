# Estado real do desenvolvimento

Atualizado em 24/12/2026. Etapa: protótipo funcional a caminho da vertical slice.
**Último commit no remoto:** `d17ad6f` em `claude/happymart-evacuacao-arte` (PR #27, rascunho). O anterior, `23e08d2`, tem CI verde.
**Compilação na 5.9:** `d17ad6f` registra compilação e o pelo em fios visto num mapa de teste. Falta confirmar se os filmes e as regras de `2b0eea7` e `23e08d2` foram juntos.
**Última medição:** `a4ea489`, autoteste de 150 s, média 70 FPS, mínimo 49 (RTX 3060, 1280x720).
**Próxima ação:** ver o topo de [NEXT_TASKS.md](NEXT_TASKS.md). Pedido por pedido: [PEDIDOS.md](PEDIDOS.md).

"Visto" vem do registro de cada commit e das fotos do jogo.

## Lanterna em primeira pessoa e abertura sem monstro (31/12/2026)
Visto no editor da 5.9, sozinho, com filme:
- `5de9e53` compila; `mapa.py` precisa de `Modelos/Oco.glb` e `OcoFiguras_*.png` (`python3 Art/guaxinim/oco.py Oco.glb`), que faltavam no PC.
- Filme de abertura do começo ao fim com legenda (`Cinema 8`); captura com rosto, arrasto e jaula; primeira aparição do Fiscal 120 s depois de as portas travarem.
- O Fiscal dormia na loja **visível** durante a abertura. Agora `View.bAlone` esconde ele e zera o medo.
- Mão nova com a lanterna (`Art/guaxinim/mao.py`), física em `Rules/Grip.h` (`GripHarness`), luz saindo da lente, reflexo na mão, poeira no facho. Vistos: andar, correr, agachar, pular, vidro, prateleira, apagar, acender, golpe e prisão.
- Executável de `aca1e45`: duas cópias em rede no mesmo PC, a mão e o facho nos dois lados, uma viagem de noite, sem queda; sozinho, cerca de 66 FPS de média em 1280x720 (conta feita pelos quadros do log; o mínimo não foi medido).
- Ajuste ao vivo: `deu.MaoX`, `deu.MaoY`, `deu.MaoZ`, `deu.Reflexo`, `deu.Facho`.

Não visto: falhas da lanterna (só na `GripHarness`), esconderijo, puxar o amigo da corrente, os outros três guaxinins em primeira pessoa. A pata esquerda ainda é a antiga.
Falhas antigas de `run.sh`, também em `e975ed8`: Buddy, Events, HappyMart, Mannequin, Cage, NoiseEvents, Rehearsal.

## Patas vivas (31/12/2026): escrito e testado fora da engine, falta compilar e ver
- `Rules/Paws.h` diz a cada quadro posição, giro e cada dedo das duas patas; `PawsHarness` mede. Andando, o pulso esquerdo mexe 2,7 x 3,3 cm e 11 a 15 graus; o punho da lanterna, 4,1 x 3,6 cm (era 2,6 x 1,8).
- Atraso na virada, arrancada, freada, pouso, parede, prateleira, quina, pegada por objeto, cinco manias depois de 4 s parado, susto com as patas no rosto, unha roída, cinco gestos (`Z` e 1 a 5).
- Para filmar: `deu.Mania 1-5`, `deu.Gesto 1-5`, `deu.Tapa 1`, `deu.Medo 1` (agora vale também em primeira pessoa).
- Não feito: grampo do Sneaky e curativo do Sparky como objeto (só o movimento), gestos no controle, lata que cai ao roçar, pedra-papel-tesoura, toca-aqui.

## Funciona e foi visto na engine
- Andar, correr, agachar, pular; primeira pessoa com lanterna; terceira pessoa na captura; armários e esconderijos.
- Comida na prateleira e na mochila, peso, arremesso, fita, gerador, fusível, porta de serviço, doca, relógio da noite.
- Carrinho com física: empurrar, entrar, dar impulso.
- O Fiscal: vê, ouve, avisa, dá o bote, arrasta, aprende esconderijos, corta a luz.
- O Manequim, o Açougueiro, a Promotora e o Pendurado (desce, sacode).
- Resgate, carregar, kit, debater-se, abrir a jaula, inclusive com o Fiscal ocupado longe.
- Sala do Fiscal, jaula única, corrente no arrasto, luz ligada e desligada.
- Parceiros da máquina (0 a 3) com personalidade e as ordens 1 a 6 e 0.
- Câmara fria e memória do mercado.
- Título em 3D (versão antiga) com os quatro guaxinins, escolha de personagem e pausa com ajustes.
- Família na toca, escritório do Dom, dívida e mesa que divide a comida, como cenas e telas.
- Duas cópias do executável no mesmo PC, em `a4ea489`: o convidado andou, entregou, foi pego e arrastado; a noite seguinte abriu para os dois.

## Compilado, não visto
- Quatro modos na partida, estacionamento com van e prontidão, trecho andável da toca, conquistas.
- 14 sustos, 10 eventos da noite (um deles, o falso amigo), relatório do desastre, HUD em cupom.
- Controle, menos clarões, legenda em três tamanhos.

## Testado fora da engine, sem confirmação dentro dela
- Filmes do episódio 1 na versão atual: abertura, entrada, fuga, volta e gancho do Dom.
- Últimas ligações da luz no rosto, varrida, provocação na jaula e multa (`2b0eea7`).
- Conversas, pistas, escolhas e finais: só um final foi visto.
- Lanterna espantando o Pendurado no instante certo.

## Escrito, nunca testado de verdade
- Voz por proximidade (sai da boca, abafa atrás de parede, gritar chama o Fiscal).
- Volta do mesmo jogador à sala e entrada atrasada no lugar de um parceiro.
- Sala entre máquinas diferentes; três e quatro humanos.

## Parcial
- **Espectador:** vê o primeiro amigo ainda em jogo. Não escolhe quem ver.
- **Câmeras de segurança:** detectam e podem ser desligadas. Ninguém assiste às imagens.
- **Acessibilidade:** falta trocar teclas, volumes separados, legenda de sons e daltonismo.
- **Campanha:** oito capítulos em texto, escolhas e dívida; um só lugar.
- **Tropeço:** existe nos carrinhos com o Fiscal. O jogador não tropeça.
- **Bots:** fazem quase tudo, mas não usam o carrinho.

## Falta
Lugares próprios dos capítulos 2 a 7, equipamento com economia, física por produto, Bolo da Volta, prateleira que tomba, replay, o Imitador como criatura, seleção de capítulo, personalização, créditos.

## Em edição agora, sem commit nem compilação
- **Rosto e corpo:** `MartFace.h` passa no `FaceHarness`; a ligação em `UMartAnim` e os ossos nos modelos estão em andamento.
- **Fiscal:** modelo e clipes.
- **Pelo em fios:** já com commit, só no mapa de teste, na Sneaky antiga. Falta ligar ao jogo e medir FPS.
- **Queda de conexão:** depois de 15 s o Fiscal leva o guaxinim para a jaula, e quem volta é solto pelos amigos.
- **Menu:** cena `MENU` e ciclo de 20 s (`menu_clipes.py`).
- **Falas:** 143 do conjunto V9 em `Voices.h`. Serão trocadas pelas vozes novas que o autor pediu.
- Testes em 24/12 com os arquivos em edição: `Face`, `Lobby`, `Cinema`, `Disaster` e `Scares` passam. `HeistSession` falhou no meio da edição e passou depois. A bateria inteira ainda não terminou limpa com os arquivos de hoje: rodar de novo antes do commit.
