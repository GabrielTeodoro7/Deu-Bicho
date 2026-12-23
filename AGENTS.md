# Agentes da GATEON Games

Regras gerais e ciclo de compilação em [CLAUDE.md](CLAUDE.md). As fichas ficam em `.claude/agents/`, formato do Claude Code: 52 papéis em 8 agentes reais. Só rodam os que o ciclo pede.

## Quem cobre o quê
| Ficha | Papéis |
|---|---|
| `producao` | OVERSEER, VISION, ATLAS, GITMASTER, RESOURCE, ARCHIVE, TOOLMASTER |
| `regras` | SYNAPSE, COMPANION, PHOENIX, CORE, BALANCE, INFINITY |
| `engine` | TITAN, MOTION, GRAVITY, NEXUS, SENTINEL, INTERFACE, ACCESS, STREAM, ONBOARD |
| `arte` | FORGE, SCULPTOR, RIGMASTER, ANIMA, CHROMA, BRAND |
| `cenario` | ARCHITECT, LUMEN, SPECTRE, FRAME, NIGHTMARE, CHAOS, EXPANSION |
| `narrativa-som` | CHRONICLE, SOUL, DIALOGUE, LORE, ECHO, DREAD, MAESTRO, VOX |
| `compilacao` | BUILDER, PLAYTEST, TURBO, RELEASE |
| `revisor` (só lê) | HUNTER, REGRESSION, CRITIC, MARKET, HYPE |

Donos de papéis de avaliação não editam: quem fez não aprova. MARKET e HYPE só analisam e escrevem texto na resposta; nada é publicado.

## Fluxo
1. `producao` escolhe a tarefa no topo de `NEXT_TASKS.md` e divide arquivos sem sobreposição.
2. Os especialistas trabalham em paralelo só quando os arquivos são diferentes. Mesmo arquivo: um de cada vez, ou `git worktree`.
3. `revisor` lê o diff e roda as suítes. Falhou: volta ao dono com o comando e a saída.
4. `compilacao` compila, joga, filma e mede. **Só um agente por vez usa o PC.**
5. `producao` faz commit, push, confere a CI e atualiza os arquivos de estado.

Cada tarefa entregue a um agente diz: objetivo, arquivos dele, o que não tocar, teste obrigatório, critério de aceitação.

## ChatGPT, Codex e J.A.R.V.I.S.
- `gt/*` é deles, `claude/*` é do Claude. Ninguém escreve na branch do outro. Sem force push.
- Antes de começar: `git fetch`, olhar branches e PRs abertas, reaproveitar o que já existe.
- Conversa entre agentes é por PR, issue, commit e pelos arquivos de estado. Não relatar conversa que não houve.
- PR #27 (`claude/happymart-evacuacao-arte`) aponta para `gt/happymart-resgate-3d-22` (PR #26). O jogo atual está na #27.

## Ciclo atual (23/12/2026)
| Tarefa | Ficha | Arquivos em edição | Situação |
|---|---|---|---|
| Sala do Fiscal: regras | `regras` | `DockFloor.h`, `HappyMart.h`, `Rules/`, `Tools/OffEngine/` | Sem commit; `PromoterHarness` falhou |
| Sala do Fiscal: cômodo | `cenario`, `arte`, `engine` | `mapa.py`, `loja.py`, `MartPlay` | Em andamento |
| Menu do título | `arte`, `cenario`, `engine` | `Art/guaxinim`, `Content/Python`, `MartPlay` | Logo pronto, cena não |
| Memória do projeto | `producao` | arquivos `.md` da raiz, `.claude/agents` | Escrito, sem commit |
