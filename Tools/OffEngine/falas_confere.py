#!/usr/bin/env python3
"""Confere Docs/FALAS_NOVAS.md: cada fala cabe na legenda, nenhuma repete uma já escrita, e todo setor da Planta tem o nome com artigo."""
import pathlib, re, sys
root = pathlib.Path(__file__).resolve().parents[2]
doc = (root / "Docs/FALAS_NOVAS.md").read_text(encoding="utf-8")
rules = root / "Source/DeuBicho/Public/Rules"
old = set()
for f in ("Script.h", "Lobby.h", "Voices.h", "Shifts.h"):
    old |= set(re.findall(r'"([^"]{6,})"', (rules / f).read_text(encoding="utf-8-sig")))
lines = re.findall(r'^\| (\w+) \| [^|]+ \| "([^"]+)" \|$', doc, re.M)
assert len(lines) >= 30, len(lines)
who = {"Bandit", "Chonky", "Sneaky", "Sparky", "Loja"}
sectors = re.findall(r'\{"([^"]+)",\d,', (rules / "Planta.h").read_text(encoding="utf-8-sig"))
said = dict(re.findall(r'^\| ([^|]+?) \| ((?:na|no|nas|nos|em) [^|]+?) \|$', doc, re.M))
longest = max(said.values(), key=len)
for w, t in lines:
    assert w in who, w
    full = t.replace("[lugar]", longest)
    assert len(full) <= 90, (len(full), t)
    assert t not in old, ("já existe", t)
assert len({t for _, t in lines}) == len(lines), "fala repetida"
missing = [s for s in sectors if s not in said]
assert not missing, missing
for s, p in said.items():
    assert p.endswith(s), (s, p)
print(f"ok: {len(lines)} falas novas, {len(said)} setores com artigo")
