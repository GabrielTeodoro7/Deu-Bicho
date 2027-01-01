# Lista de bugs do DEU BICHO! para a noite inteira

## Vermelho nos testes (rodado em 01/01, 08h)

Conferido de novo na branch claude/cronograma-cap1 (commit e8e7604): 68 testes compilados com g++ e as mesmas opções do Tools/OffEngine/run.sh, 61 passam e falham estes 7. O ModeHarness passa quando tem tempo (leva uns 20 minutos):

1. **BuddyHarness (bots obedecendo ordens):** com “Seguir”, o bot fica a até 4,5 m do líder só 16,6% do tempo (o teste pede 80%). Com “Esconder”, os três se escondem em 20 s em 23 de 64 noites (pede 48). Com “Ajudar”, copiam a fita em 46 de 64 (pede 48). Esperar, religar a energia e ir para a doca passam.
2. **CageHarness (tempo na jaula):** com jogador lento e 2 bots, a mediana na jaula é 28,6 s; o limite é 26 s. O 90% fica em 52,3 s, dentro dos 60 s.
3. **EventsHarness (visitante da noite):** fora do começo e do fim do evento Intruso, a turma que está no mercado muda sozinha (linha 42). Alguém entra ou sai sem evento.
4. **HappyMartHarness (planta do mercado):** em algum dos 256 sorteios, não há caminho da saída até a jaula, o disjuntor ou a peça reserva (linha 23). Pode deixar uma noite impossível.
5. **MannequinHarness (Manequim):** em algum lugar ele caça onde não devia, ou deixa de caçar onde devia, em 400 passos (linha 62). Regra de faro e caminho fora de acordo.
6. **NoiseEventsHarness (barulho):** agachado a 5 m agora é ouvido; o teste espera que não seja (linha 13). Ou o volume do agachado mudou de propósito e o teste ficou velho, ou o agachado ficou alto demais.
7. **RehearsalHarness (ensaio da noite):** numa noite de ensaio o jogador termina sem golpe, sem corte, sem visita, fora da jaula e sem frio (linha 80). A noite ficou calma demais para o roteiro do ensaio.
8. **ModeHarness (noite inteira com bots):** passa, mas leva uns 20 minutos; a maior parada de um bot foi 14,6 s, dentro dos 20 s.

Ferramentas velhas: Prototypes/Doca/check.sh não compila (usa Floor.Rows, que não existe mais) e Tools/OffEngine/mutations.py para logo no começo (procura um trecho de código que mudou). Refazer ou apagar.

## Visto nos seus vídeos e comentários, ainda sem confirmação de conserto na Unreal

- **Luz piscando perto do monstro:** lâmpadas apagando e acendendo uns 10 vezes por segundo (MartPlay.cpp, 715 a 725). Faz o jogo parecer travado.
- **Paredes invisíveis:** caixa de colisão de 2 m onde a prateleira tem 60 cm (MartPlay.cpp, 331 a 349).
- **Guaxinim cinza:** procurar o aviso PELE: no DeuBicho.log e rodar o mapa.py de novo.
- **Monstro preso em porta, caixa e quina:** regra nova de 27/12 (FiscalStuckHarness) escrita; falta ver andando em curva e derrubando caixas leves.
- **Mãozada fraca que às vezes não acerta:** os 4 jeitos de pegar estão no PR #28; faltam animação, som e câmera colada no rosto.
- **Guaxinim voando nas correntes:** tem de ser arrastado pelo chão, batendo nas coisas e caindo sentado na jaula.
- **Câmera da captura entrando em parede:** deixar a uns 3 m.
- **Menu:** sem o rosto do Fiscal (só pernas e mãos), guaxinins parados na cena da família e 8 s de tela quase preta na abertura.
- **Animação de abertura:** a versão de 31/12 foi reprovada por você (“eu quero esse, igual esse”). Ainda não foi vista abrindo no jogo.

## Escrito e ainda nunca visto na Unreal

Três truques da jaula, sustos 23 a 25 e 30, conversas entre guaxinins (só duas vistas), lata chutada, anti-trava, faro do Fiscal, migalhas no chão, itens fofos de cada guaxinim, prêmios e tela de fim, votação do chat, voz por proximidade no online, saída às 04:36 e a cena do fim.

## Ordem sugerida

1. Planta (HappyMart) e Eventos, porque podem deixar uma noite impossível ou errada.
2. Luz piscando e paredes invisíveis, as que mais pesam nos vídeos.
3. Bots (Buddy) e jaula (Cage), que já estão na sua lista de 31/12.
4. Manequim, barulho e ensaio, conferindo se o teste ou a regra está errado.
5. Ferramentas velhas: apagar ou refazer.

## Como foi testado

Cada teste compilado à parte com g++ -std=c++17 -O1 -Wall -Wextra -Werror -ffp-contract=off contra Source/DeuBicho/Private/HeistRules.cpp, como no run.sh, com 25 minutos de limite cada. Nenhum código do jogo foi mudado: este item só lista.
