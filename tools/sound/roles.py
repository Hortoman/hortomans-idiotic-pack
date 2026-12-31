"""who plays whom: picks performances and freezes them in cards/cast.json"""
import json,sys,collections; sys.path[:0]=['/tmp','/home/claude/hortomans-idiotic-pack/tools/sound']
import numpy as np; from throat import *; from live import life
D=[r for v in json.load(open('/root/lab/cast.json')).values() for r in v if r['snr']>30 and r['clip']<.015 and r['long']>.28 and r['roll']>1400]
def rise(r):
    m=load(f"/root/lab/src/EmoGator/data/mp3/{r['f']}.mp3").mean(0)[int(r['a']*SR):int((r['a']+r['long'])*SR)]; P=pitch(m,lo=90); s=P[:,1]>.45; p=P[s,0]; n=len(p)
    return float(np.log2(np.median(p[-max(2,n//5):])/np.median(p[:max(2,n//5)]))) if n>6 else 0.
used=set()
def role(actors,cats,target,length,n,torn=.22,ridge=2.6,lo=.42,hi=.97,want_rise=False,each=1):
    C=[]
    for r in D:
        if actors and r['f'][:6] not in actors or r['k'] not in cats or r['f'] in used or r['hz']<=0: continue
        q=float(np.clip(target/r['hz'],lo,hi)); L=r['long']/q
        if L<length[0]:
            q2=r['long']/length[0]
            if q2<lo: continue
            q=q2; L=length[0]
        if L>length[1]:
            q=min(hi,r['long']/length[1]); L=r['long']/q
            if L>length[1]*1.25: continue
        out=r['hz']*q; s=1.3*min(r['ridge'],3)/3+4*min(r['torn'],torn)+.5*min(r['voiced'],.85)-1.1*abs(np.log2(out/target))+.12*min(np.log2(r['roll']/1500),2)+.02*min(r['range'],20)-.004*max(0,r['jitter']-45)
        C.append((s,q,L,r))
    C.sort(key=lambda c:-c[0]); 
    if want_rise: C=sorted(C[:30],key=lambda c:-(c[0]+1.2*min(1.,rise(c[3]))))
    out=[]; who=collections.Counter()
    for s,q,L,r in C:
        if who[r['f'][:6]]>=each and not actors: continue
        who[r['f'][:6]]+=1; used.add(r['f']); out.append([r['f'],r['a'],round(r['a']+r['long'],3),round(q,3)]); 
        if len(out)==n: break
    if len(out)<n: print('SHORT',cats,target,length,len(out),'of',n)
    return out
SAV=['000101','000076','000089','000016','000018','000022']; OLD=['000082','000044','000011']; MAD=['000053','000007','000012']; PALE=['000021','000062','000019','000035']
P=('pain','shock','fear','distress'); A=('anger','disgust','triumph'); R={}
R['h1.roar']=role(SAV+['000085','000086','000056'],('anger','triumph','ecstasy','pain','fear'),720,(1.6,3.),2); R['h1.heavy']=role(SAV,A+('pain','ecstasy'),560,(.65,1.5),3); R['h1.hurt']=role(SAV,P+('ecstasy',),820,(.35,.95),4); R['h1.blow']=role(SAV,A+('pain',),340,(.35,.8),4); R['h1.grab']=role(SAV+['000085'],A+P+('ecstasy',),420,(.6,1.2),1,want_rise=True); R['h1.low']=role(SAV+['000079','000042'],A+('pain','distress'),130,(.8,2.6),4,torn=.35)
R['h2.roar']=role(OLD,A+P+('sad',),400,(1.5,2.9),2); R['h2.heavy']=role(OLD,A+P,260,(.7,1.6),3); R['h2.hurt']=role(OLD,P+('sad',),500,(.4,1.),3); R['h2.blow']=role(OLD,A,190,(.35,.8),3); R['h2.beg']=role(OLD+['000063','000036'],('sad','distress','fear'),330,(1.1,2.1),2,torn=.1); R['h2.grab']=role(OLD+['000063'],A+P+('sad','ecstasy'),260,(.7,1.4),1,want_rise=True)
R['h3.laugh']=role(None,('amuse',),260,(1.2,2.4),3); R['h3.words']=role(None,('disgust','amuse','shock','distress'),220,(.35,.9),12,torn=.25); R['h3.roar']=role(None,P+A,640,(1.4,2.6),2,torn=.3); R['h3.heavy']=role(None,A+P,520,(.6,1.4),3,torn=.3); R['h3.hurt']=role(None,P,760,(.3,.8),3); R['h3.blow']=role(None,A,230,(.3,.65),3,torn=.35); R['h3.grab']=role(None,P+A,380,(.6,1.2),1,want_rise=True)
R['h4.roar']=role(MAD,P+A+('ecstasy',),940,(1.6,2.9),3); R['h4.heavy']=role(MAD,P+A,820,(.7,1.6),4); R['h4.hurt']=role(MAD+['000113'],P,1050,(.35,.9),5); R['h4.blow']=role(MAD+['000113'],A+('pain','ecstasy'),560,(.35,.8),5); R['h4.grab']=role(MAD+['000113'],P+A+('ecstasy','sad'),620,(.6,1.2),1,want_rise=True); R['h4.mutter']=role(MAD+['000113','000047'],('amuse','sad','disgust','distress'),260,(.6,1.8),6); R['h4.under']=role(['000085','000055','000112','000118','000061'],P+A,300,(.5,2.6),8,torn=.3)
R['hy.roar']=role(PALE,A+P,620,(1.7,3.2),3,torn=.15); R['hy.wail']=role(PALE,('sad','distress','fear','pain'),660,(1.7,3.),3,torn=.15); R['hy.scream']=role(PALE+['000097'],P+('triumph','amuse'),950,(1.,1.9),2,torn=.15); R['hy.hurt']=role(PALE+['000107'],P,860,(.4,1.),5,torn=.15); R['hy.blow']=role(PALE+['000107'],A,320,(.4,.9),4,torn=.15); R['hy.under']=role(['000017','000024','000097'],P+A+('sad',),230,(.6,3.),6)
R['ny.call']=role(None,('sad','distress','fear','pain','shock'),300,(2.2,3.6),14,torn=.15); R['ny.heave']=role(None,A,170,(.6,1.2),4,torn=.35); R['ny.grab']=role(None,P,260,(.8,1.4),3,want_rise=True); R['ny.listen']=role(None,('sad','ecstasy'),180,(1.4,2.4),8,torn=.1)
json.dump(R,open('/home/claude/hortomans-idiotic-pack/tools/sound/cards/cast.json','w'),indent=0,separators=(',',':'))
for k,v in R.items(): print(k,[(x[0],round((x[2]-x[1])/x[3],2),x[3]) for x in v])
