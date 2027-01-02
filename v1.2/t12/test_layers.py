"""Cross-validated single- versus two-shell cloud motion on the Gimbal clip."""
from cloud import *
from itertools import product
def test(label,obs,cam):
    obs=obs.reset_index(drop=True)
    i,j=obs[['i','j']].values.astype(int).T
    start=obs[['x0','y0']].values
    end=obs[['x1','y1']].values
    ang=np.radians(cam[i,4])
    v=start-C
    h=v[:,1]*np.cos(ang)-v[:,0]*np.sin(ang)
    idx=np.arange(len(i))
    groups=[idx[i==m] for m in np.unique(i)]
    # Estimate a pair-wise registration offset with the entire scored column removed.
    # Other pairs do not enter. Direct score has no registration offset of any kind.
    def relative(err):
        d=np.empty_like(err)
        x=obs.x0.values
        for g in groups:
            for col in np.unique(x[g]):
                left=g[x[g]==col]
                d[left]=err[left]-np.mean(err[g[x[g]!=col]],axis=0)
        return d
    choices=list(product(range(1500,3301,300),range(0,121,30)))
    preds=np.stack([project(obs,cam,*c) for c in choices])
    # Infinite distance control with the same pointing.
    ctr,B=basis(cam)
    ray=np.einsum('nij,nj->ni',B[i],np.c_[v/F,np.ones(len(i))])
    moved=np.einsum('nji,nj->ni',B[j],ray)
    inf=C+F*moved[:,:2]/moved[:,2:3]
    p=[]; meta=[]
    for k,choice in enumerate(choices):
        p.append(preds[k]);meta.append(('one',*choice,*choice,0))
    for split in (100,120,140):
        for m,(d,w) in enumerate(choices):
            for n,(d2,w2) in enumerate(choices):
                if d==d2 or abs(w-w2)>30:continue
                p.append(np.where((h<split)[:,None],preds[m],preds[n]))
                meta.append(('two' if w==w2 else 'shear',d,w,d2,w2,split))
    p.extend([inf,start]);meta.extend([('infinite',0,0,0,0,0),('frozen',0,0,0,0,0)])
    p=np.array(p)
    assert np.isfinite(p).all()
    cols=np.array([v[0] for v in meta])
    pools={'fixed':np.array([choices.index((2400,120))]),'single':np.where(cols=='one')[0],
           'two':np.where(cols=='two')[0], 'two_or_one':np.where(np.isin(cols,['one','two']))[0],
           'shear_or_one':np.where(np.isin(cols,['one','two','shear']))[0],
           'infinite':np.where(cols=='infinite')[0],'frozen':np.where(cols=='frozen')[0]}
    for mode in ('absolute','relative'):
        err=end[:,None,:]-p.transpose(1,0,2)
        if mode=='relative':err=relative(err)
        sq=(err**2).sum(axis=2)
        for method,pool in pools.items():
            cv=np.zeros(len(i));covered=np.zeros(len(i),bool)
            for a,b in zip([0,200,400,600,800],[200,400,600,800,1030]):
                train=(j<a)|(i>b)
                val=(i>=a)&(j<=b)
                k=pool[np.argmin(sq[train][:,pool].mean(0))]
                cv[val]=sq[val,k];covered[val]=True
                folds.append([label,mode,method,a,b,int(train.sum()),int(val.sum()),*meta[k],np.sqrt(cv[val].mean()),np.median(np.sqrt(cv[val]))])
            assert covered.all()
            out.append([label,mode,method,len(i),len(groups),np.sqrt(cv.mean()),np.mean(np.sqrt(cv)),np.median(np.sqrt(cv)),np.percentile(np.sqrt(cv),90)])
            if label=='central':
                for g in groups: perpair.append([mode,method,i[g[0]],j[g[0]],len(g),np.sqrt(cv[g].mean()),np.median(np.sqrt(cv[g]))])
if __name__=='__main__':
    out=[];folds=[];perpair=[]
    obs=pd.read_csv(here/'observations.csv')
    cam=reference()
    test('central',obs.query('x0<=301'),cam)
    test('full',obs,cam)
    # Separate archived Study 04 cloud matches with independent acceptance filters.
    arch=here.parent/'pvwork/gimbal/cloud_matches.csv'
    if not arch.exists():arch=here.parent/'input/Gimbal/04-Projected-Vertical/replay/gimbal/cloud_matches.csv.xz'
    q=pd.read_csv(arch).rename(columns={'frame0':'i','frame1':'j'})
    q=q.query('j-i==10 and i%10==0 and i!=370')
    test('survey',q,cam)
    a=pd.DataFrame(out,columns='data mode model n pairs rms mean median p90'.split())
    a.to_csv(here/'scores.csv',index=False)
    pd.DataFrame(folds,columns='data mode model start end ntrain ntest selected depth1 wind1 depth2 wind2 split rms median'.split()).to_csv(here/'folds.csv',index=False)
    pd.DataFrame(perpair,columns='mode model i j n rms median'.split()).to_csv(here/'per_pair.csv',index=False)
    print(a.round(4).to_string(index=False))
