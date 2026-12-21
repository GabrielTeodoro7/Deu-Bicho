# Revisão de lógica — 2026-12-21

Escopo: `main` + 12 branches `claude/*` + 34 branches `gt/*` (28 protótipos de um arquivo, `gt/extraction-hold-20261215`, `gt/turno-da-doca`, 4 vazias). Nada foi compilado na Unreal 5.5.

## Verificação feita
- Os 28 protótipos avulsos compilam com g++ e passam nos próprios testes (cada um liga os testes com um macro diferente, ao menos 14 nomes).
- `gt/turno-da-doca`: 11 suítes fora da engine (+ ExtractionHold) passam, também com ASan/UBSan, e os testes em Node da doca passam.

## Achados confirmados rodando código
1. `ExtractionGate` (`gt/extraction-gate-20261216-1548`): o primeiro tick depois de a equipe mudar só registra a equipe e **não soma progresso**. Com duração 100 e ticks de 100, completa no 2º tick e não no 1º.
2. Seletores de spawn divergem com IDs repetidos: `RespawnSelection` rejeita o ID ambíguo (devolve nenhum); `SpawnRotation` escolhe um deles.

## Achados por leitura (não rodados)
- **Extração: 6 implementações** com unidades diferentes (ticks, ms, segundos `double`; máscara de equipe vs contagem). Reviver: 4 variantes (3,0 s, 30 ticks, 3000 ms, e uma com sangramento). Ping: 2 variantes (recarga de 2 vs 20 ticks).
- Dois vocabulários de alerta (`Calm/Suspicious/Searching` vs `Patrol/Investigate/Chase/Search`) e dois modelos de ruído (nível cumulativo com oclusão vs raio por evento). `Dock::Hears` ignora paredes, embora `NoiseBudget` já modele oclusão.
- Peças sem ligação entre si: `PowerGrid` (luzes/câmeras) ↔ visão; `SprintStamina` ↔ `EStealthMove::Run`; `DoorJam`/`NoiseCooldown` ↔ eventos de ruído; `CarryCapacity` ↔ `LootBag`; `ObjectiveProgress/Sequence` e `MissionScore` ↔ rodada; rotas da doca ↔ `CompanionBot`.
- Meu `HeistRound.OnPlayerExited` vence na hora, sem manter a equipe na zona. O README do `ExtractionHold` já pedia essa integração.

## Adicionado nesta branch (sem alterar arquivos das branches `gt/`)
- `LootRegistry.h`: cada item está em um só estado (mundo/carregado/entregue) e tem dono. Fecha a corrida de dois jogadores no mesmo item.
- `HeistSession.h`: equipe (ativo/caído/pego), mochilas, registro de saque e rodada. A extração usa o `ExtractionHold` existente: a sessão diz se a zona está pronta, o chamador roda o cronômetro e a sessão revalida antes de vencer.
- `Tools/OffEngine/HeistSessionHarness.cpp`: partida simulada, invariantes mochila ↔ registro, entradas inválidas. O teste de mutação achou uma lacuna (pego soltando o saque), que foi fechada.

## Decisões de design em aberto (placeholders)
Caído e pego soltam o saque; caído bloqueia a extração até reviver ou ser pego; "contestado" = Fiscal em perseguição; bots não entram na conta da equipe; revive e sangramento continuam externos (`OnDowned/OnRevived/OnCaught`); sem derrota automática quando todos estão caídos.

## Recomendação
Escolher **uma** implementação por regra (extração, reviver, ping, spawn) e uma convenção de pastas e de macro de teste, antes de ligar qualquer coisa à Unreal.
