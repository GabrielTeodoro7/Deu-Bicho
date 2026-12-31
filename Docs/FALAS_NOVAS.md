# Falas novas para gravar (capítulo 1)

Situações novas do capítulo 1 que ainda não têm fala gravada. Cada fala cabe na legenda (90 caracteres). Os quatro: Bandit (corajoso), Chonky (guloso), Sneaky (do atalho), Sparky (do conserto). "Loja" é a voz do alto-falante.

Conferência fora da engine: `python3 Tools/OffEngine/falas_confere.py`.

## Já escritas, só falta gravar

- **Pré-fase do estacionamento:** as 30 conversas de `Rules/Lobby.h` (53 falas: Bandit 13, Chonky 13, Sneaky 14, Sparky 13). Hoje tocam o som inventado.
- **Dentro da loja:** as 16 conversas do fim da mesma lista (27 falas: silêncio com lata, armário ocupado, mesmo produto, ajuda na jaula). Também tocam o som inventado.
- **Alto-falante:** as entradas de cada hora em `Rules/Shifts.h` (01:00 a 05:00), os avisos de `ECall` em `MartPlay.cpp` (luz acabou, hora extra, economia de energia, caminhão, limpeza) e os 24 anúncios de `Script.h`.

## Novas

As falas ficam numa tabela só, `| quem | situação | fala |`, para o verificador ler.

| quem | situação | fala |
|---|---|---|
| Bandit | pré-fase: falta um na porta | "Falta um. Ninguém entra até estarem os quatro aqui." |
| Chonky | pré-fase: falta um na porta | "Se demorar mais, eu como a lanterna." |
| Sneaky | pré-fase: falta um na porta | "Pode vir andando. A porta não vai a lugar nenhum." |
| Sparky | pré-fase: falta um na porta | "Faltam vocês. Eu já calculei o atraso." |
| Bandit | pré-fase: um bot entra no lugar | "Esse aí não é você, mas anda igual. Serve." |
| Sparky | pré-fase: quem caiu volta | "Voltou! O bot já tava pegando gosto." |
| Bandit | porta travou | "Travou. Então a saída agora é pelo plano B." |
| Chonky | porta travou | "Tudo bem. Pelo menos estamos trancados com a comida." |
| Sneaky | porta travou | "Eu conheço outra saída. Acho." |
| Sparky | porta travou | "Isso não é defeito. Alguém travou de propósito." |
| Bandit | tenta a porta de novo | "Nem empurrando. Bom, valeu a tentativa." |
| Chonky | tenta a porta de novo | "Porta, por favor. Eu prometo devolver o biscoito." |
| Sneaky | tenta a porta de novo | "Ela tá rindo da gente. Eu ouvi." |
| Sparky | tenta a porta de novo | "A fechadura é elétrica. E alguém tá segurando." |
| Bandit | susto de vírus | "Vocês viram aquilo também, né? Me digam que viram." |
| Bandit | susto de vírus | "Isso não estava ali. Eu tenho certeza." |
| Chonky | susto de vírus | "Por que tinha um rosto no pudim?" |
| Chonky | susto de vírus | "Eu juro que aquela lata me chamou pelo nome." |
| Sneaky | susto de vírus | "Tá. O que foi isso? Alguém explica o que foi isso." |
| Sneaky | susto de vírus | "Eu pisquei e o corredor mudou de lugar." |
| Sparky | susto de vírus | "A tela tremeu. Não era a minha lanterna, era o mercado." |
| Sparky | susto de vírus | "Não tem nada no sensor. Então o que eu vi?" |
| Sparky | Vigia entra (01:00) | "Ouviram as chaves? Tem mais alguém de plantão." |
| Chonky | Caixa entra (02:00) | "O caixa abriu sozinho. E eu nem comprei nada." |
| Bandit | Carrinho morde | "O carrinho mordeu! Larga, larga, larga!" |
| Sneaky | Faxineiro entra (03:00) | "Chão molhado. Alguém tá limpando o nosso rastro." |
| Sparky | Repositor entra (04:00) | "Essa prateleira não estava aqui. Os rótulos estão ao contrário." |
| Chonky | Ninhada choca | "Tem bichinho saindo dos ovos. E tão olhando pro meu lanche." |
| Bandit | 05:00, hora extra | "Hora extra? Ninguém aqui assinou hora extra." |
| Loja | Fiscal te viu | "Atenção, cliente [lugar]. Um colaborador já está a caminho." |
| Loja | Fiscal te viu | "Cliente identificado [lugar]. Por favor, aguarde onde está." |
| Loja | Fiscal te viu | "Movimento [lugar]. Senhor Fiscal, favor verificar." |
| Loja | Fiscal te perdeu | "Cliente não localizado. Continuamos procurando com carinho." |
| Loja | Fiscal finge que foi | "O Fiscal encerrou a ronda deste corredor. Pode sair." |

O "[lugar]" é o nome do setor com o artigo, gravado à parte e colado depois da frase. Um arquivo por setor:

| setor | como fala |
|---|---|
| Docas | nas Docas |
| Estoque | no Estoque |
| Câmara fria | na Câmara fria |
| Açougue | no Açougue |
| Sala do Fiscal | na Sala do Fiscal |
| Corredor de serviço | no Corredor de serviço |
| Padaria | na Padaria |
| Hortifrúti | no Hortifrúti |
| Mercearia | na Mercearia |
| Planeta Ervilha | no Planeta Ervilha |
| Bebidas | em Bebidas |
| Fliperama | no Fliperama |
| Brinquedos | em Brinquedos |
| Cafeteria | na Cafeteria |
| Caixa 07 | no Caixa 07 |
| Devoluções | em Devoluções |
| Estacionamento | no Estacionamento |
| Passarela oeste | na Passarela oeste |
| Segurança | na Segurança |
| Ponte norte | na Ponte norte |
| Casa de máquinas | na Casa de máquinas |
| Dutos | nos Dutos |
| Passarela sul | na Passarela sul |
| Mirante | no Mirante |
| Bombas | nas Bombas |
| Filtros | nos Filtros |
| Gerador | no Gerador |
| Drenagem | na Drenagem |
| Cisterna | na Cisterna |
| Esteiras | nas Esteiras |
| Triagem | na Triagem |
| Galeria central | na Galeria central |

A fala "O Fiscal encerrou a ronda deste corredor" é mentira de propósito, como as do `Script.h` marcadas `EHint::Lie`: ela toca quando ele finge que foi embora (FeintHarness), para quem sair cedo demais.

## Ainda não ligado no jogo

Nada aqui muda o código. Quando as gravações chegarem, o chat no seu PC liga cada situação ao ponto que já existe: `ETopic::Ready` no `Lobby.h`, `SealedAt` e o vírus no `MartPlay.cpp`, a entrada de cada monstro em `Shifts.h` e a caçada e o fingimento do Fiscal.
