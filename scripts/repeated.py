"""Repeated within-group swaps. Cost weighting uses development outcomes only."""
from reliability import *
import torch
from torch import nn


def prepare(folder):
    config = json.loads(Path("results/rules_chosen.json").read_text())
    dev, test = config["development_sources"], config["untouched_sources"]
    assert set(dev).isdisjoint(test)
    scores, _ = load_scores(folder)
    assert scores.index.is_unique
    strength = Strength(**config["chosen"])
    train = Examples(folder, scores, dev)
    held = Examples(folder, scores, test)
    assert set(map(source, train.data.index.get_level_values(0))).isdisjoint(test)
    for ex in (train, held):
        counts = ex.naive.groupby(level=[0, 1]).transform("size")
        keep = (counts > 1).to_numpy()
        ex.data = ex.data.iloc[keep]
        ex.naive = ex.naive.iloc[keep]
        ex.scale = ex.scale[keep]
        ex.macro = [v for v, ok in zip(ex.macro, keep) if ok]
        ex.micro = [v for v, ok in zip(ex.micro, keep) if ok]
    return train, held, strength


def learn(data, width, seed, weighted):
    x,y,cost = data
    std, mean = torch.std_mean(x, dim=0)
    std = std.clamp_min(1e-5)
    importance = torch.ones_like(y)
    if weighted:
        gap = np.abs(cost[:,0]-cost[:,1])
        cap = np.quantile(gap,.99)
        importance = torch.tensor(np.minimum(gap,cap), dtype=torch.float32)
        importance /= importance.mean().clamp_min(1e-6)
    torch.manual_seed(seed)
    net = nn.Sequential(nn.Linear(x.size(1),width),nn.SiLU(),nn.Linear(width,1))
    optimizer = torch.optim.AdamW(net.parameters(),lr=.01)
    x = (x-mean)/std
    for _ in range(300):
        optimizer.zero_grad()
        loss=nn.functional.binary_cross_entropy_with_logits(net(x).flatten(),y,weight=importance)
        loss.backward()
        optimizer.step()
    return net,mean,std


@torch.no_grad()
def predict(ensemble, x):
    return torch.stack([net((x-mean)/std).flatten().sigmoid() for net,mean,std in ensemble]).mean(0).numpy()


def repeat(data,scratch):
    torch.set_num_threads(2)
    train,held,strength=prepare(data)
    training=collect(train,strength,17)
    models={name:[learn(training,32,seed,weighted) for seed in range(5)]
            for name,weighted in (("binary",False),("cost",True))}
    n=len(held.data)
    clean=None
    bad=[]
    for seed in range(41,51):
        cache=scratch/f"effects-{seed}.json"
        if cache.exists():
            row=json.loads(cache.read_text())
        else:
            features,_,cost=collect(held,strength,seed)
            probs={name:predict(model,features) for name,model in models.items()}
            row={}
            for name,ids in (("clean",slice(0,n)),("wrong",slice(n,2*n))):
                frame=pd.DataFrame({"seasonal_naive":held.naive})
                base,hint=cost[ids].T
                frame["history"],frame["always"]=base,hint
                for arm,pr in probs.items():
                    frame[arm]=np.where(pr[ids]>.5,hint,base)
                row[name]=leaderboard(frame).to_dict()
            cache.with_suffix(".tmp").write_text(json.dumps(row,allow_nan=False))
            cache.with_suffix(".tmp").replace(cache)
        if clean and row["clean"]!=clean:
            raise ValueError("control drift")
        clean=row["clean"]
        bad.append(row["wrong"])
        print(seed,row["wrong"],flush=True)
    return dict(clean=clean, mismatched=bad,mean_wrong=pd.DataFrame(bad).mean().to_dict())


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--data",type=Path,required=True)
    args=p.parse_args()
    import hashlib
    key=hashlib.sha256()
    for path in [Path(__file__),Path("scripts/reliability.py"),Path("results/rules_chosen.json"),
                 *sorted(args.data.glob("**/*.parquet"))]:
        key.update(path.read_bytes())
    scratch=Path("runs")/key.hexdigest()[:16]
    scratch.mkdir(exist_ok=True,parents=True)
    report=repeat(args.data,scratch)
    Path("results/repeated.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
