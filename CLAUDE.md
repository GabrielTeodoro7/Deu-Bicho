# DEU BICHO! — handoff para agentes (Claude / ChatGPT / J.A.R.V.I.S.)

Autor: Gabriel Teodoro — GATEON Games. Repositório oficial: GabrielTeodoro7/Deu-Bicho. Idioma de trabalho: pt-BR.

## Conceito (não alterar sem autorização)
Co-op 1–4 jogadores de furto/stealth com humor e horror. Guaxinim protagonista rouba comida num supermercado; a criatura "O Fiscal" caça por barulho. Solo com companheiros de IA e modo história. Veja `Docs/ArtDirection.md`.

## Regras
- Motor: Unreal Engine 5.5 (C++/Blueprints). Não trocar de motor.
- Trabalhar só neste repo. Branches `claude/...`; sem force push; sem reescrever histórico; sem apagar branches de outros.
- Antes de mexer: `git fetch`, listar branches e PRs abertos; não duplicar nem remover trabalho válido do ChatGPT/J.A.R.V.I.S.
- Nunca criar `.uasset`/`.umap` falsos. Nunca declarar compilação ou teste na engine sem evidência.
- Sem compras, créditos ou serviços pagos sem autorização. Verificar licença de qualquer asset.
- Não enviar código ou dados do projeto a serviços externos sem autorização.
- Um ciclo só conta com commit real confirmado no remoto.

## Categorias de verificação (declarar qual foi feita)
1. Estática (leitura/revisão). 2. Fora da engine (ex.: g++ replicando a matemática). 3. Compilação UE. 4. Teste na engine (Automation).
Hoje só 1 e 2 são possíveis: a Unreal ainda não está instalada.

## Estado (2026-12-14)
- `main`: módulo `DeuBicho` + `UHeistRules::ForCrew` (tamanho de equipe, bots, meta de saque, ameaça).
- PR #1 (rascunho): testes de `HeistRules`. PR #2 (rascunho): corrige tolerância de float nesses testes (o "Solo threat" falharia na engine).
- Sem CI. Nada validado dentro da Unreal.

## Prioridades (fases do plano)
Fase 1 base técnica → 2 gameplay (ruído, agachar, esconder, carregar, interagir, distrair) → 3 IA do Fiscal (audição) e bots → 4 HappyMart → 5 multiplayer → 6 identidade visual → 7 história → 8 integração UE → 9 polimento.
Próximo passo sem engine: harness fora da engine para compilar `HeistRules.cpp` com shims; depois sistema de ruído/audição em C++ puro testável.

## Como continuar
O usuário manda "continue". Ler este arquivo, checar remoto, escolher a próxima prioridade, commitar numa branch `claude/...`, abrir PR e atualizar o "Estado" acima.
