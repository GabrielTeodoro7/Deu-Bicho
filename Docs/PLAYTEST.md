# Playtest do DEU BICHO!: roteiro e perguntas

## Resumo

Um roteiro de uns 90 minutos para você jogar com amigos no sábado 09/01: duas noites completas, uma em cada dificuldade, com pontos marcados para observar e as perguntas da crítica honesta logo depois. Tudo vem do estado do jogo em 31/12 (DEVELOPMENT\_STATE.md, commit 9e32214) e da lista de bugs de 01/01 (Docs/BUGS.md). Nenhum código do jogo mudou.

## Antes de chamar os amigos

- **Online:** o jogo ainda usa o subsistema Null, então só conecta em rede local ou por IP. Se o EOS não estiver ligado até lá, os amigos precisam estar na mesma rede, ou você abre a porta do roteador e passa o IP. Três e quatro humanos nunca foram testados; duas cópias no mesmo PC funcionaram em 31/12.
- **Versão:** gerar o executável empacotado na branch claude/happymart-evacuacao-arte (o PR #28 já foi juntado nela em 31/12) e anotar o commit aqui. O que entrou depois disso, como o teste da fuga, o HUD e esta lista, ainda está só na branch claude/cronograma-cap1.
- **Gravação:** gravar a tela de cada um (OBS) e o áudio da chamada, se tiver. As falas dos amigos valem mais que as notas.
- **Desempenho:** deixar o contador de FPS ligado na sua RTX 3060. Em 31/12 deu 70 de média e 56 de mínimo em 1280x720, com uma cópia só.
- **Regra do playtest:** você não explica nada durante a partida. Só ajuda se alguém travar mais de 2 minutos sem saber o que fazer, e anota que precisou ajudar.

## Roteiro (uns 90 minutos)

1. **0 a 5 min, menu e abertura:** todos abrem o jogo sozinhos. Observar se o filme de abertura aparece, se alguém pula e se o menu é entendido sem você falar.
2. **5 a 10 min, sala e estacionamento:** entrar na sala, escolher guaxinim, andar até a porta do mercado. Observar se os 4 entendem que precisam chegar perto da porta para começar.
3. **10 a 25 min, noite 1 no Fácil:** jogar até fugir ou todos caírem. Marcar a hora em que cada coisa acontece:
   - os 2 primeiros minutos só de sustos de vírus, sem monstro: alguém falou “o que foi isso?”
   - primeira vez que veem o Fiscal e a primeira pegada
   - primeira ida à jaula e quanto tempo até alguém soltar
   - a porta abrindo às 04:36 e a fuga
4. **25 a 35 min, primeira conversa rápida:** só as 3 perguntas do “logo depois” abaixo, no calor da hora.
5. **35 a 55 min, noite 2 no Médio:** mesma marcação. Pedir que um deles tente se esconder num armário e fique quieto durante uma caçada, e que outro grite de propósito perto do monstro.
6. **55 a 75 min, conversa longa:** as perguntas da crítica honesta, uma pessoa por vez, as outras sem interromper.
7. **75 a 90 min, livre:** deixar jogarem como quiserem, no Difícil se pedirem. Só observar.

## O que observar (marque sim ou não)

- **Luz:** perto do monstro, a luz pisca rápido? Isso faz o jogo parecer travado (Docs/BUGS.md).
- **Paredes invisíveis:** alguém bateu em algo que não estava lá?
- **Guaxinim cinza:** algum guaxinim apareceu sem cor?
- **Fiscal preso:** ficou parado em porta, caixa ou quina mais de 1 s?
- **Pegada:** o golpe acertou quando devia e deu medo, ou pareceu fraco?
- **Corrente:** o guaxinim foi arrastado pelo chão ou voou?
- **Câmera da captura:** entrou em parede?
- **Voz por proximidade:** a voz some com a distância e abafa atrás de porta? Nunca foi testada de verdade.
- **Caçada:** quem ficou quieto no armário escapou? O Fiscal fingiu que foi embora e voltou?
- **Jaula:** quanto tempo cada um ficou preso? Acima de 1 minuto cansa.
- **Fim:** apareceram os prêmios e os 3 piores sustos?
- **Queda de conexão:** alguém caiu? O que aconteceu com o guaxinim dele?
- **FPS:** o menor número visto em cada noite, e onde estava.

## Perguntas logo depois da noite 1

1. Em que momento você sentiu mais medo?
2. Em que momento você ficou sem saber o que fazer?
3. Quer jogar de novo agora? Por quê?

## Perguntas da crítica honesta

Pedir no começo: “Pode falar mal, é para isso que serve. Nada aqui está pronto.”

**Medo e tensão**

1. O monstro deu medo de verdade ou só susto? Qual deu mais medo?
2. Os 2 primeiros minutos sem monstro deixaram você nervoso ou entediado?
3. Você ouviu o monstro antes de ver? Isso ajudou ou atrapalhou?
4. Alguma vez o monstro te pegou e pareceu injusto? Quando?

**Entender o jogo**

5. Diga com as suas palavras: qual era o objetivo da noite?
6. O que você nunca entendeu, mesmo no fim?
7. O que tem na tela que você não olhou nenhuma vez?

**Jogar junto**

8. Você ajudou alguém ou foi ajudado? Como foi?
9. Ficar preso na jaula foi chato, engraçado ou tenso?
10. Vocês conversaram pela voz do jogo ou pela chamada?

**Fofo e assustador**

11. Os guaxinins são fofos? Qual é o seu favorito e por quê?
12. O jogo lembra algum outro? Qual, e em quê?

**Vontade de voltar**

13. De 0 a 10, quanto você recomendaria para um amigo? O que faria virar 10?
14. Se só uma coisa pudesse mudar antes do próximo teste, qual seria?
15. Você pagaria por esse jogo? Quanto parece justo?

## Folha para anotar (uma por noite)

| Hora | Quem | O que aconteceu | Fala exata |
| --- | --- | --- | --- |
|  |  |  |  |

## Depois do playtest

- Juntar as falas exatas mais repetidas e colar no chat “DEU BICHO! daily development”.
- Tudo que dois ou mais amigos disseram vira item da lista de bugs ou de melhorias.
- Comparar o tempo de cada noite com a meta de 12 a 15 minutos e o tempo na jaula com o limite de 1 minuto.
