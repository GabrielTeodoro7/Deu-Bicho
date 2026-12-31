# Próximas tarefas

Em ordem. Pedidos do autor, provas e conflitos: [PEDIDOS.md](PEDIDOS.md). Cada item só fecha com: testes fora da engine passando, compilação, visto na engine (foto ou filme), commit no remoto, CI verde e `DEVELOPMENT_STATE.md` atualizado.

## Até a demonstração jogável
### 0. Fechar a rodada de 31/12
- [ ] Decidir com o Gabriel: turno curto demais para 2 e 3 bots (a cota fica pronta e o tempo acaba) e se sozinho a corrente deve existir.
- [ ] Buddy e Cage verdes; refazer ou apagar `Prototypes/Doca/check.sh` e `mutations.py`.
- [ ] Ver na engine: os três truques da jaula com teclas e HUD, sustos 23 a 25 e 30, conversas, lata chutada, anti-trava.
- [ ] Carrinho: patinete, espiar com Q e E, arremesso com parábola, fila de carrinhos, catapulta da carona, som do tênis.
- [ ] Sustos grandes: carrinho-monstro, freezer, fila de carrinhos na rampa.
- [ ] Capuz e moletom visíveis depois da fuga; punho direito com ossos em vez da malha parada.

### 1. Base compilada (`compilacao`, com a sessão principal)
- [ ] Rodada de 24/12 integrada; `run.sh` inteiro passa.
- [ ] `Result: Succeeded` na 5.9 com tudo de `2b0eea7` em diante na cópia do PC.
- [ ] `py mapa.py`, Play, `Noite 1`, log sem erro.

### 2. Rosto e corpo dos quatro (`arte`, `engine`)
- [ ] Ossos novos nos quatro GLB; os 54 clipes continuam valendo.
- [ ] Sem olho saltado, sem pelo espetado no rosto, sem mão rígida. Foto ao lado de `02_Equipe`; FPS medido com o pelo em fios nos quatro.
- [ ] Piscar, olhar, sobrancelha, orelha e cauda vistos no jogo; sem o osso, nada quebra.

### 3. O Fiscal (`arte`, `engine`)
- [ ] Rosto assusta de perto e muda conforme o que ele faz.
- [ ] Filme do golpe à jaula: mão presa ao braço, corrente que não estica, curva e porta.

### 4. Menu de 20 s (`cenario`, `engine`)
- [ ] Lista à esquerda, com criar e entrar em sala dentro de Jogar com amigos. Sem campanha salva, destacar Nova campanha.
- [ ] Ciclo inteiro filmado, sem emenda visível, 16:9 e ultrawide; legível em 1280x720; FPS medido.
- [ ] Teclado, mouse e controle. Câmera calma reduz o movimento.

### 5. Vozes novas (`narrativa-som`, geração só com a sessão principal)
- [ ] Uma voz fixa por personagem. Cena de 30 s com os quatro, ouvida e aprovada pelo autor **antes** da troca.
- [ ] Nenhuma palavra cortada; duração real em `Voices.h`; `CinemaHarness` passa.
- [ ] As 16 falas do estacionamento sem gravação.

### 6. Episódio 1 inteiro (`narrativa-som`, `engine`)
- [ ] Os cinco filmes vistos até o fim, com pular e rever, sozinho e com bots.
- [ ] Estacionamento jogado: van, carrinhos, prontidão, primeiro sinal do Fiscal.
- [ ] Legenda na cor do personagem: Chonky amarelo, Sneaky verde (`Ink4` está trocado).

### 7. Noite 1 provada (`regras`, `engine`)
- [ ] Luz no rosto cega; nas costas, no braço ou pela parede, não.
- [ ] Fiscal volta à jaula; resgate por pessoa e por bot.
- [ ] Um filme por monstro com aviso, ataque e fuga, inclusive o Pendurado com a lanterna.
- [ ] `Susto 1-14` e `Evento 1-10` vistos.
- [ ] Equipe ganha mais que quem vai sozinho, também no Difícil e na Black Friday.

### 8. Rede (`engine`, `compilacao`)
- [ ] `testar_rede.py` com o código atual, do estacionamento à noite seguinte.
- [ ] Cair e voltar com o mesmo guaxinim e mochila; decidir entre bot assumir (pedido do autor) e a regra em edição, que leva para a jaula em 15 s.
- [ ] Dois PCs, voz ligada (precisa do Gabriel e de um amigo).

### 9. Conforto e cupom (`engine`)
- [ ] Volumes de música, efeitos, falas e voz; trocar teclas; legenda de sons com direção.
- [ ] Espectador escolhe quem ver.
- [ ] Relatório vira cupom do HappyMart e salva um PNG no PC, só quando a pessoa pedir.

### 10. Demonstração (`compilacao`, `revisor`)
- [ ] Executável de 10 a 15 minutos; média, mínimo e 1% low em 1080p.
- [ ] Licença de cada som, voz e fonte anotada.
- [ ] Alguém de fora joga sem ajuda.

## Logo depois, nesta ordem
Física de quatro produtos (ovo, óleo, lata, refrigerante); Bolo da Volta; acidentes com carrinho e o jogador que tropeça; o Imitador como criatura; replay das câmeras e sala de monitores; toca maior, com costura, fotos e oficina.
**Só então** o Mercadinho da Esquina com o Cliente das 23h, e um mapa por vez.

## Já existe, não refazer
Pular, ordens aos bots (1 a 6, 0), sala para 4, entrada atrasada, controle, legenda em três tamanhos, menos clarões, quatro modos, Sala do Fiscal, corrente, relatório com conquistas, trecho andável da toca, rever filmes na pausa.

## Precisa do Gabriel
- Dizer se Pesadelo é um modo novo ou o Difícil com outro nome.
- Ouvir e aprovar a cena de 30 s das vozes; autorizar qualquer gasto de créditos.
- Jogar uma noite e dizer onde ficou difícil, chato ou sem medo.
- Testar a sala com um amigo em outro PC.
- Decidir a ordem de união das PRs empilhadas até `main`.
