"""Run with python3 Tools/OffEngine/mutations.py. Never write to production sources."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess as sp
import shutil
base=Path(__file__).resolve().parents[2]
src=base/'Source/DeuBicho'
tests=base/'Tools/OffEngine'
for file,old,new,case in [
    ('Rules/ExtractionHold','reset(); crew_ = crew;', 'reset(); crew_ = crew; return false;', 'HeistSession'),
    ('Rules/RespawnSelection','!= 1) continue;', '== 0) continue;', 'HappyMart'),
    ('HeistSession','if (Bags[m].bCarryingHeavy) Drop(m);','Drop(m);','HeistSession'),
    ('HeistSession','if (t.helper>=0 || !Rescuable(t))','if (!Rescuable(t))','HeistSession'),
    ('HeistSession','if (!mask || !Evidence ||','if (!mask ||','HeistSession'),
    ('HeistSession','t.prison=prison;', 't.prison=0;', 'HeistSession'),
    ('HeistSession','if (Emergency) Score/=2;', 'if (Emergency) Score*=1;', 'HeistSession'),
    ('HeistSession','(1u<<i)|(1u<<friendly)', '(1u<<i)', 'HeistSession'),
    ('HeistSession','{ Collect(i); continue; }','{ Die(i); continue; }','HeistSession'),
    ('HeistSession','(Cage<0 || t.state!=S::Captured) && ','','HeistSession'),
    ('HappyMart','const Dock::FFloor mine=Around(gate);','const Dock::FFloor mine=floor;','HappyMart'),
    ('HeistSession','escaped==Humans && !carried', 'escaped==Humans', 'HeistSession'),
    ('Rules/Limbs','pass<6','pass<0','Limbs')]:
    with TemporaryDirectory() as tmp:
        root=Path(tmp)
        shutil.copytree(src/'Public',root/'include')
        path=root/'include'/(file+'.h')
        code=path.read_text()
        assert code.count(old)==1,old
        path.write_text(code.replace(old,new))
        sp.run(['g++','-std=c++17','-I'+str(root/'include'),'-I'+str(tests/'shim'),
                str(src/'Private/HeistRules.cpp'),str(tests/(case+'Harness.cpp')),'-o',str(root/'test')],check=True)
        r=sp.run([str(root/'test')],cwd=root,capture_output=True)
        assert r.returncode in (1,-6), ('survived or crashed',old,r.returncode)
        print('detected',old,flush=True)
