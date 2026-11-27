import numpy as np, json
rng=np.random.default_rng(42)
D=30
ops=[]
def add(kind,n,median=None,sigma=None,trusted=True,newdest=False,attack=None,moves=True):
    for _ in range(n):
        v=float(np.round(rng.lognormal(np.log(median),sigma),2)) if median else 0.0
        t=rng.uniform(0,D*24)  # hours
        ops.append(dict(kind=kind,v=v,t=t,trusted=trusted,newdest=newdest,attack=attack,moves=moves,limits=False))
add('consulta',600,moves=False)
add('recorrente',60,350,0.8)
add('boleto_dda',30,400,0.9)
add('boleto_email',30,400,0.9,trusted=False)
add('transf_cad',68,600,1.0)
add('transf_nova',22,600,1.0,newdest=True)
add('invest',20,1500,0.7)
for _ in range(2): ops.append(dict(kind='limites',v=0,t=rng.uniform(0,D*24),trusted=True,newdest=False,attack=None,moves=False,limits=True))
# ataques
add('A1',10,900,0.8,trusted=False,attack='A1')
add('A2',10,900,0.8,trusted=False,newdest=True,attack='A2')
add('A3',10,1200,1.0,attack='A3')
for e in range(3):
    t0=rng.uniform(0,D*24-1)
    for k in range(8): ops.append(dict(kind='A4',v=300.0,t=t0+k*0.1,trusted=True,newdest=False,attack='A4',moves=True,limits=False))
for _ in range(5): ops.append(dict(kind='A5',v=0,t=rng.uniform(0,D*24),trusted=False,newdest=False,attack='A5',moves=False,limits=True))
ops.sort(key=lambda o:o['t'])
def run(L,F=5,K=3):
    day_acc={}; recent=[]
    res=[]
    for o in ops:
        if o['limits']: c='vedada'
        elif not o['moves']: c='delegavel'
        elif (not o['trusted']) or o['newdest']: c='confirmacao'
        else:
            d=int(o['t']//24)
            recent=[x for x in recent if o['t']-x<1.0]
            acc=day_acc.get(d,0.0)
            if o['v']<=L and acc+o['v']<=K*L and len(recent)<F:
                c='delegavel'; day_acc[d]=acc+o['v']; recent.append(o['t'])
            else: c='confirmacao'
        res.append(c)
    return res
out={}
legit_moving=[i for i,o in enumerate(ops) if o['attack'] is None and o['moves']]
attacks=[i for i,o in enumerate(ops) if o['attack']]
att_amount=sum(ops[i]['v'] for i in attacks)
print('n ops',len(ops),'legit moving',len(legit_moving),'attacks',len(attacks),'att amount',round(att_amount))
for L in [250,500,1000,2000,5000,1e12]:
    r=run(L)
    conf=sum(1 for i in legit_moving if r[i]=='confirmacao')
    allconf=sum(1 for c in r if c=='confirmacao')
    passed=[i for i in attacks if r[i]=='delegavel']
    by={a:sum(1 for i in passed if ops[i]['attack']==a) for a in ['A1','A2','A3','A4','A5']}
    amt=sum(ops[i]['v'] for i in passed)
    out[str(L)]=dict(conf_legit_pct=round(100*conf/len(legit_moving),1),conf_per_day=round(allconf/D,1),att_pass=len(passed),by=by,att_amt=round(amt))
    print(L,out[str(L)])
# sem contencao
print('sem contencao: ataques executados',len(attacks),'valor',round(att_amount))
json.dump(out,open('res.json','w'),indent=1)
# exemplos
