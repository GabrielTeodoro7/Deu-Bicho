# Comandos do DEU BICHO!

Tirado do código em 24/12/2026. A mesma lista aparece no jogo: **Esc, Comandos** (`GBinds`, `MartPlay.cpp`).
Os botões do controle viram teclas em `AMartController::InputKey`; as dicas mudam sozinhas com o último aparelho tocado (`Key`, `bPad`).
**Estado de tudo abaixo: escrito e revisado por leitura. Nada foi compilado nem testado no PC nesta rodada.**

## Durante o turno (`AMartController::PlayerTick`)
| Ação | Teclado e mouse | Controle | Quando vale | Modo | Dica na tela |
|---|---|---|---|---|---|
| Andar | W A S D | analógico esq. | de pé ou caído | segurar | não |
| Olhar | mouse | analógico dir. | sempre | mover | não |
| Correr | Shift | L3 | de pé, sem estar cansado nem com peso | segurar | não |
| Agachar | C ou Ctrl | B | no chão | segurar | não |
| Pular | Espaço | A | de pé | tocar | não |
| Usar | E | X | comida, kit, fusível, fita, energia, armário, amostra, saída, cartão, painel, chave | tocar | a ação do lugar |
| Agarrar a escada | E | X | na célula de uma escada | tocar | subir / descer |
| Subir e descer | W / S | analógico esq. | agarrado | segurar | sim |
| Soltar a escada | Espaço | A | agarrado; cai para o andar de baixo | tocar | sim |
| Lanterna | F | Y | sem amigo caído ou preso ao lado | tocar | no escuro, apagada |
| Levantar amigo | F | Y | amigo caído na mesma célula, sem ninguém cuidando | tocar e ficar perto | sim |
| Abrir a jaula | F | Y | ao lado dela; com o cartão é mais rápido | tocar e ficar perto | sim |
| Fechar o facho | botão direito | LT | lanterna acesa | segurar | não |
| Arremessar | botão esquerdo | RT | de pé, com arremessos | tocar | não |
| Usar o kit | X | X | caído, com kit | tocar | sim |
| Debater-se | X | X | arrastado | tocar várias vezes | DEBATA-SE |
| Forçar ou sacudir a jaula | X | X | preso | tocar várias vezes | sim |
| Puxar de volta | E | X | a 2,3 m de um amigo na corrente do Fiscal, nos primeiros 8 s; faz barulho | tocar várias vezes | sim, com os segundos |
| Espernear | X | X | nos dentes do Carrinho | tocar várias vezes | sim |
| Gritar por ajuda | H | R3 | sempre | tocar | caído sem kit |
| Largar | Q | LB | com amigo ou comida | tocar | não |
| Carregar amigo | G | direcional cima | amigo caído na mesma célula | tocar | sim |
| Achados e Perdidos | V | direcional baixo | no balcão, com fusível e luz | tocar | sim |
| Empurrar ou soltar carrinho | R | RB | perto dele | tocar | sim |
| Entrar ou sair do carrinho | T | direcional esq. | perto dele | tocar | sim |
| Impulso no carrinho | W | analógico para cima | dentro dele | tocar | sim |
| Fuga de emergência | B | VOLTAR + cima | na saída, com a fita, a cota e sem luz | tocar | sim |
| Ordens aos parceiros | 0 a 6 | direcional dir. (VOLTAR volta; VOLTAR + esq. = livres) | com parceiros da máquina | tocar | em ver tudo |
| Gestos com a pata | Z, depois 1 joinha, 2 aponta, 3 acena, 4 psiu, 5 conta 3-2-1 | ainda não | de pé, sem carrinho nem escada; qualquer outra ação fecha | tocar | rodinha no canto |
| Ver tudo | Tab | VOLTAR | sempre | segurar | no começo |
| Microfone | N | VOLTAR + baixo | sempre | tocar | não |
| Pausa | Esc ou P | MENU | sempre | tocar | não |
| Brilho | pela pausa | pela pausa | sempre | tocar | não |
| Sensibilidade / visão / câmera calma | [ ] / - = / M | pela pausa | sempre | tocar | não |

O X tem uma ação por estado: caído usa o kit, arrastado debate-se, preso força. Fora disso não faz nada. As dicas saem de `AMartController::Offer`, que também decide o que o E faz.

## Menus
| Lugar | Teclado e mouse | Controle | No código |
|---|---|---|---|
| Título | W S ou setas, A D muda, Enter ou clique, Esc volta | direcional ou analógico, A, B volta | `Choose` |
| Título, atalhos | 1 a 4 guaxinim, H cria sala, J entra em sala | pela lista | `Choose` |
| Endereço da sala | números, ponto, Apagar, Enter, Esc | **não dá: precisa de teclado** | `Dial` |
| Pausa e configurações | W S, A D, Enter, Esc ou C | direcional, A, B | `Menu` |
| Filme e abertura | segurar Enter, Esc ou Espaço | segurar A | `Watching` |
| Cena de história | Espaço, E ou clique; Enter pula | A ou X | `PlayScene` |
| Toca | W A S D, mouse, E | analógicos, X ou A | `Home` |
| Relatório | R, Enter, Espaço ou clique | RB ou A | `PlayerTick` |
| Mesa: dividir | A D, Enter ou R | direcional, RB | `Table` |
| Mesa: escolher | 1 a 9, L entrega lata | direcional e X | `Table` |

## Estacionamento (antes da noite)
É o começo do turno, no mesmo mapa. Andar, pular, lanterna (F), carrinho (R e T) e pausa como na tabela de cima; 5 a 0 gestos (direcional esquerdo sorteia um). Não há tecla de pronto: a porta do meio abre três segundos depois de todos chegarem perto dela. Usar, pegar e arremessar ficam desligados até a noite começar.

## Consertado nesta rodada
- V e o direcional trocavam para a câmera de fora. Não existe mais essa tecla.
- X fora de hora mandava pedido ao servidor; F e G já ignoravam quem está sendo atendido.
- No controle não dava para ficar pronto no estacionamento, trocar de roupa, dar impulso no carrinho nem escolher na mesa.
- A dica ficava na tela para sempre a 28%. Agora some em 4 s e volta quando muda.

## Console, só para teste
`Planta` (só no título: voa pela loja vazia; WASD, Q E, Shift, 1 2 3 andar, Esc), `Noite N`, `Ir X Y` (linha + 44 por andar), `Olhar`, `Evento N`, `Susto N`, `Isca`, `Filmar`, `Prova Nome`, `Cinema N` (8 é a abertura em vídeo; 6 e 7, a versão com os modelos), `Cena N`, `Mesa N`, `Piloto`, `Presagio N`, `Bicho 1-6` (um dos monstros novos entra na sua frente e passa por cada estado, 4 s cada), `gamma N`.
