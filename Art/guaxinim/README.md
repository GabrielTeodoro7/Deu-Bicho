# Guaxinim protagonista (escultura por codigo)

Refeito a partir da folha de personagem do autor. Substitui, como direcao visual, o guaxinim montado com esferas de `Art/happymart.py`.

- `escultura.py` campos de distancia, malha e pelo. `guaxinim.py` o personagem. `cena.py` corredor de previa. `exportar.py` GLB. `trace.c` path tracer usado so para as previas.
- Precisa de gcc, numpy, scipy, scikit-image, opencv-python e Pillow. Sem Blender.

```sh
python3 exportar.py Guaxinim_LOD0.glb 1.5 .3     # LOD1: 3 .1    (LOD2 5 0 ainda fura o bone: casca fina demais)
python3 cena.py heroi.png 1500 1000 9 1 1 1      # largura altura amostras qualidade densidade semente
```

Estado: malha estatica com cor por vertice, UV por projecao e pelo em mechas de geometria. O GLB foi conferido estruturalmente e reimportado no tracador proprio.
Falta: esqueleto e pesos, blendshapes de expressao, retopologia, UV de textura, colisao, Groom (Alembic) e importacao na Unreal 5.5. As previas nao sao capturas da Unreal.
O vulto do Fiscal em `cena.py` e so silhueta de composicao.

## O Fiscal e os produtos

- `fiscal.py` escultura, `esqueleto.py` 41 ossos com pesos suaves, `animar.py` as animacoes Susto (90 quadros a 12/s), Andar e Correr (24/s, no lugar), `exportar_fiscal.py` GLB com pele e animacao, `som.py` trilha sintetizada, `final_video.sh` monta o MP4.
- `produtos.py` 16 marcas inventadas com rotulo em atlas 2048: `python3 produtos.py --glb Produtos.glb`.

A forma: funcionario palido, sorriso humano de ponta a ponta, sem palpebras. A mandibula solta e dedos de outra pessoa saem da garganta.
O GLB passou em checagem estrutural (indices, pesos somando 1, quaternios unitarios). Nao foi aberto no Blender nem importado na Unreal.

## Mapa do HappyMart na Unreal

`python3 loja.py Loja.glb` gera as 55 pecas da loja e `python3 som_jogo.py Modelos` os cinco sons. Coloque `Loja.glb`, `Fiscal.glb` (`python3 exportar_fiscal.py Fiscal.glb 2`), `Guaxinim.glb` e os `.wav` em `Modelos/`, na raiz do projeto, compile o modulo DeuBicho e rode `py mapa.py` no console do editor. O script le a grade de `DockFloor.h` e recria `/Game/Mapas/HappyMart`, apagando o que houver nesse mapa.

Compilado e jogado no editor da Unreal 5.9 em 22/12/2026, com um jogador: andar, perseguicao, golpe, jaula, abrir a jaula, derrota, recomecar e a missao inteira ate a fuga perfeita. Sem teste de partida em rede ou jogo empacotado.
