# Problemas conhecidos

Código de referência: `d17ad6f`, 24/12/2026.

## Do jogo
| Problema | Efeito | Situação |
|---|---|---|
| Não há registro de que os filmes e regras de `2b0eea7` e `23e08d2` entraram na compilação de hoje | Pode haver erro que só o MSVC acusa | Primeira tarefa |
| Olho saltado e pelo espetado nos quatro | Longe da referência do autor | Remodelagem em edição |
| Os GLB não têm ossos de rosto | As expressões não aparecem | Falta exportar |
| Vozes atuais mudam de timbre e ritmo | O autor mandou refazer todas | A fazer |
| 16 falas do estacionamento sem gravação | Tocam o som inventado | Com as vozes novas |
| Legenda dos filmes: Chonky verde, Sneaky amarela | Cor trocada com a do personagem | `Ink4` em `MartPlay.cpp`, dono `engine` |
| Todo produto pesa .8 kg e nenhum quebra | Física igual para tudo | Depois da demonstração |
| Capítulos 2 a 7 acontecem todos no HappyMart | Escolhas desses capítulos são só texto | Falta |
| Quem sai da sala deixa o guaxinim parado | Ninguém assume até ele voltar | Regra nova em edição |
| Reconexão usa a identidade de rede | Sem identidade válida, vale o primeiro lugar vago | Escrito, sem teste entre duas máquinas |
| Espectador não escolhe quem ver | Vê o primeiro amigo ainda em jogo | Falta |
| Um só volume para tudo | Não dá para baixar a música e manter as falas | Falta |
| A pausa não para o mercado numa sala | É proposital, mas pode confundir | A tela avisa |
| O Pendurado e a lanterna | A fuga não ficou provada na engine | Reverificar |
| Na noite 1 simulada, 3 bots ganham menos que um guaxinim sozinho: Difícil 76 contra 89 de 128, Black Friday 42 contra 62 | O autor pediu que jogar em equipe compense | Dono `regras` |
| Sozinho na noite 3 ganha 14 de 48; com 3 bots, 36 de 48 | Pode estar dura demais sem bots | Confirmar com gente |

## Nunca verificado
- Estacionamento, toca andável, sustos, eventos, relatório e a versão atual dos filmes dentro da engine.
- Rede depois do estacionamento e dos filmes; duas máquinas; voz entre pessoas; mais de dois humanos.
- Sons ouvidos por alguém, dificuldade com gente jogando.
- Três dos quatro finais dentro da engine.
- FPS em 1080p, 1% low e qualquer FPS depois de `a4ea489`.

## Do ambiente
- `Modelos/` não está no Git: um clone novo não monta o mapa sem gerar ou copiar esses arquivos.
- A CI testa as regras, mas não compila a Unreal.
- Todas as PRs abertas são rascunho e estão empilhadas; `main` não contém o jogo.
