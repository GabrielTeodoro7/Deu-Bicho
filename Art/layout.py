"""Run from the repository root with blender -b HappyMart.blend -P Art/layout.py -- output_directory"""
import bpy as b, re, sys, math
from pathlib import Path
from mathutils import Vector
out=Path(sys.argv[-1]).resolve()
floor=Path('Source/DeuBicho/Public/DockFloor.h').read_text()
rows=re.findall(r'"([.H#MLE]{17})"',floor)
assert len(rows)==11
sc=b.context.scene
templates={o.name[3:]:o for o in sc.objects if o.name.startswith('SM_') and '.' not in o.name}
old=list(sc.objects)
def put(name,x,y,z=0,rot=0,scale=1):
    source=templates[name]
    o=b.data.objects.new('HM_'+name,source.data);sc.collection.objects.link(o)
    o.location=(x,y,z);o.rotation_euler.z=rot;o.scale=(scale,)*3
    return o
def slab(p,size,m):
    b.ops.mesh.primitive_cube_add(size=1,location=p)
    o=b.context.object;o.dimensions=size;o.data.materials.append(b.data.materials[m])
    return o
def area(p,t,col,power,size=5):
    b.ops.object.light_add(type='AREA',location=p)
    o=b.context.object;o.data.energy=power;o.data.size=size;o.data.color=col
    o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
for j,row in enumerate(rows):
    for i,c in enumerate(row):
        x,y=i*2-16,10-j*2
        slab((x,y,-.076),(1.99,1.99,.15),'Steel' if c=='M' else 'Wet terrazzo')
        if c=='#':
            for s in [-1,1]:put('Gondola',x,y+s*.33,0,0 if s<0 else math.pi)
        if c=='H': put('Caixa01',x,y+.56)
        if c=='E': put('Palete',x,y);put('Caixote',x-.22,y,.16)
        if c=='L': put('Caixote' if i==8 else 'Xepa' if i%2 else 'Lata',x,y)
put('TerminalSeguranca',-8,-5.38);put('BalcaoRetorno',8,-5.38)
put('Gerador',0,2.57);put('Disjuntor',0,2.51,1.37)
put('Camera',0,2.5,2.11);put('Confinamento',16,10)
put('Fusivel',14,0);put('Maleta',-8,2)
slab((0,11.1,1.78),(34,.2,3.56),'Denim')
for s in [-1,1]:slab((s*17.12,0,1.78),(.24,22,3.56),'Denim')
for x in [-12,-7,2,7,12]:put('EstanteEstoque',x,10.43)
for x in [-12,0,12]:
    for y in [-7,0,7]:area((x,y,5.44),(x,y,0),(.42,.76,1),530,6)
slab((0,-11.2,3.86),(34.5,.6,2.38),'Uniform')
slab((0,-11.55,2.85),(34.55,.21,.225),'Chilli')
slab((0,-11.57,4.97),(34.55,.23,.098),'Strip')
for x in range(-16,17,2):
    if x in [-14,0]:put('Porta',x,-11.4,0,0,1.08)
    else:
        slab((x,-11.1,1.35),(2,.27,2.7),'Denim')
        slab((x,-11.25,1.24),(1.887,.07,2.18),'Ink')
        slab((x,-11.31,.57),(1.87,.05,.19),'Chilli')
        if x%4==0:put('FaixaOfertas',x,-11.35,1.74,0,.73)
    put('Baliza',x+.88,-12.388)
put('Letreiro',0,-11.69,3.89,0,2.16)
put('Reservatorio',8,-10.02,5.04)
put('Caminhao',-7,-15,0,-.39)
put('Carrinho',4,-14,0,.52)
for j in range(4):put('Cesto',-2.6,-12.44,j*.149)
slab((0,-21,-.103),(60,20,.2),'Wet terrazzo')
for j in range(-5,6):slab((j*3.68,-18,.002),(.079,5,.005),'Oat')
for i in [-10,-5,0,5,10]:
    area((i,-13,3.8),(i,-11,2.9),(1,.38,.13),125,3)
    area((i,-11.72,2.65),(i,-13,0),(1,.22,.071),213,3)
area((6,-19,9),(0,-11,2),(.25,.54,1),2130,10)
area((-8,-20,7),(-7,-14,1),(.36,.63,1),1431,6)
for o in old:b.data.objects.remove(o,do_unlink=True)
sc.world.color=(.008,.019,.045)
b.ops.object.camera_add(location=(5,-30,1.91))
sc.camera=b.context.object
def shot(p,target,focal,name):
    cam=sc.camera;cam.location=p;cam.data.lens=focal
    cam.rotation_euler=(Vector(target)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=str(out/(name+'.png'))
    b.ops.render.render(write_still=True)
sc.cycles.samples=12;sc.render.resolution_x=1520;sc.render.resolution_y=855
shot((5,-30,1.91),(0,-11.45,2.5),36,'Fachada')
b.ops.wm.save_as_mainfile(filepath=str(out/'Planta.blend'),compress=True)
shot((17,-31,36),(0,-1,0),38,'Planta')
