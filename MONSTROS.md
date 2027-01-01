# Monstros do HappyMart

Cada um tem **uma regra só**. O jogador aprende na pele e conta para os amigos. Nenhum entra no jogo sem: um sentido próprio, um aviso antes do ataque, um jeito de escapar e um motivo para estar ali.

| Monstro | Personalidade | A regra dele | Aviso | Como escapar |
|---|---|---|---|---|
| **O Fiscal** (no jogo) | Obcecado por ordem | Vê você e aprende seus esconderijos | Lâmpadas falham, grito de 1 s | Esconder em lugar novo, largar comida, carrinho na canela |
| **O Imitador** | Carente, quer fazer parte do bando | Repete a voz de vocês, nunca responde | Boca atrasada, mochila vazia, pega produto de limpeza | Fazer uma pergunta |
| **O Açougueiro** (no jogo, noite 3) | Calmo, assobia trabalhando | É cego e segue o som | O assobio para | Ficar parado, jogar algo longe |
| **O Manequim** (no jogo, noites 2 e 6+) | Vaidoso | Só anda quando ninguém olha | Estala e muda de pose; 2,5 s respirando na nuca | Olhar para ele. Um olha, os outros andam |
| **A Promotora** (no jogo, noite 4+) | Simpática demais | Não machuca: quem recusa a amostra ganha um grito que chama o Fiscal | Vem sorrindo e estende a bandeja por 3 s | Provar (E). Oito segundos depois, o arroto faz barulho |
| **O Pendurado** (no jogo, noite 5+) | Tímido, não gosta de ser visto | Mora no teto e quer quem estiver mais sozinho. Sacode e derruba a comida | A sombra desce pela prateleira por 3,5 s, junta estalando | Sair de baixo ou apontar a lanterna para ele |
| **O Cliente das 23h** | Educado e triste | Procura um item da lista | Lê a lista em voz baixa | Achar o item para ele |

## Os que batem o ponto
Cada um entra numa hora da noite, e o alto-falante avisa. Valores tirados de Rules/Shifts.h e dos arquivos de cada monstro; ainda falta ver todos na Unreal.

| Monstro | Forma | Poder | Aviso | Como escapar | Entra |
|---|---|---|---|---|---|
| **O Carrinho** | Um carrinho de compras igual aos outros | Morde quem encosta e arrasta por 5 s. Só anda quando ninguém olha | A roda treme parada por 1,3 s | Afastar quando a roda treme; um amigo puxa você | Já está no mercado desde o começo |
| **A Ninhada** | Ovos no depósito e dezenas de bichinhos | Barulho choca os ovos: os bichinhos correm 12 s, roubam comida e gritam | Casca trincando por 2 s | Não fazer barulho perto; lanterna neles por meio segundo | Já está no mercado desde o começo |
| **O Vigia** | Uniforme vazio com uma lanterna no lugar da cabeça | Só vê o que o facho toca. 1,2 s no facho e ele apita: chama o Fiscal e corre atrás por 8 s | Chaves e botas arrastadas; o facho girando | Sair do facho ou se esconder | 01:00 "VIGIA bateu o ponto. A cabeça veio acesa." |
| **A Caixa** | Mulher de avental com um braço de leitor muito comprido | Quem ela bipa fica marcado e atrai todos por 20 s | Bipes lentos que aceleram; ponto vermelho por 1,1 s | Quebrar a linha de visão; água limpa a marca | 02:00 "CAIXA 07 reaberta. Próximo cliente, por favor." |
| **O Faxineiro** | Corcunda de macacão que só olha para o chão | Segue pegadas (duram 25 s) e comida caída. Vira você de cabeça para baixo e a comida cai. Deixa o chão escorregadio | Balde rangendo, pano molhado, esfregão no alto por 1,1 s | Andar agachado não deixa rastro; subir uma escada | 03:00 "LIMPEZA no corredor em que vocês estão." |
| **O Repositor** | Gigante lento disfarçado de gôndola, rótulos virados para trás | Abre os braços e acerta quem está a 2,5 m. Só muda de lugar quando ninguém olha | Madeira estalando por 1,6 s | Sair de perto em 1,6 s; reparar nos rótulos | 04:00 "REPOSIÇÃO: chegou uma prateleira que ninguém pediu." |

Às 05:00 entra mais um dos quatro antigos que ainda não estiver na noite ("Hora extra liberada para mais um colaborador."). No máximo 2 monstros vão atrás do mesmo guaxinim, e depois que alguém passa por um susto ninguém novo vai atrás dele por 12 s.

Decidido em 25/12: o Vigia é o segurança que entra junto com o Fiscal. Não vem outro monstro para esse papel.

## Quando cada um aparece
Noite 1: o Fiscal. Noite 2: o Manequim. Noite 3: o Açougueiro. Noite 4: a Promotora. Noite 5: o Pendurado, sem o Manequim. Da noite 6 em diante, todos juntos, com menos lâmpadas acesas e mais neblina a cada noite.

## A câmara fria
Atrás da cortina de plástico o Fiscal e as câmeras não enxergam quem está dentro. Em troca, sozinho, depois de uns 12 segundos os dentes começam a bater e isso faz barulho; aos 25 o frio machuca. Encostado num amigo, dura quatro vezes mais. O chão é gelo. A carne boa está sempre lá, e os fornos da padaria ao lado esquentam rápido.

## O HappyMart nunca esquece
Onde alguém sangrou, caiu ou foi levado fica marcado nas noites seguintes, com a data. Os carrinhos amanhecem onde vocês largaram. E o esconderijo que vocês mais usaram já começa a noite meio conhecido: "eu sei daqui".

## O mercado também joga
De tempos em tempos algo cai de uma prateleira atrás de você, um carrinho anda sozinho, um armário vazio se abre ou as lâmpadas em cima de você falham. A partir da noite 2, um parceiro pode chamar de um lugar onde ele não está.

## Sustos pequenos, por número
Console: `Susto N` força um, `Susto 0` escreve a lista no log. "sem lugar" no log quer dizer que o ponto não serve. De 19 em diante são os de 31/12, escritos e testados só fora da engine.

| N | Susto | Onde testar |
|---|---|---|
| 1 | espia no fim do corredor |  |
| 2 | atravessa correndo |  |
| 3 | a lanterna falha e ele está ali |  |
| 4 | olhos entre os produtos |  |
| 5 | o armário bate sozinho |  |
| 6 | a corrente passa atrás |  |
| 7 | passos no teto |  |
| 8 | alguém fareja sua nuca |  |
| 9 | chamam o seu nome |  |
| 10 | o caixa registra sozinho |  |
| 11 | tudo fica mudo |  |
| 12 | uma lata cai no corredor do lado |  |
| 13 | a voz de um amigo que não está ali |  |
| 14 | uma cara no vidro da geladeira |  |
| 15 | a TV da vitrine liga sozinha no chiado |  |
| 16 | o alto-falante avisa que tem um guaxinim na loja |  |
| 17 | alguém faz psiu de dentro de um armário |  |
| 18 | um estalo de pescoço bem atrás de você |  |
| 19 | o carrinho volta rolando e encosta nas suas costas | corredor com uns 5 m livres atrás, no escuro |
| 20 | a roda torta anda no corredor do lado e para com você | andando; pare e ele para |
| 21 | uma pata puxa o produto do outro lado da prateleira | de frente para uma prateleira |
| 22 | três patas na frente dos olhos | primeira pessoa |
| 23 | na tela da câmera, ele está atrás de você | de frente para a tela de um caixa |
| 24 | a balança do hortifrúti marca 180 kg | Hortifrúti, de frente para uma banca |
| 25 | a esteira do caixa traz um boné | perto de um caixa |
| 26 | duas patas na prateleira fecham os dedos | de frente para uma prateleira |
| 27 | o cadeado da jaula fechado de novo | a menos de 14 m da jaula |
| 28 | um guaxinim de pelúcia dentro da jaula | em qualquer lugar; no jogo, só preso |
| 29 | ele estava esperando do lado de fora | corredor aberto à frente; corra ou chegue perto e ele vira |
| 30 | passos atrás que param com você | andando; pare e vêm mais dois passos |

## O segredo
O Fiscal era o Beto, o primeiro guaxinim do bando. O Pendurado subiu para trocar as lâmpadas em 1996 e ninguém trouxe a escada de volta. Os crachás do fim de cada noite contam isso sem explicar.

## Guardado para depois
Três guaxinins num casaco, carrinho de fuga, máquina de pelúcia, noites de Black Friday e de Inventário, fita da segurança como replay na toca, comida como ferramenta.
