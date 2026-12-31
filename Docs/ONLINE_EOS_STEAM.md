# Online do DEU BICHO!: EOS ou Steam

Escrito em 31/12/2026 pela execução automática, item de quarta 06/01 do calendário. Só leitura e pesquisa, sem mexer em código.

## Onde o jogo está hoje

- `Config/DefaultEngine.ini`: `DefaultPlatformService=Null`, voz ligada (`bHasVoiceEnabled=true`, `[Voice] bEnabled=true`).
- `DeuBicho.uproject`: só `OnlineSubsystem`, `OnlineSubsystemNull` e `OnlineSubsystemUtils`.
- `MartPlay.cpp`: a sala abre com `OpenLevel(..., "listen")` (listen server) e reinicia com `ServerTravel("?Restart")`.
- Commit `aeff6a8` (31/12): duas cópias em rede no mesmo PC funcionaram, sem queda.

Ou seja: hoje só dá para jogar na mesma rede ou por IP. Para jogar com um amigo pela internet, falta um serviço que ache a sala e passe pelo roteador (NAT). As duas opções abaixo fazem isso.

## Comparação

|  | Epic Online Services (EOS) | Steam (Steamworks) |
| --- | --- | --- |
| Custo para usar | Sem royalty e sem custo de servidor, segundo a Epic | Grátis para jogos na Steam, mas o jogo precisa de um App ID |
| Custo para publicar | Nada para usar o EOS | US$ 100 por jogo (Steam Direct), não devolvido, mas recuperado quando o jogo passa de US$ 1.000 em vendas |
| Achar e entrar em sala | Lobbies e Sessions | Lobbies e Sessions |
| Passar pelo roteador | P2P que atravessa firewall e roteador | Steam Sockets: relay da Valve, NAT traversal, proteção contra DDoS e criptografia; listen server sempre pelo relay |
| Voz | Salas de voz próprias, entre plataformas | Voz da Steam pelo subsistema |
| Crossplay | PC, console e celular | Só quem tem Steam |
| Testar antes de pagar | Sim, com o produto criado no portal da Epic | Só com o App ID 480 (Spacewar), compartilhado e instável, segundo vários relatos no fórum da Unreal |
| Plugin na Unreal 5.9 | `OnlineSubsystemEOS` | `OnlineSubsystemSteam` + `SteamSockets` |

## Recomendação

Começar pelo **EOS** agora, porque dá para testar com amigos pela internet sem pagar nada e sem depender do App ID 480. A regra da voz por proximidade (05/01) continua sendo a do jogo; o EOS só transporta o áudio.

A Steam fica para **quando for vender**: a loja cobra os US$ 100 e devolve depois de US$ 1.000 em vendas. Dá para vender na Steam e manter o online no EOS, então a escolha de agora não prende a loja de depois.

A decisão é sua (calendário, 06/01: “Você: escolher EOS ou Steam”).

## O que muda no projeto se escolher EOS (para o chat no seu PC)

1. Criar o produto no Epic Developer Portal (grátis) e anotar ProductId, SandboxId, DeploymentId, ClientId e ClientSecret. Esse passo é seu: abre conta e aceita os termos da Epic.
2. Ligar o plugin `OnlineSubsystemEOS` (e `EOSShared`) no `.uproject`.
3. Em `DefaultEngine.ini`: `DefaultPlatformService=EOS` e o net driver do EOS no lugar do IpNetDriver; os IDs vão em Project Settings > Epic Online Services.
4. Trocar o `OpenLevel(..., "listen")` por criar sessão e lobby, e o “entrar na sala dos amigos” por procurar e entrar na sessão.
5. Testar com duas máquinas em redes diferentes.

Os passos 2 a 5 precisam do editor e não foram feitos aqui.

## O que não foi conferido

- A parte da Valve em cada venda não está na página da taxa, então não entrou na tabela.
- Login do EOS com conta Steam ou sem conta Epic: a página da Epic não diz; conferir na documentação do plugin antes de montar.
- Nada foi testado em rede; isto é só pesquisa.

## Fontes

- Steamworks, taxa do Steam Direct: https://partner.steamgames.com/doc/gettingstarted/appfee
- Epic Online Services, multiplayer: https://onlineservices.epicgames.com/multiplayer
- Unreal, Steam Sockets: https://dev.epicgames.com/documentation/en-us/unreal-engine/using-steam-sockets-in-unreal-engine
- Unreal, Online Subsystem EOS: https://dev.epicgames.com/documentation/unreal-engine/online-subsystem-eos-plugin-in-unreal-engine
