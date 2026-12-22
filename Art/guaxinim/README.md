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
