# DEU BICHO!: guia para retomar o trabalho

Autor: Gabriel Teodoro, GATEON Games. Repositório: GabrielTeodoro7/Deu-Bicho. Trabalho em pt-BR.
Leia antes de mexer: [DEVELOPMENT_STATE.md](DEVELOPMENT_STATE.md) (o que existe), [NEXT_TASKS.md](NEXT_TASKS.md) (o que fazer), [AGENTS.md](AGENTS.md) (quem faz).
Substitui o `CLAUDE.md` da PR #12, de quando não havia engine. O conceito e as regras dele continuam aqui.

## Conceito (não muda sem o autor)
Furto cooperativo de 1 a 4 guaxinins, terror com humor. O primeiro roubo é só para alimentar as famílias. Primeira pessoa com lanterna, terceira pessoa na captura. Quem joga só tem parceiros da máquina. Detalhes em [GAME_DESIGN.md](GAME_DESIGN.md).

## Regras do autor
- Só este repositório. Sem force push, sem reescrever histórico, sem apagar branches. `gt/*` é do ChatGPT/J.A.R.V.I.S.; o Claude usa `claude/*`.
- Sem compras, créditos, assinaturas ou serviços pagos. Sem enviar código a serviços externos. Sem publicar.
- **Não inventar progresso**: nada de `.uasset` falso, porcentagem arbitrária, teste não feito ou arte conceitual apresentada como jogo.
- Diga sempre qual é o caso: escrito, testado fora da engine, compilado, visto na engine, testado em rede real.
- Um ciclo só conta com commit confirmado no remoto. Commits em nome do Gabriel (o git já está configurado).
- Perguntar só se a decisão mudar identidade, história, orçamento, segurança ou escopo, ou não puder ser desfeita.
- UAC, firewall, licenças e janelas de administrador: quem clica é o Gabriel. Não controlar o PC com VALORANT aberto.
- Nenhum segredo no Git. O `DefaultEngine.ini` do PC tem uma chave que não pode vir para cá, e o daqui não pode ir por cima do dele.

## Engine e ferramentas
Unreal **5.9**, C++ (os pedidos escritos antes de 22/12/2026 dizem 5.5; assets da 5.9 não abrem na 5.5). Sem Blender: a arte sai de `Art/guaxinim` em Python. `Modelos/` (GLB e WAV) fica fora do Git.

## Onde está cada coisa
| Parte | Lugar |
|---|---|
| Regras, sem engine | `Source/DeuBicho/Public/*.h` e `Public/Rules/` |
| Autoridade do servidor, `View` replicado, bots | `HappyMartState` |
| Título, menus, HUD, palco, monstros na tela | `MartPlay` |
| Corpo, física, carrinhos, voz | `MartRaccoon` |
| Planta do mercado (17x11 células de 2 m) | `DockFloor.h`; `mapa.py` lê a mesma grade |
| Mapa, empacotamento, autoteste | `Content/Python/` |
| Testes fora da engine | `Tools/OffEngine/` |
| História e monstros | `HISTORIA.md`, `MONSTROS.md` |

O cliente só manda comandos; o servidor valida. `AMartStage` só mostra o `View`. Sorteios usam semente.

## Testes fora da engine
```sh
bash Tools/OffEngine/run.sh                 # todas as suítes, uns 2 min
SANITIZE=1 bash Tools/OffEngine/run.sh      # uns 5 min, em segundo plano
python3 Tools/OffEngine/mutations.py        # também roda na CI
```
Um teste que falha não se afrouxa para passar: explique o número.

## Ciclo no PC
1. Edite aqui, copie para `<pasta do projeto>` pela ponte de arquivos, conferindo a data do destino antes de gravar.
2. Se estiver jogando: `Shift+F1` solta o mouse, **pare o Play**, e só depois `QUIT_EDITOR` na caixa Cmd.
3. Para obrigar a recompilar, grave `Binaries/Win64/UnrealEditor.modules` com `"BuildId": "0"` (o mesmo número de antes não recompila); ao abrir o projeto, aceite "Missing modules". Uns 75 s.
4. Leia `Saved/Logs/DeuBicho.log`: precisa de `Result: Succeeded` e nenhum erro.
5. Mudou arte, som, material ou mapa: `py mapa.py` (uns 2 min). Fotos em `Saved/Screenshots/WindowsEditor/mapa_*.png`.
6. Play. Console: `Noite N`, `Ir X Y`, `Olhar pitch yaw`, `Piloto`, `Filmar`, `Presagio 0-5`, `Susto 1-39` (`Susto 0` lista no log), `Mesa comida`, `Cena 0-6`. Olhe o filme ou a foto antes de dizer que ficou bom.
7. `py empacotar.py` (3 a 5 min, `Saved/empacotar.log`) gera `Saved/Jogo/Windows/DeuBicho.exe`. Depois `py testar_exe.py` (150 s, mede FPS) e, se mexeu em rede, `py testar_rede.py`.
8. Commit, push, CI verde, PR #27 atualizada, `DEVELOPMENT_STATE.md` e `NEXT_TASKS.md` atualizados. Deixe o editor em `Noite 1`.

## Armadilhas já pagas
- Fechar o editor sem parar o Play derruba o editor e tranca a DLL ("could not be compiled"). Tentar de novo resolve.
- Variável local com nome de membro da classe é **erro** no MSVC (C4457/C4458). O g++ não avisa.
- `mapa.py` guarda materiais pelo nome: mudou o material, mude o nome.
- Exposição é manual (bias 6.1): brilho de 9 a 11 já parece branco, 14 é lâmpada.
- Modelos saem do Python em metros com a frente em −Y e viram +Y na Unreal.
- Célula para o mundo: `x*200-1600`, `y*200-1000`.
- Parede fina entre células: use `FFloor::Pass(a,b)`, não só `Open(b)`, senão alguém atravessa.
- Não tire captura da tela enquanto o executável filma: minimizar a janela já causou queda no D3D12.
- `gh`: o GraphQL está bloqueado; use `gh api repos/...`.
