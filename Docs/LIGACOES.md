# Regras e ligações com o jogo

Conferido no código em 31/12/2026. "Ligado" quer dizer escrito em `HappyMartState`, `MartPlay` ou `MartRaccoon`; nada desta página foi visto na Unreal.
Partida = `HappyMart.h` já usa a regra. Grupo = ordem combinada de ligação.

| Regra | Partida | Comando | Som e imagem | Grupo e situação |
|---|---|---|---|---|
| Abertura de 120 s (`Tuning::opener`) | sim | não precisa | vírus | **1, ligado** |
| Entrada dos monstros por modo (`lineup`) | sim | não precisa | recibo do ponto | ligado antes |
| Porta presa até 04:36 (`dawn`) | sim | não precisa | porta | ligado antes |
| Luzes do corredor (`Gloom`) | sim | não precisa | lâmpadas | ligado antes |
| `Grab` | sim | E puxa o amigo da corrente | rosto na câmera, sinal e som | **2, ligado** |
| `Fear` | não | não precisa | falta orelha, cauda, lanterna | 3 |
| `Breath` | não | falta (Espaço no esconderijo) | falta | 3 |
| `Limp` | não | não precisa | falta (clipe `Mancar` existe) | 3 |
| `Stalk` | não | não precisa | falta | 3 |
| `Panic` | não | microfone | falta | 3 |
| `Mimic` | não | não precisa | a voz falsa do `Omen` serve | 3 |
| `Echo` | não | não precisa | falta | 3 |
| `Monitors` | não | falta | falta | 4 |
| `Talk` | não | microfone já existe | falta abafar | 5 |
| Biscoito e pilha (`Biscuit`, `Spare`) | sim | falta | falta | 6 |
| Fone do Sparky (`Footsteps`), migalhas (`Crumbs`) | sim | não precisa | falta | 6 |
| Grampo da Sneaky | sim | já é o X na jaula | nada a fazer | pronto |
| `Receipt` | não | falta | falta | 6 |
| `Sale` | não | não precisa | falta; parecida com o evento Oferta | 6 |
| `Getaway` | não | carrinho já existe | falta | 6 |
| `Hands` | não | falta | falta | 6 |
| `Pose` | não | falta | falta | 6, **depende do `regras`** |
| `Radio` | não | falta | falta | 6 |
| `Handcam` | não | falta | falta | 7 |
| `Recap`, `Replay` | não | não precisa | falta | 7 |
| `Vote` | não | falta (teclado) | falta | 8 |

## Sem ligar, por repetirem o que já roda
| Regra | O que já faz isso |
|---|---|
| `Bait` | arremesso e biscoito do Chonky |
| `Blackout` | a queda da meia-noite e o evento de lanternas |
| `Cold` | `Frost`: bafo, dentes e esconder na câmara fria |
| `Grudge` | `Memory`: o esconderijo usado fica marcado para a noite seguinte |
| `Tags` | a comida é entregue antes da porta, então nunca passa pelo sensor |

## Pedidos ao `regras`
- `Pose`: um jeito público de marcar alguém como despercebido por um tick, por exemplo `void Veil(int m)`. Hoje `hidden` só muda em `Place`.
- `Fear` e `Limp`: um multiplicador público de barulho dos passos. Sem ele, a tela só consegue fazer barulhos avulsos com `Clatter`.
