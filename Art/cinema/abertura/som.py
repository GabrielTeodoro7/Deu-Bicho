import subprocess,numpy as np
SR=48000;M='/mnt/user-data/outputs/DeuBicho/Modelos/'
def le(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
v=le('/mnt/user-data/uploads/Deu_Bicho_V3-1_1.mp4'); D=int((sum(b-a for a,b in((0,3967),(5582,5737),(3967,4686),(5016,5512),(4686,4990)))/48+8.8)*SR)+SR//2
o=np.zeros((D,2),np.float32); b=np.zeros_like(o)
def poe(x,t,db=0,fi=.01,fo=.03,alvo=None,dur=None,pan=0):
    alvo=b if alvo is None else alvo; x=x[:int(dur*SR)].copy() if dur else x.copy(); n=len(x); a,z=int(fi*SR),int(fo*SR)
    x[:a]*=np.linspace(0,1,a)[:,None]; x[-z:]*=np.linspace(1,0,z)[:,None]; x*=10**(db/20)*np.array([min(1,1-pan),min(1,1+pan)]); i=int(t*SR); e=min(D,i+n); alvo[i:e]+=x[:e-i]
def fonte(s0,s1,t,fi=.04,fo=.08): poe(v[int(s0*SR):int(s1*SR)],t,0,fi,fo,o)
A=3967/48;B=A+155/48;C=B+719/48;E=C+496/48;F=E+304/48
fonte(0,A+.04,0); fonte(5582/48,5737/48+.05,A,.06,.25); fonte(A,4686/48+.03,B,.05,.12); fonte(104.55,114.905,C+.05,.1,.05); fonte(114.90,115.66,A-.12,.04,.06); fonte(4686/48,104.3,E,.05,.3)
S=lambda n:(lambda x:x/max(1e-6,abs(x).max()))(le(M+n+'.wav'))
def cama(n,t0,t1,db,fi,fo):
    x=S(n); c=SR//2; r=x.copy()
    while len(r)<(t1-t0)*SR+c: r[-c:]=r[-c:]*np.linspace(1,0,c)[:,None]+x[:c]*np.linspace(0,1,c)[:,None]; r=np.vstack([r,x[c:]])
    poe(r,t0,db,fi,fo,dur=t1-t0)
cama('ChuvaTelhado',0,69.5,-31,1.5,1.5); cama('ChuvaLeve',68.5,F+4.6,-25,1,1.2)
s=lambda src,seg0,new0:new0+src-seg0
poe(S('Trovao1'),.5,-15); poe(S('VanNaoPega'),A+.35,-11); poe(S('VanNaoPega'),B-.55,-17,fo=.5); poe(S('Trovao2'),B+.1,-13)
poe(S('LuzCai'),s(84.75,A,B),-9); cama('Tensao1',s(84.6,A,B),C+.3,-21,1.5,1.2)
poe(S('RodaCarrinho'),C+2.2,-15,.1,.3,dur=2.3); poe(S('ImpCarrinho1'),s(108.72,104.5,C),-8); poe(S('ImpCaixa1'),s(108.8,104.5,C),-12)
poe(S('GradeBate1'),s(98.05,97.625,E),-15,dur=1.4,fo=.4); poe(S('PortaAutAbre'),s(99.8,97.625,E),-13)
cama('Tensao2',E+3.2,F+2.75,-17,2.2,.04)
poe(S('PortaAutFecha'),s(102.75,97.625,E),-10); poe(S('PortaBate1'),F-.02,-3); poe(S('CorrentePrende'),F+.55,-14,dur=1.2,fo=.4)
poe(S('EscuroRespira1'),F+.95,-13,.15,.05,dur=1.8); poe(S('LuzCai'),F+2.72,-7,dur=1.0,fo=.5); poe(S('TituloBatida'),F+3.4,-2); poe(S('Trovao3'),F+3.45,-14); poe(S('FiscalFareja'),F+6.1,-19,.2,.5)
x=o*10**(-1/20)+b
pk=np.maximum.reduceat(abs(x).max(1),np.arange(0,D,480)); lim=.89; g=np.minimum(1,lim/np.maximum(pk,1e-6)); k=6
g=np.array([g[max(0,i-k):i+k+1].min() for i in range(len(g))]); g=np.convolve(np.pad(g,5,'edge'),np.ones(11)/11,'valid'); x*=np.interp(np.arange(D),np.arange(len(g))*480+240,g)[:,None]
print('F',F,'dur',D/SR,'pico',abs(x).max()); x=np.clip(x,-.97,.97)
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','a.wav'],input=x.astype(np.float32).tobytes())
# legendas remapeadas
import re
def tc(q): h,m,r=q.split(':'); return int(h)*3600+int(m)*60+float(r.replace(',','.'))
def ft(t): return '%02d:%02d:%06.3f'%(t//3600,t%3600//60,t%60)
seg=[(0,A,0),(5582/48,5737/48,A),(A,97.625,B),(104.5,114.9,C),(97.625,104.4,E)]; out=[]
for bl in open('v3.srt').read().strip().split('\n\n'):
    l=bl.split('\n'); a,z=[tc(q.strip()) for q in l[1].split('-->')]
    for p,q,n in seg:
        if p-.05<=a<q-.1: out.append((a-p+n,z-p+n,' '.join(l[2:]))); break
out.append((A-.1,A+.55,'Sneaky: Anda!')); out.sort(); open('v4.srt','w').write('\n\n'.join('%d\n%s --> %s\n%s'%(i+1,ft(a).replace('.',','),ft(z).replace('.',','),t) for i,(a,z,t) in enumerate(out))+'\n'); print(len(out),'legendas')
