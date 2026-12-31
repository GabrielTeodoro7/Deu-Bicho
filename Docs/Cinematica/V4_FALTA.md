# Cinemática V4: o que falta para ficar igual à sua animação

**Estado:** comparação escrita fora da engine em 26/12, a partir de `Docs/Cinematica/V4.md`, `Art/cinema/v4.json` e dos seus comentários no chat “DEU BICHO! daily development” até 25/12. Ninguém viu este roteiro rodando na Unreal.

**A referência:** a sua V3 (`Deu_Bicho_V3-1.mp4`, 122 s), estilo Zootopia. Você pediu “igual a animação que te mandei, só melhore ela” e depois “eu quero esse, igual esse”. O arquivo que veio com essa última mensagem não é visível daqui. Se ele não for a V3, esta lista precisa ser refeita com ele.

**Direção do Gabriel em 26/12 (ligação):** o jogo inteiro tem de ser fofo como Zootopia 1 e 2, nos guaxinins, nos objetos e em tudo; só os monstros assustam de verdade. O vídeo que ele fez e mandou é a introdução, que aparece assim que o jogo abre. A versão reprovada tinha os personagens em 2D, sem design, e parecia elementos do jogo colados, não uma animação fofa de filme. Qualquer item abaixo que deixe a animação com cara de peça do jogo está errado.

Conferido com `Tools/cinema_confere.py`: 66 planos, 56 falas, 186,3 s, 0 erros. O `--teste` pega os defeitos plantados.

## 1. Onde a V4 se afasta do que você pediu

| # | Seu pedido | Como a V4 está | O que falta |
|---|---|---|---|
| 1 | “Igual a animação, só melhore” | 186 s contra 122 s da V3, com 15 planos novos | Cortar para perto de 2:30 com a lista “Se tiver de caber em 2:30” de `V4.md` (uns 36 s). Acima disso ela deixa de ser a sua animação |
| 2 | “Não corte o monstro, ele tem que dar medo até no início” (menu) | O Fiscal aparece só em contorno: 0,7 s no 7.3 e 0,9 s no 9.4, sempre com a loja apagada | Uma aparição clara no fim: no 9.8, quando a porta trava, o Fiscal de corpo inteiro atrás do vidro antes da luz apagar |
| 3 | Seguranças entram junto com o Fiscal | O Vigia não aparece. Nenhum dos outros cinco monstros novos aparece | No 9.8, o facho da lanterna do Vigia passa pelo corredor de dentro. Os outros monstros ficam para o jogo, para não estragar a surpresa |
| 4 | Sustos tipo vírus | Nenhum susto de vírus no filme | Um só, no corte do 9.8 para o título (9.9): a tela falha como no surto. Fica dentro da regra de 30 s entre sustos que cobrem a tela, do `VirusHarness` |
| 5 | Tom mais escuro, como o R.E.P.O. | Na loja só a `LojaDentro` cai a 0,05. A exposição do pátio não segue a ficha de luz | Usar nos planos 7.1 a 9.8 os valores do estacionamento de `Docs/LUZ.md`: exposição 0,0, névoa 0,05, azul, postes quentes |
| 6 | Não dá para sair do mercado depois de entrar | Já está: a porta trava no 9.8 | Nada |
| 7 | Estacionamento é a fase antes da noite, os 4 perto da porta | O filme termina com os quatro dentro, mas o lobby fica do lado de fora (item 3 de “O que falta no motor”) | Sugestão: a abertura para no 9.3, o jogador faz a pré-fase no pátio e, quando os 4 chegam à porta, tocam 9.4 a 9.9. A escolha é sua |

## 2. O que falta para os planos ficarem iguais aos da V3

**Gestos que ainda não existem.** São 15, e cada plano usa hoje o clipe mais próximo. Os cinco primeiros mudam mais a cena:
1. `NaMesa` (os quatro, 11 planos): hoje ficam parados em pé.
2. `CruzarBracosFechado` (Sneaky e Chonky, 9 planos): o atual deixa os antebraços esticados para os lados.
3. `EmpurrarCarrinho` (Bandit, 8.2).
4. `NoCarrinho` (Chonky, 8.2).
5. `PuxaoNaPoca`, em par (Chonky e Bandit, 8.6).

Os outros dez estão na tabela “Gestos da V3 que não existem como clipe” de `V4.md`. Todos precisam ser feitos no seu PC. Vale conferir em cada um a regra das mãos que você cobrou: a mão não atravessa o corpo (o teste de 25/12 mediu 0% a 1% dos quadros).

**Peças do motor.** Já listadas em `V4.md`: portas da fachada, caixa de papelão, som vazio que cala a chuva junto com a música, foco da lente e luz da fantasia (4.3). Sem as portas, os planos 9.4, 9.6 e 9.8 perdem o sentido.

**Cenário.** Limpador e chuva no para-brisa, a toca vista por fora e as pilhas que caem da mesa. Quando a toca nova chegar, as câmeras fixas 1.1, 1.2, 3.2, 4.2 e 4.5 precisam ser medidas de novo.

**Falas.** As 56 falas da V3 que a V4 usa já existem. As duas novas (N1 do Bandit no 3.3 e N2 do Chonky no 3.4) não estão na V3 e não foram gravadas. Para ficar igual, dá para tirar as duas; a cena funciona em silêncio.

## 3. Ordem sugerida no seu PC
1. Portas da fachada e caixa de papelão (sem elas o fim não funciona).
2. Corte para perto de 2:30 e os itens 2 a 5 da parte 1.
3. `NaMesa` e `CruzarBracosFechado`, que aparecem em 20 planos.
4. Os gestos do carrinho (cena 8).
5. O resto dos gestos e o cenário.

## O que não foi conferido
- O vídeo da V4 e o arquivo da sua última mensagem: daqui não dá para assistir.
- Clipes, sons e WAV das falas: o conferidor pede os modelos e os WAV do seu PC.
