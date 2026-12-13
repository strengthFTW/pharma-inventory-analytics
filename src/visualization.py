import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from src.data_cleaning import ROOT


def plot(d,m):
    target = ROOT/'reports/figures'
    target.mkdir(exist_ok=True,parents=True)
    plt.rcParams.update({'axes.spines.top':False,'axes.spines.right':False,
                         'axes.edgecolor':'#dde4ea','text.color':'#142f46','font.size':10})
    monthly = d.groupby('month')[['stock_proxy_minor','issue_minor']].sum()/1e8
    fig,ax = plt.subplots(figsize=(10,4),layout='constrained')
    for col,label,color in zip(monthly,['Stock receipt proxy','Net issues'],['#107e78','#293f68']):
        ax.plot(monthly.index,monthly[col],label=label,color=color,lw=2)
    ax.set_xticks(range(0,len(monthly),6))
    ax.set_ylabel('INR million')
    ax.legend(frameon=False,ncol=2)
    ax.set_title('Monthly posted value  /  receipts and issues',loc='left',weight='bold',pad=16)
    ax.grid(axis='y',alpha=.2)
    fig.savefig(target/'flows.png',dpi=200)
    plt.close(fig)
    a = m[m.issues>0]
    fig,ax = plt.subplots(figsize=(8,4),layout='constrained')
    ax.plot(range(1,len(a)+1),100*a.cumulative,color='#107e78',lw=2)
    ax.axhline(80,color='#797f90',ls='--')
    ax.set(xlabel='Materials ranked by net issue value',ylabel='Cumulative share (%)')
    ax.set_title('Concentration of positive net issues',loc='left',weight='bold',pad=16)
    fig.savefig(target/'pareto.png',dpi=200)
    plt.close(fig)
