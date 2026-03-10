import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib as mpl
import os

var_dims = [3,7]
omitted_cases = []

maxCase = np.prod(var_dims)

MSE_Uz = np.zeros((maxCase,1))
MSE_k = np.zeros((maxCase,1))
MAE_Uz = np.zeros((maxCase,1))
MAE_k = np.zeros((maxCase,1))

omitted = np.ones((maxCase,1),dtype=bool)
omitted[omitted_cases] = False

empty_slot_counter = 0

for casenum in range(maxCase):
    casenum_mod = casenum - empty_slot_counter
    fileMSE = pd.read_csv("imperialcollege_"+str(casenum_mod)+"/MSEvalues")
    MSE_Uz[casenum,0] = fileMSE.iloc[0]["MSE of Uz"]
    MSE_k[casenum,0] = fileMSE.iloc[0]["MSE of k"]
    fileMAE = pd.read_csv("imperialcollege_"+str(casenum_mod)+"/MAEvalues")
    MAE_Uz[casenum,0] = fileMAE.iloc[0]["MAE of Uz"]
    MAE_k[casenum,0] = fileMAE.iloc[0]["MAE of k"]

MSE_composite = MSE_Uz + 0.5 * MSE_k   
MAE_composite = MAE_Uz + 0.5 * MAE_k

MSE_Uz[omitted_cases] = -2
MSE_k[omitted_cases] = -2
MSE_composite[omitted_cases] = -2
MAE_Uz[omitted_cases] = -2
MAE_k[omitted_cases] = -2
MAE_composite[omitted_cases] = -2

#print(np.arange(maxCase).reshape(var_dims))
MSE_Uz = MSE_Uz.reshape(var_dims)
MSE_k = MSE_k.reshape(var_dims)
MAE_Uz = MAE_Uz.reshape(var_dims)
MAE_k = MAE_k.reshape(var_dims)
MSE_composite = MSE_composite.reshape(var_dims)
MAE_composite = MAE_composite.reshape(var_dims)

omitted = omitted.reshape(var_dims)

metrics_list = ["MSE_Uz","MSE_k","MSE_composite","MAE_Uz","MAE_k","MAE_composite"]
metrics_title_list = ["MSE_{Uz}","MSE_k","MSE_{composite}","MAE_{Uz}","MAE_k","MAE_{composite}"]

metric_counter = 0

cmap = plt.cm.Reds
colors = ["black", "white"] + [cmap(i) for i in range(cmap.N)]
new_cmap = mpl.colors.ListedColormap(colors)

for metric in [MSE_Uz,MSE_k,MSE_composite,MAE_Uz,MAE_k,MAE_composite]:

    fig, ax = plt.subplots(1)

    ax.set_title(r"$\bf{" + metrics_title_list[metric_counter] + "}$\n")
    
    #titles = ["1.0 mm", "1.5 mm", "2.0 mm"]
    schemes = ["cellCoBlended 2\nlimitedLinearV 1 4 upwind", "limitedLinearV 1", "linearUpwind grad(U)"]
    turb_models = ["RNG\nk-epsilon","k-omega\nSST SAS","k-epsilon","k-omega","k-omega\n2006","k-omega\nSST","realizable\nk-epsilon"]

    #ax[0].set_ylabel("Number of global surface layers")

    bounds = [-2.5,-1.5,-0.5] + list(np.linspace(np.min(metric[omitted]),np.max(metric[omitted]), cmap.N))
    norm = mpl.colors.BoundaryNorm(bounds, new_cmap.N)

        #print(MSE_Uz[i,j,:,:])
    ax.imshow(metric[:,:],cmap=new_cmap,norm=norm)
    #ax.set_title(title)
    ax.set_xticks(range(len(turb_models)))
    ax.set_xticklabels(turb_models)
    ax.set_yticks(range(len(schemes)))
    ax.set_yticklabels(schemes)
    ax.set_xlabel("Turbulence model")
    ax.set_ylabel("Advection scheme")

    
    for k in range(var_dims[0]):
        for l in range(var_dims[1]):
            if omitted[k,l]:
                text = ax.text(l, k, round(metric[k,l],2),
                                    ha="center", va="center", color="b")
            
    #plt.show()

    fig.set_size_inches(8,3.5)
    fig.tight_layout()

    directorynamePlots = "errorMetricPlots"
    if not os.path.exists(directorynamePlots):
        os.makedirs(directorynamePlots)
    fig.savefig(fname=directorynamePlots+"/"+metrics_list[metric_counter])

    metric_counter += 1