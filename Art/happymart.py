"""DEU BICHO! • Gabriel Teodoro / GATEON Games. Blender 4.3, metric.
blender -b -t 8 -P Art/happymart.py -- /path/to/output [preview]
"""
import bpy as b, math, sys, random
from math import sin,cos,pi
from mathutils import Vector, Euler, Matrix
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:]
out=Path(args[0]).resolve()
out.mkdir(exist_ok=True,parents=True)
preview='preview' in args
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene
rng=random.Random(71)
def mat(name,color,rough=.46,metal=0,emit=0):
    m=b.data.materials.new(name); m.use_nodes=True
    s=m.node_tree.nodes.get('Principled BSDF')
    col=tuple((v/255)**2.2 for v in bytes.fromhex(color))+(1,)
    m.diffuse_color=col
    for k,v in [('Base Color',col),('Roughness',rough),('Metallic',metal),('Emission Color',col),('Emission Strength',emit)]:
        s.inputs[k].default_value=v
    return m
ink=mat('Ink','121321');coal=mat('Velvet','252434',.74);fur=mat('Smoke','807D84',.8)
silver=mat('Salt','BAB5AB',.8);cream=mat('Oat','FFE5BF',.65);red=mat('Chilli','D52232',.62)
wine=mat('Cuff','791831');gold=mat('Honey','FFAC29');navy=mat('Denim','203854',.78)
mint=mat('Mint','3CBBAB');tan=mat('Hide','AB6239');eye=mat('Onyx','090615',.14)
glint=mat('Catchlight','FFF8E6',.1,0,1);iris=mat('Iris','C3611B',.23)
alloy=mat('Steel','A7B7C1',.29,.75);rust=mat('Patina','713828',.49,.38)
cloth=mat('Uniform','264A4C',.76);skin=mat('Graphite','373040',.44)
nail=mat('Horn','B78B63',.29);amber=mat('Scan','FF5508',.25,.1,7)
warm=mat('Sign','FFCF73',.32,0,3);ice=mat('Strip','AEE9FF',.2,0,4)
tile=mat('Wet terrazzo','424D5A',.22,.12);white=mat('Enamel','EBE6CE',.35,.15)
roots={}; parts={}; bones={}; labels=[]
def start(name):
    global root,part
    part='root'
    root=b.data.objects.new(name,None); sc.collection.objects.link(root)
    roots[name]=root;parts[name]=[];bones[name]={}
def bone(name,a,c,parent='root'):
    global part
    part=name; bones[root.name][name]=(a,c,parent)
def add(ob,m):
    ob.data.materials.append(m); ob.parent=root;parts[root.name].append((ob,part));return ob
def mesh(name,v,f,m,smooth=True):
    data=b.data.meshes.new(name);data.from_pydata(v,[],f);data.update()
    if smooth:data.polygons.foreach_set('use_smooth',[True]*len(f))
    obj=b.data.objects.new(name,data);sc.collection.objects.link(obj)
    return add(obj,m)
def ball(p,r,m,rot=(0,0,0),n=16):
    h=n//2
    v=[(0,0,-r[2])];f=[]
    for j in range(1,h):
        a=pi*(j/h-.5)
        for i in range(n):
            t=2*pi*i/n;v.append((r[0]*cos(a)*cos(t),r[1]*cos(a)*sin(t),r[2]*sin(a)))
    v.append((0,0,r[2]))
    for i in range(n):
        k=(i+1)%n;f.append((0,k+1,i+1));f.append((len(v)-1,len(v)-1-n+i,len(v)-1-n+k))
        for j in range(h-2):
            a=1+n*j;f.append((a+i,a+k,a+k+n,a+i+n))
    o=mesh(part,v,f,m);o.location=p;o.rotation_euler=rot;return o
def box(p,size,m,bv=.009,rot=(0,0,0)):
    x,y,z=[s*.5 for s in size]
    v=[(i*x,j*y,k*z) for k in [-1,1] for j in [-1,1] for i in [-1,1]]
    o=mesh(part,v,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)],m,False)
    o.location=p;o.rotation_euler=rot
    if bv:
        mod=o.modifiers.new('Roll','BEVEL');mod.width=bv;mod.segments=3;mod.harden_normals=True
    return o
def tube(points,r,m,n=12):
    ps=list(map(Vector,points));v=[];f=[]
    axis=Vector((1,0,0))
    for j,p in enumerate(ps):
        d=(ps[min(j+1,len(ps)-1)]-ps[max(j-1,0)]).normalized()
        if abs(axis.dot(d))>.99:axis=d.orthogonal().normalized()
        y=d.cross(axis).normalized();axis=y.cross(d).normalized()
        for i in range(n):
            a=2*pi*i/n;v.append(p+r[j]*(axis*cos(a)+y*sin(a)))
            if j:
                k=(j-1)*n+i;u=(j-1)*n+(i+1)%n;f.append((k,u,u+n,k+n))
    f.extend([tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))])
    o=mesh(part,v,f,m)
    o.data.polygons[-1].use_smooth=o.data.polygons[-2].use_smooth=False
    return o
def rod(a,c,r,m,n=12):return tube([a,c],[r,r],m,n)
def label(p,string,size,m):
    d=b.data.curves.new('Print','FONT');d.body=string;d.align_x=d.align_y='CENTER';d.size=size;d.extrude=.001
    o=b.data.objects.new('Print',d);sc.collection.objects.link(o);o.location=p;o.rotation_euler.x=pi/2
    labels.append(o);return add(o,m)
def paw(x,y,z,r,m):
    ball((x,y,z),(r,.008,r*.78),m)
    for i in [-1,0,1]:ball((x+i*r*.91,y,z+r*(1.44-.4*abs(i))),(r*.39,.009,r*.52),m)
def raccoon(name,coat,trim,hat):
    global part
    start(name)
    bone('spine',(0,0,.32),(0,0,.69))
    ball((0,0,.345),(.214,.165,.18),navy)
    ball((0,-.006,.522),(.239,.193,.238),coat,n=28)
    ball((0,0,.38),(.223,.182,.065),trim,n=24)
    box((0,.19,.553),(.36,.22,.4),tan,.076)
    box((0,.302,.5),(.316,.076,.197),navy,.032)
    box((0,.309,.644),(.353,.068,.122),trim,.029)
    for s in [-1,1]:
        tube([(s*.13,.23,.665),(s*.16,.03,.72),(s*.154,-.125,.648),(s*.165,-.147,.54),(s*.185,-.087,.38)],[.035]*5,navy)
        box((s*.16,-.176,.556),(.062,.02,.049),gold,.007)
    ball((0,-.178,.455),(.139,.03,.069),coat)
    paw(0,-.205,.57,.034,cream)
    ball((0,.024,.716),(.3,.229,.103),trim,n=24)
    ball((0,-.027,.704),(.268,.212,.078),coat,n=24)
    for s,side in [(-1,'L'),(1,'R')]:
        bone('leg.'+side,(s*.107,0,.306),(s*.134,-.028,.09))
        ball((s*.124,0,.211),(.092,.105,.158),navy,(0,-s*.12,0))
        ball((s*.138,-.037,.086),(.102,.139,.081),coal)
        ball((s*.138,-.04,.036),(.105,.142,.036),tan)
        for k in [-1,0,1]:ball((s*.138+k*.042,-.152,.074),(.023,.039,.018),ink)
        bone('arm.'+side,(s*.19,0,.656),(s*.31,-.08,.43),'spine')
        ball((s*.274,-.028,.562),(.098,.112,.179),coat,(-.38,-s*.41,0),24)
        ball((s*.319,-.09,.446),(.093,.092,.062),trim,(-.4,-s*.3,0))
        bone('paw.'+side,(s*.316,-.08,.444),(s*.334,-.131,.313),'arm.'+side)
        ball((s*.337,-.122,.388),(.076,.077,.089),coal)
        for k in [-1,0,1]:ball((s*.338+k*.039,-.153,.343),(.03,.048,.052),ink)
        ball((s*.277,-.166,.398),(.037,.046,.054),coal)
    previous='spine'
    path=[(0,.13,.32),(-.13,.26,.289),(-.285,.32,.26),(-.446,.324,.285),(-.583,.308,.354),(-.704,.276,.455),(-.774,.244,.561),(-.809,.22,.651),(-.83,.196,.703)]
    rr=[.059,.091,.115,.124,.124,.111,.091,.059,.004]
    for i in range(len(path)-1):
        a,c=map(Vector,path[i:i+2]);bone('tail.%02d'%i,a,c,previous);previous=part
        tube([a-(c-a)*.1,(a+c)/2,c+(c-a)*.1],[rr[i],(rr[i]+rr[i+1])*.52,rr[i+1]],coal if i%2 else silver,20)
    bone('head',(0,0,.707),(0,0,1.088),'spine')
    ball((0,-.053,.942),(.372,.291,.305),fur,n=40)
    for s in [-1,1]:
        ball((s*.267,-.032,1.153),(.115,.091,.155),coal,(0,s*.55,0),24)
        ball((s*.274,-.094,1.161),(.087,.036,.122),silver,(0,s*.55,0),24)
        ball((s*.278,-.119,1.169),(.065,.024,.091),wine,(0,s*.55,0))
        for i in range(3):
            tube([(s*.19,-.111,.929-i*.043),(s*.308,-.114,.94-i*.056),(s*(.438-.026*i),-.105,1.002-.095*i)],[.097,.076,.003],fur if not i else silver)
        ball((s*.139,-.245,.87),(.202,.103,.113),cream,(0,s*-.09,s*.3),24)
        ball((s*.168,-.274,.981),(.181,.071,.117),cream,(0,s*.14,s*.35),24)
        ball((s*.172,-.29,.958),(.187,.076,.105),coal,(0,s*.23,s*.37),28)
        tube([(s*.112,-.345,.956),(s*.255,-.277,.952),(s*.384,-.176,.99)],[.057,.083,.004],coal)
        ball((s*.138,-.355,.955),(.075,.033,.087),ink,n=28)
        ball((s*.134,-.38,.956),(.062,.023,.072),iris,n=24)
        ball((s*.13,-.395,.96),(.048,.02,.059),eye,n=24)
        ball((s*.13-.017,-.414,.989),(.016,.006,.018),glint)
        ball((s*.13+.016,-.415,.949),(.006,.004,.006),glint)
        ball((s*.139,-.336,1.068),(.077,.022,.021),ink,(0,-.23*s,s*.27))
        for j in range(2):tube([(s*.168,-.346,.854-j*.02),(s*.269,-.351,.85-j*.022),(s*.394,-.32,.884-j*.061)],[.003,.002,.0004],ink,6)
    ball((0,-.318,.812),(.108,.057,.058),ink)
    ball((0,-.369,.793),(.047,.012,.016),red)
    for s in [-1,1]:ball((s*.058,-.358,.849),(.09,.073,.055),cream,n=24)
    ball((0,-.416,.891),(.067,.045,.042),eye,n=24)
    ball((-.013,-.451,.905),(.023,.006,.008),silver)
    ball((0,-.026,1.183),(.271,.268,.132),hat,n=28)
    ball((0,.192,1.185),(.255,.259,.027),hat,(-.13,0,0),24)
    box((0,-.278,1.158),(.24,.035,.048),hat,.014)
    for i in range(5):ball(((i-2)*.029,-.297,1.157),(.006,.004,.006),gold)
    ball((0,-.023,1.311),(.031,.031,.014),gold)
raccoon('Guaxinim',red,wine,navy)
start('Fiscal')
bone('spine',(0,0,1.01),(0,-.15,1.99))
ball((0,0,1.25),(.235,.19,.38),coal)
ball((0,.01,1.783),(.39,.254,.47),cloth,(.42,0,0),24)
ball((0,-.012,1.968),(.51,.255,.221),cloth,n=28)
# apron
box((0,-.224,1.458),(.527,.07,.86),rust,.034,(-.03,0,0))
box((0,-.27,1.526),(.516,.056,.826),cloth,.021)
box((0,-.31,1.73),(.419,.025,.146),ink,.009)
label((0,-.328,1.726),'FISCAL',.112,cream)
box((0,-.316,1.35),(.392,.044,.206),coal,.017)
for i in range(19):
    box((-.165+i*.017,-.342,1.37),(.004+(i%4)*.002,.008,.088),silver,0)
for s,side in [(-1,'L'),(1,'R')]:
    box((s*.191,-.246,1.933),(.06,.056,.225),tan,.009,(0,s*.35,0))
    ball((s*.174,-.31,1.872),(.019,.009,.019),gold)
    bone('leg.'+side,(s*.13,0,1.18),(s*.203,-.125,.65))
    tube([(s*.131,0,1.198),(s*.154,-.036,1.02),(s*.203,-.125,.645)],[.104,.128,.077],coal)
    bone('hock.'+side,(s*.203,-.125,.65),(s*.265,.11,.215),'leg.'+side)
    ball((s*.203,-.125,.65),(.093,.089,.106),skin)
    tube([(s*.203,-.125,.66),(s*.23,.025,.456),(s*.264,.11,.196),(s*.269,0,.103)],[.064,.092,.04,.062],skin)
    ball((s*.269,-.071,.092),(.094,.176,.082),ink)
    for i in [-1,0,1]:tube([(s*.269+i*.049,-.154,.089),(s*.27+i*.064,-.25,.06),(s*.27+i*.078,-.304,.013)],[.04,.026,.003],nail)
    bone('arm.'+side,(s*.371,0,1.99),(s*.657,.01,1.392),'spine')
    tube([(s*.344,0,1.98),(s*.448,0,1.93),(s*.565,.012,1.675)],[.156,.165,.117],cloth,22)
    tube([(s*.552,.012,1.702),(s*.574,.012,1.65)],[.123,.124],tan)
    rod((s*.55,.012,1.686),(s*.661,.01,1.384),.069,skin)
    ball((s*.657,.01,1.392),(.082,.078,.107),skin)
    bone('forearm.'+side,(s*.657,.01,1.392),(s*.588,-.315,.822),'arm.'+side)
    tube([(s*.657,.01,1.392),(s*.651,-.077,1.279),(s*.58,-.316,.824)],[.067,.1,.044],skin,18)
    for j in range(3):
        rod((s*(.65+j*.023),-.088,1.273),(s*(.561+j*.021),-.336,.83),.009,coal)
    bone('claw.'+side,(s*.588,-.315,.822),(s*.566,-.442,.436),'forearm.'+side)
    ball((s*.588,-.351,.765),(.096,.067,.143),skin,(-.32,0,0))
    for j in range(4):
        x=s*(.513+j*.05);z=.5+abs(j-1)*.041
        tube([(x,-.384,.726),(x+s*.034,-.426,z+.114),(x+s*.013,-.49,z)],[.026,.022,.017],skin)
        tube([(x+s*.013,-.49,z),(x-s*.012,-.506,z-.071),(x-s*.068,-.483,z-.113)],[.019,.011,.001],nail)
    tube([(s*.537,-.368,.793),(s*.46,-.437,.713),(s*.462,-.509,.608)],[.045,.032,.004],nail)
bone('head',(0,-.155,2.057),(0,-.472,2.28),'spine')
ball((0,-.22,2.183),(.227,.354,.231),skin,(.212,0,0),28)
ball((0,-.451,2.185),(.254,.215,.292),coal,(.16,0,0),32)
for s in [-1,1]:
    tube([(s*.171,-.403,2.28),(s*.284,-.337,2.389),(s*.36,-.164,2.582)],[.106,.087,.003],skin)
    tube([(s*.194,-.486,2.279),(s*.279,-.416,2.385),(s*.337,-.229,2.526)],[.054,.042,.003],rust)
    ball((s*.124,-.606,2.192),(.124,.063,.114),ink,(0,-s*.3,s*.26))
    ball((s*.116,-.659,2.198),(.064,.028,.047),amber,(0,-s*.31,s*.26),24)
    ball((s*.111,-.684,2.198),(.009,.008,.039),ink)
    tube([(s*.012,-.666,2.229),(s*.139,-.62,2.307),(s*.253,-.518,2.369)],[.025,.058,.008],skin)
    for i in range(3):
        tube([(s*.175,-.55,2.141-i*.053),(s*.246,-.513,2.1-i*.052),(s*(.298-.028*i),-.398,1.973-i*.065)],[.047,.036,.002],skin)
ball((0,-.588,2.049),(.149,.116,.165),ink)
for j in range(-4,5):
    x=j*.027;z=2.09+abs(j)*.009
    tube([(x,-.683+.002*j*j,z),(x*.92,-.695+.002*j*j,z-.064-.017*(j%2))],[.013,.001],nail)
    tube([(x,-.668+.002*j*j,1.965+.003*j*j),(x*.93,-.689+.002*j*j,2.008+.003*j*j)],[.012,.001],cream)
ball((0,-.679,2.135),(.069,.05,.048),eye)

# Props all pivot at floor or point of installation.
start('Xepa')
box((0,0,.128),(.172,.079,.236),gold,.037,(0,-.04,0))
for z in [.015,.244]:box((0,0,z),(.181,.045,.025),red,.003)
ball((0,-.039,.145),(.086,.011,.041),red)
label((0,-.054,.144),'Xepa!',.051,cream)
paw(0,-.045,.077,.013,wine)
start('Lata')
rod((0,0,.008),(0,0,.147),.056,mint,24)
for z in [.009,.143]:rod((0,0,z-.006),(0,0,z+.006),.059,alloy,24)
paw(0,-.053,.069,.022,cream)
start('Maleta')
box((0,0,.131),(.385,.164,.259),red,.041)
box((0,0,.279),(.157,.042,.076),coal,.014)
box((0,-.085,.128),(.158,.01,.046),white)
box((0,-.086,.128),(.046,.01,.158),white)
for s in [-1,1]:box((s*.126,-.084,.234),(.041,.02,.05),alloy)
start('Fusivel')
rod((0,0,.021),(0,0,.174),.041,warm)
for z in [.023,.175]:rod((0,0,z-.022),(0,0,z+.022),.052,alloy)
start('Gerador')
box((0,0,.6),(.826,.44,1.2),cloth,.035)
box((0,-.223,.63),(.759,.055,1.045),alloy,.015)
box((0,-.257,.831),(.638,.023,.41),ink)
label((0,-.274,.959),'REDE   /   07',.073,warm)
for j in range(3):
    x=(j-1)*.19
    box((x,-.292,.788),(.104,.06,.17),coal)
    box((x,-.326,.799),(.076,.044,.086),red)
    ball((x,-.336,.686),(.019,.016,.019),ice)
for i in range(6):box((0,-.255,.222+.048*i),(.5,.025,.02),coal)
start('Camera')
rod((0,0,0),(0,-.17,.175),.033,alloy)
box((0,-.247,.222),(.211,.382,.166),white,.021,(.22,0,0))
rod((0,-.414,.184),(0,-.474,.171),.071,ink,24)
rod((0,-.473,.171),(0,-.481,.169),.038,amber,24)
start('Cesto')
box((0,0,.021),(.52,.35,.042),red,.014)
for z in [.112,.214]:box((0,0,z),(.54,.372,.025),red,.01)
for s in [-1,1]:
    for i in range(11):box((-.24+.048*i,s*.169,.122),(.018,.02,.19),red,.004)
    for i in range(7):box((s*.25,-.15+.05*i,.122),(.02,.018,.19),red,.004)
    rod((s*.24,0,.212),(s*.24,.17,.24),.014,ink)
rod((-.24,.17,.24),(.24,.17,.24),.014,ink)
start('Caixote')
box((0,0,.238),(.603,.49,.476),tan,.013)
box((0,0,.239),(.076,.496,.483),gold,.002)
for j in range(12):box((.089+.011*j,-.249,.136),(.003+j%2*.004,.004,.064),coal,0)
start('Gondola')
for x in [-.96,.96]:
    box((x,.285,1.05),(.05,.07,2.1),alloy)
box((0,.308,1),(1.95,.042,2),navy)
for j in range(5):
    z=.147+.404*j
    box((0,0,z),(2,.654,.058),alloy)
    box((0,-.33,z),(2,.028,.062),wine)
    for x in [-.79,-.28,.22,.72]:
        box((x,-.347,z),(.169,.009,.047),gold,0)
    for i in range(12):
        x=-.881+.16*i; y=rng.uniform(-.235,.11)
        if rng.random()<.23:continue
        col=[red,tan,mint,navy,gold,white][(i//4+j)%6]
        if j%2:
            rod((x,y,z+.03),(x,y,z+.229),.066,col)
            rod((x,y,z+.208),(x,y,z+.232),.067,alloy)
        else:box((x,y,z+.168),(.143,.178,.271),col,.004)
        box((x,y-.091,z+.162),(.096,.009,.041),cream,0)
start('Letreiro')
box((0,0,0),(3.87,.134,.894),red,.062)
label((0,-.078,0),'HappyMart',.693,warm)
start('Porta')
box((0,0,1.22),(2,.112,2.44),navy)
for i in range(20):box((0,-.071,.061+i*.12),(1.954,.05,.113),alloy,.007)
box((0,-.112,1.7),(1.5,.04,.33),red)
label((0,-.142,1.705),'DOCA    07',.223,cream)
start('Palete')
for x in [-.51,0,.51]:box((x,0,.066),(.123,.89,.103),tan)
for i in range(7):box((0,-.399+i*.133,.134),(1.2,.114,.049),tan)
start('Confinamento')
for z in [.04,1.63]:box((0,0,z),(1.51,1.46,.081),cloth)
for s in [-1,1]:
    for i in range(11):
        for x,y in [(s*.718,(i-5)*.134),((i-5)*.134,s*.695)]:rod((x,y,.08),(x,y,1.6),.016,alloy)
box((.52,-.738,.9),(.29,.112,.198),gold)
rod((.52,-.788,.91),(.52,-.808,.91),.048,ink)
start('BalcaoRetorno')
box((0,0,.492),(1.45,.787,.984),cloth,.04)
box((0,0,1.01),(1.54,.89,.085),alloy)
box((0,-.4,.613),(1.4,.02,.253),navy)
label((0,-.414,.613),'ACHADOS E PERDIDOS',.117,ice)
box((0,0,1.278),(.628,.359,.461),white,.06)
box((0,-.18,1.28),(.55,.048,.346),ink,.033)
paw(0,-.211,1.251,.083,ice)
raccoon('Batedor',mint,navy,coal)
part='head'
for s in [-1,1]:
    ball((s*.118,-.278,1.192),(.098,.039,.074),ink)
    ball((s*.118,-.301,1.195),(.081,.034,.057),mint)
    ball((s*.118-.02,-.33,1.203),(.042,.009,.009),ice,(0,.34,0))
box((0,-.305,1.179),(.104,.025,.027),tan)
raccoon('Socorrista',gold,tan,red)
part='head'
box((0,-.308,1.197),(.118,.044,.117),red)
for x,z in [(.089,.026),(.026,.089)]:box((0,-.337,1.197),(x,.012,z),cream,.003)
part='spine'
box((.224,.202,.553),(.117,.189,.246),red,.022)
raccoon('Tecnico',navy,coal,gold)
part='head'
for s in [-1,1]:
    ball((s*.369,.004,.963),(.076,.123,.138),ink)
    ball((s*.403,.004,.965),(.069,.097,.11),gold)
tube([(-.369,0,.977),(-.344,.037,1.196),(-.184,.065,1.333),(0,.065,1.367),(.184,.065,1.333),(.344,.037,1.196),(.369,0,.977)],[.022]*7,ink)
tube([(.378,-.061,.963),(.385,-.219,.86),(.198,-.403,.78)],[.009]*3,ink)
ball((.178,-.408,.778),(.049,.023,.022),coal)
start('Carrinho')
for s in [-1,1]:
    for j in [-1,1]:
        y=.359*j
        rod((s*.259-.024,y,.081),(s*.259+.024,y,.081),.079,coal,20)
        rod((s*.259-.026,y,.081),(s*.259+.026,y,.081),.034,alloy)
        rod((s*.259,y,.084),(s*.259,y,.194),.019,alloy)
    tube([(s*.259,-.4,.182),(s*.259,.358,.182),(s*.259,.513,.98)],[.025]*3,alloy)
    for j in range(12):rod((s*.241,-.41+j*.074,.426),(s*.282,-.46+j*.082,.891),.006,alloy)
    for j in range(8):
        z=.426+j*.066
        rod((s*(.241+.006*j),-.41-.007*j,z),(s*(.241+.006*j),.41+.007*j,z),.008,alloy)
        rod((-.241-.006*j,s*(.41+.007*j),z),(.241+.006*j,s*(.41+.007*j),z),.009,alloy)
    for j in range(9):rod((-.234+j*.058,s*.41,.426),(-.258+j*.064,s*.46,.891),.006,alloy)
for j in range(9):rod((-.234+j*.058,-.41,.426),(-.234+j*.058,.41,.426),.007,alloy)
rod((-.299,.513,.98),(.299,.513,.98),.03,red)
start('Caixa01')
box((0,0,.494),(1.92,.83,.988),wine,.05)
box((0,0,1),(2,.89,.1),alloy)
box((-.31,0,1.054),(1.28,.768,.02),ink)
box((.56,0,1.154),(.542,.414,.208),white,.03)
box((.57,-.224,1.182),(.39,.04,.099),ink)
label((.56,-.25,1.18),'00,00',.079,ice)
rod((.72,.26,1.14),(.72,.26,2.089),.02,alloy)
box((.72,.26,2.089),(.417,.16,.418),gold)
label((.72,.17,2.09),'01',.253,ink)
start('Baliza')
rod((0,0,0),(0,0,.083),.152,coal)
rod((0,0,.06),(0,0,.86),.078,gold)
for j in range(3):rod((0,0,.29+.184*j),(0,0,.362+.184*j),.079,ink)
ball((0,0,.854),(.078,.078,.055),gold)
start('Disjuntor')
box((0,0,.335),(.446,.17,.67),alloy,.022)
box((0,-.091,.36),(.358,.056,.532),ink)
for j in range(3):
    box((0,-.122,.193+j*.14),(.247,.05,.078),red if j==0 else white)
    ball((.143,-.124,.193+j*.14),(.016,.016,.016),warm)
start('Caminhao')
box((0,0,.628),(2.08,5.17,.359),coal)
box((0,.785,1.97),(2.22,3.81,2.29),white,.05)
for s in [-1,1]:
    for y in [-1.859,1.79]:
        rod((s*.893,y,.468),(s*1.189,y,.468),.464,ink,28)
        rod((s*1.181,y,.468),(s*1.203,y,.468),.263,alloy,24)
        rod((s*1.202,y,.468),(s*1.211,y,.468),.133,coal)
    for j in range(13):box((s*1.114,-.94+j*.294,1.968),(.021,.024,2.25),alloy,0)
    box((s*1.134,.785,1.96),(.023,3.8,.567),red)
    box((s*1.163,-2.26,1.878),(.17,.212,.349),coal)
    box((s*.777,-2.58,1.066),(.469,.08,.202),warm)
box((0,-1.359,1.29),(2.159,2.39,.88),red,.09)
box((0,-1.216,2.045),(2.13,2.121,.892),navy,.089)
box((0,-1.216,2.519),(2.173,2.23,.145),red,.06)
box((0,-2.585,.759),(2.179,.18,.18),alloy)
paw(0,-2.566,1.268,.129,gold)
start('Reservatorio')
for s in [-1,1]:
    for t in [-1,1]:rod((s*.54,t*.54,0),(s*.54,t*.54,1.88),.053,alloy)
tube([(0,0,1.798),(0,0,1.958),(0,0,3.28),(0,0,3.54)],[.76,1,1,.167],navy,32)
for z in [1.98,2.33,2.92,3.26]:rod((0,0,z),(0,0,z+.06),1.015,alloy,32)
paw(0,-1,2.54,.184,cream)
start('FaixaOfertas')
box((0,0,0),(2.1,.066,.51),gold)
label((0,-.048,0),'OFERTAS',.38,wine)
start('EstanteEstoque')
for x in [-1.195,1.195]:
    for y in [-.495,.495]:box((x,y,1.59),(.078,.078,3.18),navy)
for i in range(4):box((0,0,.153+i*.92),(2.455,1.029,.099),red)
start('TerminalSeguranca')
box((0,0,.411),(1.86,.849,.822),cloth,.025)
box((0,0,.84),(1.92,.91,.072),alloy)
for i in [-1,0,1]:
    box((i*.594,0,1.119),(.56,.38,.448),ink,.028)
    box((i*.594,-.191,1.132),(.502,.039,.34),navy,.02)
    label((i*.594,-.215,1.136),'CAM  0'+str(i+2),.081,ice)

# Evaluate modifiers, join by asset and bind articulated pieces to named bones.
def pack(k):
    objs=parts[k];spec=bones[k]
    b.context.view_layer.update()
    deps=b.context.evaluated_depsgraph_get()
    v=[];f=[];ix=[];mats=[];groups={}
    for o,group in objs:
        ev=o.evaluated_get(deps);data=ev.to_mesh()
        first=len(v);v.extend([o.matrix_local@a.co for a in data.vertices])
        groups.setdefault(group,[]).extend(range(first,len(v)))
        f.extend(tuple(first+t for t in p.vertices) for p in data.polygons)
        m=o.data.materials[0]
        if m not in mats:mats.append(m)
        ix.extend([(mats.index(m),p.use_smooth) for p in data.polygons]);ev.to_mesh_clear()
    for o,_ in objs:b.data.objects.remove(o,do_unlink=True)
    data=b.data.meshes.new(k);data.from_pydata(v,[],f);data.update()
    for m in mats:data.materials.append(m)
    for p,(i,sm) in zip(data.polygons,ix):p.material_index=i;p.use_smooth=sm
    assert not data.validate(verbose=True)
    ob=b.data.objects.new(('SK_' if spec else 'SM_')+k,data)
    sc.collection.objects.link(ob)
    if spec:
        arm=b.data.armatures.new(k);rig=b.data.objects.new('ARM_'+k,arm)
        sc.collection.objects.link(rig);b.context.view_layer.objects.active=rig
        b.ops.object.mode_set(mode='EDIT')
        for name,(a,c,parent) in dict({'root':((0,0,0),(0,0,.19),None)},**spec).items():
            bn=arm.edit_bones.new(name);bn.head=a;bn.tail=c
            if parent:bn.parent=arm.edit_bones[parent]
        b.ops.object.mode_set(mode='OBJECT')
        for name,ids in groups.items():ob.vertex_groups.new(name=name).add(ids,1,'REPLACE')
        ob.modifiers.new('Bind','ARMATURE').object=rig;ob.parent=rig
        for j,angle in [(1,0),(19,1),(37,0),(55,-1),(73,0)]:
            for name,amount in [('spine',.022),('head',.118),('arm.L',.039),('arm.R',-.039),('tail.00',.146)]:
                bn=rig.pose.bones.get(name)
                if not bn:continue
                bn.rotation_mode='XYZ';bn.rotation_euler[1 if name=='head' else 0]=amount*angle
                bn.keyframe_insert('rotation_euler',frame=j)
        rig.animation_data.action.name=k+'_Escuta'
        roots[k]=rig
    else:roots[k]=ob
    print(k,len(v),sum(len(p.vertices)-2 for p in data.polygons),len(spec),flush=True)
    if not preview:
        b.ops.object.select_all(action='DESELECT')
        ob.select_set(True);roots[k].select_set(True)
        b.context.view_layer.objects.active=roots[k]
        b.ops.export_scene.gltf(filepath=str(out/(k+'.glb')),use_selection=True,export_format='GLB',export_animations=bool(spec),export_animation_mode='ACTIVE_ACTIONS')
        b.ops.export_scene.fbx(filepath=str(out/(k+'.fbx')),use_selection=True,add_leaf_bones=False,bake_anim=bool(spec),bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,axis_forward='-Z',axis_up='Y')
sc.frame_end=73;sc.render.fps=24
for k in list(roots):
    old=roots[k];pack(k);b.data.objects.remove(old,do_unlink=True)
if 'assets-only' in args:sys.exit(0)
def place(k,p,yaw=0,copy=False):
    o=roots[k]
    if copy:
        o=o.copy();sc.collection.objects.link(o)
    o.location=p;o.rotation_euler.z=yaw
    return o
for i,k in enumerate(list(roots)[16:]):place(k,(20+i*4,0,0))
place('Guaxinim',(-.46,-1,0),.29);place('Fiscal',(.57,.74,0),-.36)
place('Xepa',(-.126,-1.43,.036),-.39).rotation_euler.x=-pi/2
place('Lata',(-1,-1.38,0))
place('Maleta',(1.02,-.74,0),-.4)
place('Fusivel',(.629,-.916,0))
place('Cesto',(1.216,.15,0),-.44)
place('Caixote',(-1.385,.89,0),.32)
place('Gerador',(-1.385,3.52,0))
place('Confinamento',(1.493,4.473,0))
place('BalcaoRetorno',(-1.17,5.39,0))
place('Camera',(1.392,5.86,2.54),-.32)
place('Porta',(0,6,0));place('Letreiro',(-1.32,5.86,3.138)).scale=(.78,.78,.78)
place('Palete',(-1.565,2.055,0))
for s in [-1,1]:
    for i in range(4):place('Gondola',(s*2.115,-1.1+2*i,0),-s*pi/2,i>0 or s>0)
start('Interior')
box((0,6.28,2.03),(18,.45,8.4),coal)
box((0,0,3.87),(18,16,.2),navy)
for s in [-1,1]:box((s*2.81,0,2),(.25,16,4),navy)
box((0,1,-.092),(11,16,.15),ink,0)
for i in range(-5,6):
    for j in range(-7,10):box((i*.806,j*.806,-.035),(.802,.802,.07),tile,.004)
for j in range(-3,7):
    for s in [-1,1]:box((s*1.6,j,.002),(.047,.724,.003),gold,0)
for j in range(4):
    box((0,-1+j*2,3.58),(1.8,.29,.11),alloy)
    for s in [-1,1]:box((0,-1+s*.082+j*2,3.517),(1.7,.05,.041),ice)
def light(p,t,power,col,size):
    d=b.data.lights.new('Area','AREA');d.energy=power;d.color=col;d.shape='DISK';d.size=size
    o=b.data.objects.new('Light',d);sc.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
light((-1.55,-3.2,2.64),(-.55,-1,1),110,(1,.76,.51),2)
light((1.61,-2.85,2.4),(0,0,1),65,(.38,.66,1),2.3)
light((1.36,2.28,2.67),(0,0,1),285,(1,.127,.04),1.55)
light((-1.41,1.48,2.76),(0,.52,1.32),164,(.2,.64,1),1.35)
light((0,4.25,3.5),(0,4,0),96,(.21,.63,.98),2)
light((.45,-.12,2.16),(.5,.44,2.19),3,(1,.13,.025),.37)
sc.world=b.data.worlds.new('Night');sc.world.color=(.017,.023,.043)
cam=b.data.cameras.new('Doca');ob=b.data.objects.new('Lens',cam);sc.collection.objects.link(ob);sc.camera=ob
sc.render.engine='CYCLES';sc.cycles.samples=6 if preview else 48;sc.cycles.sample_clamp_indirect=1.1;sc.cycles.max_bounces=3;sc.cycles.use_denoising=False
sc.view_settings.look='AgX - Medium High Contrast'
def render(name,p,t,lens,w,h):
    ob.location=p;ob.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    cam.lens=lens;sc.render.resolution_percentage=48 if preview else 100
    sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.filepath=str(out/(name+'.png'))
    b.ops.render.render(write_still=True)
render('HappyMart',(0,-5.84,1.07),(0,0,1.245),39,1680,1350)
if not preview:
    b.ops.wm.save_as_mainfile(filepath=str(out/'HappyMart.blend'),compress=True)
    render('Protagonista',(-.01,-3.35,.978),(-.53,-1,.722),57,1440,1440)
    render('Fiscal',(-.28,-2.19,1.64),(.48,.415,1.893),54,1440,1440)

for o in list(sc.objects):
    if o.type in ('LIGHT','CAMERA'):continue
    o.hide_render=True
for j,k in enumerate(['Tecnico','Guaxinim','Socorrista','Batedor']):
    o=place(k,((j-1.5)*1.164,0 if j in (1,2) else .294,0),(.2 if j<2 else -.2))
    for obj in [o,*o.children]:obj.hide_render=False
start('Studio')
box((0,0,-.06),(30,30,.12),navy,0)
light((0,-3,3.45),(0,0,.56),149,(1,.93,.81),4)
light((-3,1.2,2.56),(-1,0,.88),168,(.09,.56,1),2)
light((3,1.2,2.56),(1,0,.88),194,(1,.23,.066),2)
render('Equipe',(0,-6.841,1.899),(-.231,0,.721),44,1980,822)
