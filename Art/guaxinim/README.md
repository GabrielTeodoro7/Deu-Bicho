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

## A equipe (Bandit, Chonky, Sneaky, Sparky)

`bichos.py` faz os quatro a partir da tabela `BICHOS`: malha com rosto articulado (40 ossos) e um `.pelo` com os fios para o Groom da Unreal. Precisa de `fast_simplification`.

```sh
python3 bichos.py Sneaky Sneaky.glb 1.5 1            # grava tambem Sneaky.pelo e Sneaky.nomes
python3 bichos.py mede Sneaky.glb medida.png         # silhueta e pontos contra a prancha
python3 bichos.py prova prova.jpg Sneaky.glb 12      # ao lado da prancha
python3 guaxinim_vivo.py base.glb 1.5 1 && python3 atuacao.py base.glb Guaxinim.glb tudo   # Bandit com todos os clipes; depois menu_clipes.py, cabeca.py e Tools/corpo_tabela.py
```

## O Fiscal e os produtos

- `fiscal.py` escultura, `esqueleto.py` 54 ossos com pesos suaves (os 9 da corrente e os 4 do avental ficam no fim), `fiscal_clipes.py` os clipes do menu e a fisica de pano e corrente, `animar.py` as animacoes Susto (90 quadros a 12/s), Andar e Correr (24/s, no lugar), `exportar_fiscal.py` GLB com pele e animacao, `som.py` trilha sintetizada, `final_video.sh` monta o MP4.
- `produtos.py` 16 marcas inventadas com rotulo em atlas 2048: `python3 produtos.py --glb Produtos.glb`.

A forma: funcionario palido, sorriso humano de ponta a ponta, sem palpebras. A mandibula solta e dedos de outra pessoa saem da garganta.
O GLB passou em checagem estrutural (indices, pesos somando 1, quaternios unitarios). Nao foi aberto no Blender nem importado na Unreal.

## Mapa do HappyMart na Unreal

`python3 loja.py Loja.glb` gera as 55 pecas da loja e `python3 som_jogo.py Modelos` os cinco sons. Coloque `Loja.glb`, `Fiscal.glb` (`python3 exportar_fiscal.py Fiscal.glb 1`, com `pip install fast-simplification`), `Guaxinim.glb` e os `.wav` em `Modelos/`, na raiz do projeto, compile o modulo DeuBicho e rode `py mapa.py` no console do editor. O script le a grade de `DockFloor.h` e recria `/Game/Mapas/HappyMart`, apagando o que houver nesse mapa.

Compilado e jogado no editor da Unreal 5.9 em 22/12/2026, com um jogador: andar, perseguicao, golpe, jaula, abrir a jaula, derrota, recomecar e a missao inteira ate a fuga perfeita. Sem teste de partida em rede ou jogo empacotado.

## As criaturas novas
`monstro.py` e a oficina (malha, pesos, cinematica, molas, pendulos, conferencia, GLB) e cada criatura e um arquivo: `python3 m_vigia.py Vigia.glb 1`, e o mesmo para `m_carrinho`, `m_caixa`, `m_ninhada`, `m_faxineiro` e `m_repositor`. Pede `pip install fast-simplification`. Todas trazem os clipes Parado, Andar, Correr, Aviso, Susto, Pegar e Procurar a 30 q/s. Carrinho (dentes, goela, lingua) e Caixa (luz acesa) usam escala de osso para esconder pecas.
