# Pedidos do autor, conferidos no código

24/12/2026, sobre os commits `23e08d2` (CI verde) e `d17ad6f`, e os arquivos em edição nesta manhã. Fontes: Plano Mestre (24/12), Arte Completa, os dois Kits (idênticos), V9, Master Protocol, Operação Pesadelo, Noite de Compras e os outros oito textos enviados desde 14/12.

**Situação**, em ordem: planejado, em edição, escrito, fora da engine (testado sem a Unreal), compilado, visto na Unreal, em rede. "Visto" vem do registro do commit ou de foto do jogo; a Unreal não foi aberta para esta conferência.
**Compilação:** `2b0eea7` e `23e08d2` foram enviados sem compilar. `d17ad6f` (hoje, 9h29) registra compilação na 5.9, mas só fala do pelo: falta confirmar que os filmes e as regras de `23e08d2` estavam na cópia do PC. Até lá, seguem como fora da engine.

## Pedido por pedido
| Pedido | Situação real | Prova | Dono | Próxima ação |
|---|---|---|---|---|
| Quatro guaxinins diferentes | Visto parado no título, antes da mudança do boné. Olho saltado e pelo espetado, que o autor pediu para evitar | `bichos.py`; foto do título de 23/12 14h13 | arte | Refazer rosto e pelo, comparar com `02_Equipe` |
| 15 expressões, piscar, olhos, sobrancelha, orelha | Fora da engine (`FaceHarness` passa); ligação com o corpo em edição. Os GLB da pasta de saída só têm `queixo` | `MartFace.h`, `UMartAnim` | arte, engine | Exportar com os ossos novos e ver no jogo |
| Pelo macio, com vento e chuva | Teste visto na Unreal em `d17ad6f`: 196 mil fios na Sneaky **antiga**. Não está ligado ao jogo; vento e chuva: planejado | `MartFur.cpp`, `prova.py` | arte, engine | Medir FPS com os quatro antes de adotar |
| Boca acompanha a voz | Visto como abre e fecha. Visemas: planejado | `MartRaccoon.cpp`, `queixo` | engine | Manter por volume na demonstração |
| Vozes refeitas, uma por personagem | Hoje 138 falas no commit e 143 em edição, do conjunto V9. As novas não existem | `Rules/Voices.h`, `CinemaHarness` | narrativa-som | Cena comparativa de 30 s, ouvir, só depois trocar |
| Menu 3D animado | Versão antiga vista, com o Fiscal longe. Ciclo novo de 20 s em edição, ainda não montado na Unreal | `titulo.py` (`MENU`), `menu_clipes.py` | cenario, engine | Montar, filmar um ciclo inteiro, 16:9 e ultrawide |
| Itens do menu (campanha, amigos, personalização, extras, créditos) | Compilado: 7 botões. Rever filmes fica na pausa. Faltam nova campanha, personalização e créditos | `AMartHUD`, `Buttons` | engine | Lista à esquerda, com os ícones do autor |
| Abertura, entrada, fuga, volta para casa, gancho do Dom | Fora da engine (abertura de 242 s, entrada de 53 s). Um filme rodou na Unreal em `f785573`; a versão atual não | `Rules/Cinema.h`, `MartFilm.cpp` | narrativa-som, engine | Ver os cinco do começo ao fim |
| Estacionamento, van, prontidão, conversa | Compilado, nunca visto. 16 falas sem gravação | `Rules/Lobby.h`, `MartYard.cpp` | engine | Jogar da van até a porta |
| Fiscal assustador, com estados de rosto | Visto na versão antiga; remodelagem em edição | `fiscal.py`, `fiscal_clipes.py` | arte | Foto de perto, antes e depois |
| Captura com corrente, mão que não flutua | Corrente no arrasto vista (`8e855b8`). Curva, porta e rede: não conferidas | `AMartRaccoon::Pull`, `AMartStage::Rattle` | engine | Filmar o arrasto do golpe à jaula |
| Três variações de captura | Compilado | `AMartStage::Scare` | engine | Ver as três |
| Jaula perigosa e justa, Sala do Fiscal | Sala e jaula vistas; provocação e batida na grade só fora da engine | `CageHarness`, `HappyMart.h` | regras | Ver o Fiscal voltar à jaula |
| Lanterna só ofusca no rosto, com resistência | Fora da engine; compilado antes das últimas ligações | `TorchHarness`, `HappyMart::Glare` | regras, engine | Rosto, costas e parede, na Unreal |
| Bateria e modo de emergência da lanterna | Só o feixe forte esquenta; não há bateria | `ModeInfo::battery` | regras | Depois da demonstração |
| Sustos (12 pedidos) e Bicho Director | Fora da engine e compilado: 14 sustos, 10 eventos. Nunca vistos | `Rules/Scares.h`, `Rules/Director.h` | regras, engine | `Susto 1-14` e `Evento 1-10` |
| Validar os cinco monstros antes de criar outros | Vistos um a um em 23/12; Pendurado com a lanterna não provado | `Butcher`, `Mannequin`, `Promoter`, `Dangler` | compilacao | Uma ficha por monstro: aviso, ataque, fuga |
| O Imitador | Fora da engine e compilado como **evento** (não pisca, a luz desmascara). Não fala nem responde | `AHappyMartState::Shadow` | regras | Virar criatura depois dos cinco |
| Operadora, Repositor, Espelho, Criança, Mascote, Carrinho Vermelho, Gerente | Planejado. Sem código | nenhum | regras | Não começar |
| Carrinho com física, entrar, impulso | Visto. Bots não usam | `AMartProp` | engine | Conferir na noite 1 |
| Física por produto (ovo, óleo, farinha, melancia) | Planejado. Todo produto pesa .8 kg e nenhum quebra | `AMartProp::OnRep_Kind` | regras, engine | Começar por 4 produtos |
| Bolo da Volta | Planejado. Sem código | nenhum | regras | Depois da física |
| O jogador tropeça; prateleira tomba | Planejado. Só o Fiscal cai com carrinho | `HappyMart::Trip` | regras, engine | Depois da demonstração |
| Cupom da vergonha | Fora da engine e compilado como Relatório: 9 títulos e 11 conquistas, com números reais. Falta prejuízo e salvar imagem | `Rules/Disaster.h` | regras, engine | Vestir de cupom e salvar PNG |
| Replay das câmeras | Planejado | nenhum | engine | Depois da demonstração |
| Bots com ordens e resgate | Visto; simulação grande passa | `BuddyHarness` | regras | Usar carrinho, depois |
| Multiplayer | Duas cópias no mesmo PC, em rede, **antes** do estacionamento e dos filmes. Três, quatro e outro PC: nunca | `testar_rede.py` | compilacao | Repetir com o código atual |
| Reconexão; bot assume quem caiu | Volta escrita; quem sai deixa o corpo parado. Regra de 15 s até a jaula em edição | `Rejoin`, `HeistSessionHarness` | engine, regras | Provar em duas cópias |
| Voz por proximidade | Escrita com abafamento por parede, liga e desliga, grito chama o Fiscal. Sem apertar para falar, silenciar pessoa ou rádio | `UVOIPTalker`, `ServerSpeak` | engine | Testar entre dois PCs |
| Toca | Anda-se num trecho dela (compilado, não visto): família, quadro, despensa, roupa, modo. Sem costura, fotos ou oficina | `AMartController::Home` | engine | Ver; ampliar depois |
| Campanha, dívida, quatro finais | Fora da engine; um final visto. Capítulos 2 a 7 no mesmo mapa | `CampaignHarness` | regras | Não abrir mapa novo ainda |
| Modos | Compilados quatro. "Pesadelo" não existe. Na simulação da noite 1, equipe com 3 bots perde mais que quem vai sozinho no Difícil e na Black Friday | `ModeHarness` | regras | Fazer a equipe compensar |
| Acessibilidade | Compilado: controle, legenda em 3 tamanhos, clarões, câmera calma. Falta trocar teclas, volumes separados, legenda de sons, daltonismo | `AMartController::Menu` | engine | Volumes e teclas primeiro |
| Passos por superfície, trilha, silêncio | Piso e grade; o resto escrito e nunca ouvido por alguém | `PassoPiso`, `PassoGrade` | narrativa-som | O autor ouvir |
| 60 FPS em 1080p, 1% low | Só medido em 1280x720 (média 70, mínimo 49) em `a4ea489` | `testar_exe.py` | compilacao | Medir de novo em 1080p |
| Personalização, dança comprada, van que evolui | Planejado | nenhum | arte | Depois |
| Mercadinho da Esquina e Cliente das 23h | Planejado | `HISTORIA.md` | cenario | Só depois das travas abaixo |

## Pedidos em conflito: vale o mais recente
| Assunto | O que foi pedido | Vale |
|---|---|---|
| Vozes | Kit: "não gere novas vozes". Plano Mestre: ElevenLabs só para consertar. Depois: refazer todas | **Refazer todas**, uma voz fixa, nítida e com personalidade por personagem. V9 vira referência de texto. Sem clone, sem gasto novo sem autorização |
| Ciclo do menu | Kit 12 s, Arte Completa 20 s, Plano Mestre 20 a 30 s | **20 s**: cabe nos dois últimos e já é o que está em edição |
| Sparky | Textos antigos sem gênero claro | **Rapaz jovem**, voz masculina leve |
| Sneaky e Chonky | Master: Chonky de verde e óculos, Sneaky de boné amarelo. Noite de Compras: Sneaky "malandro" | **Chonky de amarelo, homem. Sneaky de verde e óculos, mulher** |
| Fiscal no menu | `GAME_DESIGN.md`: vulto no vidro. Kit, Arte e Plano: perto, sobre o carrinho | **Perto**, no terço direito |
| Formato do menu | Hoje faixa de ícones embaixo | **Lista à esquerda**; criar e entrar em sala dentro de Jogar com amigos |
| Novas criaturas | Imitador "prioridade alta" e "antes, valide os cinco" | **Cinco primeiro**, depois o Imitador |
| Campanha | Master: 7 capítulos, centro de distribuição no 2 | **8 capítulos e 4 finais**; o 2 é o Mercadinho |
| Câmera | Texto do vídeo de 22/12: terceira pessoa | **Primeira pessoa com lanterna**, terceira na captura |
| Engine e arte | Textos dizem 5.5 e Blender | **5.9**, arte em Python |
| Pesadelo | Plano o lista como modo que já existe | Não existe. **Perguntar ao autor**: modo novo ou outro nome do Difícil |

## Documentação que não bate com o código
- `DEVELOPMENT_STATE.md`, `NEXT_TASKS.md` e `KNOWN_ISSUES.md` paravam em `a4ea489`: diziam que faltavam controle, dificuldade, legenda ajustável, toca andável e a Sala do Fiscal. Corrigidos hoje.
- `AGENTS.md`: a tabela "Ciclo atual" ainda é de 23/12.
- `HISTORIA.md` e `MONSTROS.md`: dizem "quatro monstros" e que Black Friday está guardada. São cinco, e o modo existe.
- `GAME_DESIGN.md`: ainda põe o vulto no vidro do título.
- `Docs/HappyMart.md`: diz que a ponte não compilou e que não há campanha salva nem voz.
- PR #27: o texto diz que a toca é só cenário e não cita estacionamento, filmes e modos.
- Erro de código, não de texto: nos filmes, a legenda de **Chonky sai verde e a de Sneaky amarela** (`Ink4` em `MartPlay.cpp`). O relatório e a lista da equipe usam as cores certas.

## As próximas 10 entregas, até a demonstração jogável
Cada uma fecha com compilação, foto ou filme do jogo, commit, CI verde e estado atualizado.
1. **Base compilada.** Juntar a rodada de hoje, compilar na 5.9, noite 1 sem erro no log.
2. **Rosto e corpo dos quatro.** Ossos novos, olhos no lugar, pelo macio, reconhecíveis pela silhueta.
3. **O Fiscal.** Modelo novo, rosto que muda, corrente e mão presas do golpe à jaula.
4. **Menu de 20 s.** Lista à esquerda, ciclo sem emenda, teclado, mouse e controle.
5. **Vozes novas.** Cena de 30 s aprovada pelo autor, depois a troca das falas e das durações.
6. **Episódio 1 inteiro.** Cozinha, van, estacionamento, entrada, fuga e volta, sem tela presa.
7. **Noite 1 provada.** Luz no rosto, jaula, resgate, sustos e os cinco monstros, um filme de cada.
8. **Rede.** Duas cópias com o código atual, cair e voltar; bot assume quem caiu, como o autor pediu avaliar. Dois PCs com o Gabriel.
9. **Conforto e cupom.** Volumes separados, trocar teclas, legenda de sons, cor certa na legenda, cupom em PNG.
10. **Demonstração.** Executável de 10 a 15 minutos, média, mínimo e 1% low em 1080p, licenças de som e voz, alguém de fora jogando.

A Fase 3 do plano (física, bolo, Imitador, replay) fica logo depois, menos o cupom, que quase já existe. Se o autor quiser algo dela na demonstração, o primeiro é a física de quatro produtos.

## Os 7 itens antes de novos mapas
Lista do autor na mensagem de 24/12, 08:56. Nenhum foi entregue ainda.
1. Video real do menu animado.
2. Apresentacao individual dos quatro personagens em movimento.
3. Uma perseguicao completa pelo Fiscal.
4. Demonstracao das expressoes faciais.
5. Uma partida cooperativa.
6. Comparacao visual entre as referencias e o resultado na Unreal.
7. Relatorio das diferencas que ainda precisam ser corrigidas.
