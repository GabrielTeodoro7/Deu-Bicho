"""blender -b HappyMart.blend -P Art/catalog.py -- /path/to/Kit.png"""
import bpy as b,sys
from mathutils import Vector
from pathlib import Path
sc=b.context.scene
for o in sc.objects:o.hide_render=True
names=['Caminhao','Reservatorio','Letreiro','Porta','Baliza','Gondola','Carrinho','Cesto','Caixa01','FaixaOfertas','Gerador','Disjuntor','Camera','TerminalSeguranca','Confinamento','EstanteEstoque','Palete','Caixote','Fusivel','BalcaoRetorno','Maleta','Xepa','Lata']
labels=['Caminhão','Reservatório','Letreiro','Porta da doca','Baliza','Gôndola','Carrinho','Cesto','Caixa 01','Ofertas','Gerador','Disjuntor','Câmera','Segurança','Confinamento','Estoque','Palete','Caixote','Fusível','Achados e perdidos','Maleta','Xepa!','Lata']
cam=sc.camera
cam.hide_render=False
cam.location=(0,0,20);cam.rotation_euler=(0,0,0)
cam.data.type='ORTHO';cam.data.ortho_scale=16
def text(p,lab,size):
    d=b.data.curves.new('info','FONT');d.align_x=d.align_y='CENTER';d.size=size;d.body=lab
    o=b.data.objects.new('legend',d);sc.collection.objects.link(o);o.location=p
    d.materials.append(b.data.materials['Catchlight'])
text((0,7.24,0),'D E U   B I C H O !      /      H A P P Y M A R T',.449)
for i,k in enumerate(names):
    o=b.data.objects['SM_'+k];o.hide_render=False
    o.location=(0,0,0);o.rotation_mode='ZYX';o.rotation_euler=( -1.22,0,.47 if i not in (2,16) else .1);o.scale=(1,)*3
    b.context.view_layer.update()
    vs=[o.matrix_world@v.co for v in o.data.vertices]
    low,hi=[Vector([op(v[d] for v in vs) for d in range(3)]) for op in (min,max)]
    scale=min(2.53/(hi.x-low.x),1.938/(hi.y-low.y))
    x,y=((i%5)-2)*3.14,5.49-(i//5)*2.786
    o.scale=(scale,)*3;o.location=Vector((x,y,0))-(hi+low)*(.5*scale)
    text((x,y-1.209,0),labels[i],.229)
text((4.67,-5.42,0),'GATEON   /   GAMES',.374)
text((4.67,-6.02,0),'GABRIEL TEODORO     •     VOL. 01',.198)
for p,w,c in [((-5,7,9),1500,(1,.81,.64)),((6,-1,9),950,(.64,.79,1)),((1,4,-5),1800,(1,.44,.2))]:
    b.ops.object.light_add(type='AREA',location=p)
    o=b.context.object;o.data.energy=w;o.data.size=12;o.data.color=c
    o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
sc.cycles.samples=10
sc.render.resolution_x=sc.render.resolution_y=1800
sc.render.filepath=str(Path(sys.argv[-1]).resolve())
b.ops.render.render(write_still=True)
