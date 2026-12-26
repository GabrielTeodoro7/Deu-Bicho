# Ficha de luz do HappyMart: tom escuro como o R.E.P.O.

Estado: **escrito, conferido fora da engine (`python3 Tools/OffEngine/luz_ficha.py`), ainda não visto na Unreal.** Os números abaixo são o ponto de partida para o chat no PC aplicar e filmar um passeio. Quem aprova se ficou escuro o bastante é o Gabriel.

## A ideia
- O olho nunca se acostuma: a exposição continua manual (câmera em `MartRaccoon.cpp`, bias 5.75). Cada setor só **desce** a partir disso, com um PostProcessVolume próprio (não unbound, prioridade 1, mistura de 300 cm). Só a Caixa 07, a Padaria, o Fliperama e o Mirante ficam perto de 0: são os pontos de referência que se veem de longe.
- Duas cores mandam no medo: **vermelho** de emergência (perigo, Fiscal, carne) e **azul** frio (geladeira, monitor, água, lua). O **quente** é lâmpada velha (o `TOM['quente']` do `mercado.py`). **Setor** é a cor da planta com o `cinza` de 0.42 que já existe.
- A névoa é um LocalFogVolume por setor; o número é o `radial_fog_extinction`. A Câmara fria fica no 0.55 que o `mapa.py` já usa. Quanto mais fundo, mais névoa: o facho da lanterna aparece no ar e entrega quem está segurando.
- Lanterna: **obrigatória** (sem ela não se vê o chão a 3 m), **ajuda** (dá para andar, não para achar item) e **dispensável** (luz própria do lugar). Poucos setores dispensáveis, para o escuro continuar sendo a regra.

## Valores para aplicar
- Vermelho: (1.00, 0.18, 0.10). Azul: (0.30, 0.48, 1.00). Quente: (1.00, 0.70, 0.40).
- Exposição em stops, somada ao bias 5.75 da câmera. Faixa permitida: de −1.5 a +0.5.

| Andar | Setor | Exposição | Névoa | Cor | Lanterna | Por quê |
|---|---|---|---|---|---|---|
| Térreo | Caixa 07 | -0.3 | 0.10 | vermelho | ajuda | Entrada; o letreiro vermelho é a primeira coisa que se vê |
| Térreo | Mercearia | -0.6 | 0.15 | quente | obrigatória | Gôndolas altas fazem corredores escuros |
| Térreo | Planeta Ervilha | -0.4 | 0.12 | setor | ajuda | Marco verde; os recortes azuis dos cantos ficam |
| Térreo | Bebidas | -0.5 | 0.20 | azul | ajuda | Só a luz das geladeiras |
| Térreo | Padaria | -0.2 | 0.18 | quente | dispensável | O forno ilumina e esquenta o ar |
| Térreo | Hortifrúti | -0.7 | 0.22 | setor | obrigatória | Verde apagado, vulto entre as caixas |
| Térreo | Brinquedos | -0.9 | 0.15 | vermelho | obrigatória | Brinquedo no escuro com luz vermelha assusta mais |
| Térreo | Fliperama | -0.3 | 0.10 | setor | dispensável | Telas roxas acesas mesmo sem energia |
| Térreo | Cafeteria | -0.8 | 0.12 | quente | obrigatória | Mesas e cadeiras viram silhuetas |
| Térreo | Devoluções | -1.0 | 0.18 | azul | obrigatória | Canto esquecido da loja |
| Térreo | Docas | -0.6 | 0.30 | quente | ajuda | A luz da doca e a chuva entrando |
| Térreo | Estoque | -1.0 | 0.25 | quente | obrigatória | Pilhas de caixa, pouca lâmpada |
| Térreo | Câmara fria | -0.4 | 0.55 | azul | ajuda | Névoa grossa devolve o facho |
| Térreo | Açougue | -0.8 | 0.20 | vermelho | obrigatória | Carne pendurada sob luz vermelha |
| Térreo | Sala do Fiscal | -0.5 | 0.10 | vermelho | ajuda | Ar limpo para ler as fotos e os riscos na parede |
| Térreo | Corredor de serviço | -1.1 | 0.20 | quente | obrigatória | Três lâmpadas, a última falha |
| Mezanino | Passarela oeste | -0.9 | 0.15 | azul | obrigatória | Grade fina, queda ao lado |
| Mezanino | Segurança | -0.4 | 0.08 | azul | ajuda | Só os monitores |
| Mezanino | Ponte norte | -1.0 | 0.18 | azul | obrigatória | Travessia longa e aberta |
| Mezanino | Casa de máquinas | -0.8 | 0.30 | setor | obrigatória | Vapor e máquinas roxas |
| Mezanino | Dutos | -1.2 | 0.35 | quente | obrigatória | O lugar mais apertado do andar |
| Mezanino | Passarela sul | -0.9 | 0.15 | quente | obrigatória | Vista da Caixa 07 lá embaixo |
| Mezanino | Mirante | -0.2 | 0.10 | azul | dispensável | Luar pela claraboia, de onde se vê a loja |
| Subsolo | Bombas | -1.0 | 0.40 | azul | obrigatória | Água e barulho constante |
| Subsolo | Filtros | -1.1 | 0.40 | azul | obrigatória | Tanques que escondem o que está atrás |
| Subsolo | Gerador | -0.3 | 0.30 | quente | ajuda | Marco do subsolo; quando a energia cai, só ele fica |
| Subsolo | Drenagem | -1.2 | 0.45 | azul | obrigatória | Chão molhado refletindo o facho |
| Subsolo | Cisterna | -1.2 | 0.50 | azul | obrigatória | O ponto mais escuro do mercado |
| Subsolo | Esteiras | -0.9 | 0.30 | quente | obrigatória | As caixas sobem, a gente não |
| Subsolo | Triagem | -1.0 | 0.30 | setor | obrigatória | Luz roxa velha entre as grades |
| Subsolo | Galeria central | -0.7 | 0.35 | azul | obrigatória | Ligação de todos os setores do subsolo |
| Fora | Estacionamento | 0.0 | 0.05 | azul | dispensável | Fase antes da noite: luar e postes quentes, a loja escura na frente |

## O que o chat no PC confere ao aplicar
1. A lanterna (`deu.Facho`, 1.000.000) continua achando item a 8 m nos setores obrigatórios com névoa até 0.35. Se não achar, sobe o `deu.Facho` em vez de clarear o setor.
2. Nenhum setor fica todo preto sem energia: o `mercado.py` já garante uma luz que não apaga por setor.
3. A transição entre setores não pisca: a mistura de 300 cm dos volumes cobre a porta.
4. O Fiscal e os monstros continuam recortados contra o fundo (o `luar_predio` de 1.25 é mais claro que as peças).
5. Filmar um passeio pelos três andares para o Gabriel aprovar.
