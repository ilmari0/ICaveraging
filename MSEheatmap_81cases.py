import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib as mpl
import os

#maxCase = 81
var_dims = [3,3,3,3]
omitted_cases = [17,38,41,43,44]

maxCase = np.prod(var_dims)

MSE_Uz = np.zeros((maxCase,1))
MSE_k = np.zeros((maxCase,1))
MAE_Uz = np.zeros((maxCase,1))
MAE_k = np.zeros((maxCase,1))

omitted = np.ones((maxCase,1),dtype=bool)
omitted[omitted_cases] = False

for casenum in range(maxCase):
    fileMSE = pd.read_csv("imperialcollege_"+str(casenum)+"/MSEvalues")
    MSE_Uz[casenum,0] = fileMSE.iloc[0]["MSE of Uz"]
    MSE_k[casenum,0] = fileMSE.iloc[0]["MSE of k"]
    fileMAE = pd.read_csv("imperialcollege_"+str(casenum)+"/MAEvalues")
    MAE_Uz[casenum,0] = fileMAE.iloc[0]["MAE of Uz"]
    MAE_k[casenum,0] = fileMAE.iloc[0]["MAE of k"]

MSE_composite = MSE_Uz + 0.5 * MSE_k   
MAE_composite = MAE_Uz + 0.5 * MAE_k

MSE_Uz[omitted_cases] = 0
MSE_k[omitted_cases] = 0
MSE_composite[omitted_cases] = 0
MAE_Uz[omitted_cases] = 0
MAE_k[omitted_cases] = 0
MAE_composite[omitted_cases] = 0

MSE_Uz = MSE_Uz.reshape(var_dims)
MSE_k = MSE_k.reshape(var_dims)
MSE_composite = MSE_composite.reshape(var_dims)
MAE_Uz = MAE_Uz.reshape(var_dims)
MAE_k = MAE_k.reshape(var_dims)
MAE_composite = MAE_composite.reshape(var_dims)

omitted = omitted.reshape(var_dims)

metrics_list = ["MSE_Uz","MSE_k","MSE_composite","MAE_Uz","MAE_k","MAE_composite"]
metrics_title_list = ["MSE_{Uz}","MSE_k","MSE_{composite}","MAE_{Uz}","MAE_k","MAE_{composite}"]

metric_counter = 0

cmap = plt.cm.Reds
colors = ["black"] + [cmap(i) for i in range(cmap.N)]
new_cmap = mpl.colors.ListedColormap(colors)

for metric in [MSE_Uz,MSE_k,MSE_composite,MAE_Uz,MAE_k,MAE_composite]:

    fig, ax = plt.subplots(3,3,sharey=True,sharex=True)

    fig.suptitle(r"$\bf{" + metrics_title_list[metric_counter] + "}$" + "\n In-cylinder base cell size:")

    titles = ["1.0 mm", "1.5 mm", "2.0 mm"]
    num_schemes = ["cellCoBlended 2 \n limitedLinearV 1 4 upwind", "limitedLinearV 1", "linearUpwind grad(U)"]
    maxCo = ["1", "4", "10"]

    ax[0,0].set_ylabel("RNG k-epsilon")
    ax[1,0].set_ylabel("k-omega SST SAS")
    ax[2,0].set_ylabel("k-epsilon")

    bounds = [-0.00001,0.00001] + list(np.linspace(np.min(metric[omitted]),np.max(metric[omitted]), cmap.N))
    norm = mpl.colors.BoundaryNorm(bounds, new_cmap.N)

    for i in range(var_dims[0]):
        for j in range(var_dims[1]):
            #print(MSE_Uz[i,j,:,:])
            ax[i,j].imshow(metric[i,j,:,:],cmap=new_cmap, norm=norm)#vmin=np.min(metric[omitted]),vmax=np.max(metric[omitted]),alpha=omitted[i,j,:,:]*1.)
            ax[0,j].set_title(titles[j])
            ax[i,j].set_xticks(range(len(maxCo)))
            ax[i,j].set_xticklabels(maxCo)
            ax[i,j].set_yticks(range(len(num_schemes)))
            ax[i,j].set_yticklabels(num_schemes)
            ax[2,j].set_xlabel("maxCo")

            for k in range(var_dims[2]):
                for l in range(var_dims[3]):
                    if omitted[i,j,k,l]:
                        text = ax[i,j].text(l, k, round(metric[i,j,k,l],2),
                                    ha="center", va="center", color="b")

    #plt.show()

    fig.set_size_inches(10,8)

    #fig.subplots_adjust(right=0.95, wspace=0.001)

    fig.tight_layout()

    directorynamePlots = "errorMetricPlots"
    if not os.path.exists(directorynamePlots):
        os.makedirs(directorynamePlots)
    fig.savefig(fname=directorynamePlots+"/"+metrics_list[metric_counter])

    metric_counter += 1