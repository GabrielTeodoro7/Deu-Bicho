# DEU BICHO!
Terror cooperativo de furto, de 1 a 4 guaxinins. O mercado fechou às 23h. Alguém ficou.

GATEON Games, por Gabriel Teodoro. Unreal Engine 5.9, C++.

## Abrir
1. Os modelos e sons ficam em `Modelos/`, fora do Git. Os geradores estão em `Art/guaxinim`.
2. Abra `DeuBicho.uproject` e aceite recompilar.
3. No editor, `py mapa.py` importa tudo e monta o mercado. `py empacotar.py` gera o executável em `Saved/Jogo`.

## Teclas
| | |
|---|---|
| WASD, Shift, C, Espaço | andar, correr, agachar, pular |
| E | usar, pegar, entregar, entrar no armário, provar a amostra |
| F | lanterna, levantar um amigo, abrir a jaula |
| Clique, Q | arremessar, largar a comida |
| R, T | empurrar o carrinho, entrar nele (W dá impulso) |
| V | primeira ou terceira pessoa |
| 1 a 6, 0 | ordens aos parceiros: comigo, esperem, escondam, comida, ajudem, doca, livres |
| X, H, G, B | debater-se ou usar kit, gritar por ajuda, carregar, fuga de emergência |

## Jogar com amigos
No título, **H** abre a sala e mostra o endereço; os outros apertam **J** e digitam. Vale na mesma rede ou pela internet com uma VPN como o Radmin. Quem chega atrasado entra no lugar de um parceiro. **Esc** abre pausa, volume, sensibilidade, campo de visão e gráficos.

## Testar pelo console
`Noite N`, `Ir X Y`, `Olhar pitch yaw`, `Piloto` (o jogo se joga), `Filmar` (grava em `Saved/Filme0.mjpeg`), `Presagio 0-5` (5 chama o Pendurado), `Mesa comida`, `Cena 0-6`.

## Regras sem a engine
`bash Tools/OffEngine/run.sh` compila e testa todas as regras do jogo com g++. No editor, `py testar_exe.py` joga sozinho e `py testar_rede.py` abre duas cópias e joga pela rede.

Leia também [HISTORIA.md](HISTORIA.md) e [MONSTROS.md](MONSTROS.md).
