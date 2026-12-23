# Próximas tarefas

Em ordem. Cada item só fecha com: testes fora da engine passando, compilação, visto na engine (foto ou filme), commit no remoto, CI verde e `DEVELOPMENT_STATE.md` atualizado.

## Ciclo atual
### 1. Sala do Fiscal
Cômodo fechado atrás do açougue, células (0,0) a (1,1). Entradas: pelo corredor em (1,1)|(2,1) e pela parede fria em (0,1)|(0,2).
- [ ] Uma jaula só, dentro da sala. Nada no canto (16,0).
- [ ] Rota, visão e corpos não atravessam as duas paredes finas; monstros e bots entram e saem pelas portas.
- [ ] O Fiscal arrasta alguém até a jaula sem travar; um amigo e um bot conseguem resgatar.
- [ ] Taxa de vitória da simulação perto da anterior; se mudar, explicar.
- [ ] Parede que se vê = parede que barra. Mesa, crachás, luz vermelha, placa, teto baixo que caiba o Fiscal.

### 2. Menu do título
Cena 3D do jogo como a arte do autor: noite, asfalto molhado, mercado com letreiro vermelho, vulto do Fiscal no vidro, quatro guaxinins escondidos.
- [ ] Logo no alto, GATEON GAMES à esquerda, faixa de ícones: jogar, parceiros, criar sala, entrar, ajustes, sair.
- [ ] Funciona com mouse e teclado. Digitar endereço, avisos e lista da sala continuam funcionando.
- [ ] Personagens se mexem. FPS do título medido.

## Depois
### 3. Toca jogável
Depois do resultado, o grupo vai andando para a toca (sala fechada de 350 x 560 cm, colisão no C++).
- [ ] Todos entram, inclusive quem foi pego. O anfitrião leva a sala junto.
- [ ] Mesa que divide a comida; despensa que mostra o que sobrou.
- [ ] Quadro da dívida que começa como cobrança e vira investigação com as pistas e escolhas.
- [ ] Falar com a família. Rever fita e pistas.
- [ ] Costura da Dona Filó, paga com comida da despensa: meias de lã (correr soa como andar, 8), mochila reforçada (metade do peso, 6), cachecol (frio na metade da velocidade, 4), bolso de parafusos (+2 arremessos, 3). Salvo à parte e aplicado pelo servidor.
- [ ] A porta abre a noite seguinte. Sair do jogo aqui não perde nada.

### 4. Conforto e acessibilidade
- [ ] Controle (gamepad) em toda a partida e nos menus.
- [ ] Trocar teclas; tamanho da legenda; legenda de sons importantes com direção; reduzir clarões e tremor.

### 5. Espectador que escolhe
- [ ] Trocar de amigo com A e D, ver o nome, voltar sozinho quando for resgatado ou o amigo cair.

### 6. O jogador tropeça e se desequilibra
- [ ] Correr no molhado, no gelo ou contra caixa e carrinho derruba com animação própria, faz barulho e pode soltar o que está na mão.
- [ ] Previsível: o jogador entende por que caiu. Não acontece parado nem agachado. Os bots seguem a mesma regra.

### 7. Sala de monitores
- [ ] Usar a segurança mostra as câmeras do mercado; quem olha fica vulnerável; avisar os amigos é útil.

### 8. Reconexão provada
- [ ] Cair e voltar com o mesmo guaxinim, mochila e estado, em duas cópias. Decidir quem controla o guaxinim nesse intervalo.
- [ ] Repetir entre duas máquinas (precisa do Gabriel e de um amigo).

### 9. Capítulo 2: Mercadinho da Esquina
Primeiro lugar novo. Só entra com mecânica e criatura próprias (HISTORIA.md): achar o item certo da lista e o Cliente das 23h.
- [ ] Regras com suíte própria, mapa, criatura com aviso e fuga, som, e a campanha leva para lá.
- [ ] Capítulos 3 a 7 depois, um de cada vez, com o mesmo critério.

## Fila
Bots usando carrinho; prateleira que tomba; replay da noite; van na doca; dificuldade; efeitos por comida; seleção de capítulo; créditos.

## Já existe, não refazer
Pular (Espaço), ordens aos bots (1 a 6, 0), legendas das cenas, sala para 4, entrada atrasada, voz por proximidade no código.

## Precisa do Gabriel
- Jogar uma noite e dizer onde ficou difícil, chato ou sem medo; ouvir os sons.
- Testar a sala com um amigo em outro PC.
- Decidir a ordem de união das PRs empilhadas até `main`.
