# Problemas conhecidos

Código de referência: `a4ea489`, 23/12/2026.

## Do jogo
| Problema | Efeito | Situação |
|---|---|---|
| A jaula fica no meio do salão | "Não faz sentido", disse o autor | Em correção: Sala do Fiscal |
| Capítulos 2 a 7 acontecem todos no HappyMart | Escolhas desses capítulos são só texto | Falta |
| A toca é só cenário das cenas | Não dá para andar nela | Falta |
| Quem sai da sala deixa o guaxinim parado | Ninguém assume até ele voltar | Falta avaliar em rede real |
| Reconexão usa a identidade de rede | Sem identidade válida, a volta é recusada | Escrito, sem teste entre duas máquinas |
| A pausa não para o mercado numa sala | É proposital, mas pode confundir | A tela avisa |
| O Pendurado e a lanterna | No teste, o Fiscal bateu no mesmo instante; a fuga não ficou provada na engine | Reverificar |

## Nunca verificado
- Duas máquinas diferentes, voz entre pessoas e mais de dois humanos.
- Sons ouvidos por alguém, dificuldade com gente jogando.
- Três dos quatro finais dentro da engine.
- Marcas do chão depois da correção de textos repetidos: compilou, não foi vista de novo.

## Do ambiente
- `Modelos/` não está no Git: um clone novo não monta o mapa sem gerar ou copiar esses arquivos.
- A CI testa as regras, mas não compila a Unreal.
- Todas as PRs abertas são rascunho e estão empilhadas; `main` não contém o jogo.
