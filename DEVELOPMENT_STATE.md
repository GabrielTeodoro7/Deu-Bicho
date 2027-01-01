# Estado real do desenvolvimento

Atualizado em 31/12/2026. Etapa: protótipo funcional a caminho da vertical slice.
**Último commit no remoto:** `d17ad6f` em `claude/happymart-evacuacao-arte` (PR #27, rascunho). O anterior, `23e08d2`, tem CI verde.
**Compilação na 5.9:** `d17ad6f` registra compilação e o pelo em fios visto num mapa de teste. Falta confirmar se os filmes e as regras de `2b0eea7` e `23e08d2` foram juntos.
**Última medição:** `a4ea489`, autoteste de 150 s, média 70 FPS, mínimo 49 (RTX 3060, 1280x720).
**Próxima ação:** ver o topo de [NEXT_TASKS.md](NEXT_TASKS.md). Pedido por pedido: [PEDIDOS.md](PEDIDOS.md).

"Visto" vem do registro de cada commit e das fotos do jogo.

## 01/01/2027, fim da noite: terror psicologico e voz dos jogadores (ESCRITO, ainda nao compilado nem ouvido)

- `Rules/Parrot.h`: guarda ate 3 pedacos (0,5 a 3 s) de cada tipo: conversa, pedido na jaula, grito. Nao entende palavras, usa o momento e o volume. So com o sim do jogador (Y/U no estacionamento, ultima linha das configuracoes), so na memoria, apagado no fim da noite.
- Coop: o pedaco vai comprimido (24 KB no maximo) pelo servidor para quem esta na partida. Ate 8 por noite. Quem desiste e esquecido em todas as maquinas.
- Sustos 31 a 39: cara na lanterna, voz de quem joga, socorro cortado, guaxinim falso, falsa fuga, corrente viva, terror da jaula, e dois raros (uma noite em 35).
- Fiscal bate de leve no armario de quem se escondeu. Dez segundos de silencio antes de cada susto.
- Manequim em toda noite, olhos no escuro, passos no corredor ao lado, so a mao da lanterna na tela.
- `Voz 0-2` no console toca o que o monstro aprendeu.

Testado fora da engine: Parrot, Scares, HappyMart. Falta: compilar, ouvir, e a voz entre dois computadores.

## 01/01/2027, noite: luz reconstruida (referencia pedida: R.E.P.O.)

Compilado e visto na engine (um computador, piloto jogando):
- `MPC_Loja.Energia`: lampadas, geladeiras, placas, nevoa e o brilho proprio de piso e pecas apagam juntos quando a forca cai (`AMartStage::Supply`). `deu.Energia` e `deu.Lanterna` forcam os estados para comparar.
- 27 lampadas de emergencia a bateria (26 sobre extintores, 1 na jaula), so acendem sem energia.
- Brilho proprio do predio de 4,0 para 0,8 e das pecas de 2,6 para 0,6: fora da poca de luz e preto, mesmo com energia.
- Lanterna alcanca mais longe e fecha de perto. Patas: pulso sem rachadura, manga inteirica. Asfalto sem quadradinhos.

Testado fora da engine: Vigia com facho mais largo, bot congela no maximo 6 s.
Falhando, sem mexer no limite: Buddy (trio demora 627 s, limite 582 s) e Cage (jogador parado fica 34,8 s preso, limite 26 s).
Nao visto: a lampada da jaula, rede entre dois computadores.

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

## Rodada de gameplay (31/12/2026): patas, carrinho, jaula, sustos, luz e cenário
Pedidos em `Docs/BRIEFING_GAMEPLAY_31-12.md` e `Docs/BRIEFING_CARRINHO_MAOS_JAULA_SUSTOS.txt`. Compila na 5.9. Filmado com `Roteiro patas|carro|sustos|jaula` (lê `Saved/<nome>.txt`, uma linha por comando: segundos e comando).

**Visto no jogo:**
- `Rules/Gait.h`: pés presos ao chão, quatro jeitos de andar. `Rules/Paws.h`: dedos um a um, manias, gestos (`Z`), susto com as patas no rosto, em primeira e terceira pessoa.
- `Rules/Trolley.h`: carrinho por força, vazio e cheio, em dupla, rodas que giram, produtos que caem, "Ninguém viu, né?". Barra na altura do queixo (escala .72).
- Terceira pessoa que não atravessa parede (tecla O).
- Luz: lanterna própria não ilumina amigo (canal 2 e `Kin`), patas com luz só delas (canal 1), vidro sem disco branco, mínimo de luz nos corredores. Sem o texto "CORRE!".
- Loja: desgaste e sujeira nos materiais, piso sem espelho, 80% menos papel, oito peças de parede novas, cada setor com a sua cara, menos placas repetidas.
- Sustos 1, 4, 19 a 22 e 26 a 29 rodaram. Captura, arrasto, jaula e resgate por um parceiro.

- Executável empacotado em 31/12: uma cópia sozinha, média de 70 FPS e mínimo de 56 em 1280x720 (conta pelos quadros do log, intervalos de 3 s). Duas cópias em rede no mesmo PC (`40c0e69`): sala, noite, viagem para a noite seguinte e saída sem erro. Desconexão no meio da noite só foi testada fora da engine.

**Só escrito ou testado fora da engine:**
- `Rules/CageTricks.h`: os três truques da jaula (tela e teclas nunca vistas). Capuz e moletom não mudam no modelo.
- Sustos 23 a 25 e 30, conversas entre guaxinins (só duas vistas), física de lata chutada e anti-trava, faro do Fiscal.

**Ainda vermelho (01/01):** `run.sh` para em Buddy. Passaram: bot parado (10 s, limite 12) e vitórias com 1, 2 e 3 bots (123, 114 e 107 de 128, mínimo 102), sem alongar o turno. Faltam duas contas: a equipe de 4 termina em 560 s e o limite é 80% do tempo de um sozinho com a mesma cota (556 s); e "o Guloso traz o dobro por minuto do Medroso" deixou de valer quando todos passaram a buscar só o que falta da cota (o Guloso carrega 8,7 por viagem, o Medroso 3,8). Cage: jogador parado 34 s (limite 26, escrito em 23/12 para a loja pequena; em 25/12 dava 46 s nesta loja). `Prototypes/Doca/check.sh` e `mutations.py` seguem quebrados. Mudar limite ou tirar checagem espera o Gabriel.

**Não feito do briefing:** patinete, espiar com Q e E, arremesso com parábola, fila de carrinhos, catapulta da carona, pedra-papel-tesoura, toca-aqui, os três sustos grandes, garrafa que quebra.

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
