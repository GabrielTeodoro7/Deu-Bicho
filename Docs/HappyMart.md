# DEU BICHO! • HappyMart, Doca 07

Gabriel Teodoro | GATEON Games

O caixa registrou uma compra depois de a loja fechar. Copie a fita na segurança e leve comida até a doca. O terminal desliga as câmeras. Se acabar a energia antes, volte ao gerador. O balcão de Achados e Perdidos devolve um companheiro morto por missão, consome o fusível e apaga a loja. A fuga de emergência aceita sobreviventes sem energia, exige a fita e a comida, reduz os pontos pela metade e desconta os abandonados.

## Executar sem Unreal

Use Bash e g++ com C++17. A primeira sessão abaixo usa a semente 0. Sem argumentos a semente vem do sistema. O segundo argumento escolhe de 1 a 4 guaxinins no mesmo terminal. Cada linha avança meio segundo. Não há conexão de rede nesse modo.

```sh
bash Tools/OffEngine/play.sh 0 1
bash Tools/OffEngine/run.sh
SANITIZE=1 bash Tools/OffEngine/run.sh
bash Prototypes/Doca/check.sh
python3 Tools/OffEngine/mutations.py
```

Para uma partida solo agache com zd, zs, za ou zw e espere um comando ponto entre passos. A fita e uma lata dividem a célula S. Interaja duas vezes. Use a saída E para entregar e espere três segundos sem perseguição. O limite da partida é de quinze minutos simulados.

## Regras e origem

A sessão de 0d469c3 continua usando LootRegistry, LootBag e LootInteraction. A carga pesada ocupa as mãos. As peças leves ficam na mochila. A simulação tem um escritor e uma fila implícita na thread do jogo. As disputas locais são comandos sequenciais concorrendo pelo mesmo recurso.

| Regra em uso | Decisão |
| --- | --- |
| Rules/ExtractionHold.h | Segundos, máscara de identidade, contagem desde o primeiro intervalo válido. A fachada do protótipo inclui este mesmo arquivo. Só a sessão encerra a rodada. |
| HeistSession.h | Um socorrista por alvo, um alvo por socorrista. Revalidações a cada 50 ms. Sangramento vence empate. Ping por jogador com espera de 2 s e duração de 8 s. |
| Rules/RespawnSelection.h | Rejeita IDs repetidos mesmo se um registro for inseguro. Ordenação antes do sorteio. |
| HappyMart.h | Reúne SprintStamina, PowerGrid, DockFloor e FiscalAlert. O Fiscal segue uma pista por vez. Atenuação aproximada por estante ou porta. A perseguição interrompe a extração em toda a loja. |

O código histórico nas branches de origem foi preservado. A migração substitui os caminhos de execução na branch integrada. A revisão de lógica descreve a versão anterior.

## Ponte Unreal 5.9 em avaliação

O projeto usa a Unreal 5.9 desde 22/12/2026, com Visual Studio 2026 ou 2022 17.14, a carga de jogos em C++ e o SDK do Windows 10.0.26100. Assets salvos na 5.9 não abrem na 5.5.

MartPlay.h traz o modo de jogo, a câmera, o HUD e a apresentação. MartGameMode reúne os jogadores e chama BeginShift, Leave e Rejoin. MartController lê teclado e mouse e envia ServerAct. MartStage só mostra o View. Uso manual da ponte:

Selecione HappyMartState e MartController nas classes de um GameMode de teste. No servidor, após reunir os jogadores, chame BeginShift uma vez com os controladores e a semente. Ligue Logout a Leave e o retorno autenticado a Rejoin. Sem ID de rede válido a reconexão é recusada. O controlador proprietário envia ServerAct com o comando, alvo e postura (0 agachado, 1 andando, 2 corrida). A assinatura omite a identidade do jogador e o tempo. A interface pode ler View no GameState. Células são índices de linha com largura 17 e espaçamento de 200 cm. As ordens de Status e Outcome estão em HeistSession.h.

A ponte ainda requer compilação UHT, validação dos eventos, input, atores de apresentação, importação de modelos e testes PIE com latência. O protótipo não salva campanha, não usa chat por voz e não possui checkpoints persistentes.

## Arte reproduzível

Com Blender 4.3.2, na raiz do projeto, use um diretório novo de saída.

```sh
blender -b --python-exit-code 1 -P Art/happymart.py -- Saved/Art
blender -b --python-exit-code 1 -P Art/check_models.py -- Saved/Art
blender -b Saved/Art/HappyMart.blend --python-exit-code 1 -P Art/catalog.py -- Saved/Art/Kit.png
blender -b Saved/Art/HappyMart.blend --python-exit-code 1 -P Art/layout.py -- Saved/Art
```

Quatro variações de roupa e equipamento compartilham as proporções do protagonista. Os nomes dos acessórios não definem habilidades. O Fiscal é o primeiro inimigo. A planta extrai os obstáculos da grade C++ e usa uma distribuição ilustrativa para objetos variáveis. Rig rígido e animação de escuta iniciais. Faltam colisões de produção, UVs de textura, LODs, locomoção, captura e gestos de socorro.

## Evidências desta integração

- A rota solo fixa em 256 sementes produziu 76 extrações perfeitas. Ela ignora várias oportunidades de recuperação e não estima a taxa de vitória de pessoas.
- CoopHarness confere posse, estado, vínculos, energia e pontuação em 64 sessões com quatro membros, e disputa do disjuntor no mesmo passo. Os comandos são serializados, sem sockets.
- A verificação de mutações deve detectar as sete alterações em cópias temporárias dos cabeçalhos.
- Ambiente local com LeakSanitizer incompatível com ptrace. ASan e UBSan rodaram com ASAN_OPTIONS=detect_leaks=0. O CI Linux conserva a configuração padrão.
