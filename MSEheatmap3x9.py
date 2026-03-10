import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib as mpl
import os

var_dims = [3,3,3]
empty_slots = []
omitted_cases = []

maxCase = np.prod(var_dims)

MSE_Uz = np.zeros((maxCase,1))
MSE_k = np.zeros((maxCase,1))
MAE_Uz = np.zeros((maxCase,1))
MAE_k = np.zeros((maxCase,1))

omitted = np.ones((maxCase,1),dtype=bool)
omitted[omitted_cases + empty_slots] = False

empty_slot_counter = 0

for casenum in range(maxCase):
    if casenum in empty_slots:
        empty_slot_counter += 1
    else:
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

MSE_Uz[empty_slots] = -1
MSE_k[empty_slots] = -1
MSE_composite[empty_slots] = -1
MAE_Uz[empty_slots] = -1
MAE_k[empty_slots] = -1
MAE_composite[empty_slots] = -1

#print(np.arange(maxCase).reshape(var_dims))
MSE_Uz = np.transpose(MSE_Uz.reshape(var_dims),axes=(0,2,1))
MSE_k = np.transpose(MSE_k.reshape(var_dims),axes=(0,2,1))
MAE_Uz = np.transpose(MAE_Uz.reshape(var_dims),axes=(0,2,1))
MAE_k = np.transpose(MAE_k.reshape(var_dims),axes=(0,2,1))
MSE_composite = np.transpose(MSE_composite.reshape(var_dims),axes=(0,2,1))
MAE_composite = np.transpose(MAE_composite.reshape(var_dims),axes=(0,2,1))

omitted = omitted.reshape(var_dims)

metrics_list = ["MSE_Uz","MSE_k","MSE_composite","MAE_Uz","MAE_k","MAE_composite"]
metrics_title_list = ["MSE_{Uz}","MSE_k","MSE_{composite}","MAE_{Uz}","MAE_k","MAE_{composite}"]

metric_counter = 0

cmap = plt.cm.Reds
colors = ["black", "white"] + [cmap(i) for i in range(cmap.N)]
new_cmap = mpl.colors.ListedColormap(colors)

for metric in [MSE_Uz,MSE_k,MSE_composite,MAE_Uz,MAE_k,MAE_composite]:

    fig, ax = plt.subplots(1,var_dims[0],sharey=True,sharex=True)

    fig.suptitle(r"$\bf{" + metrics_title_list[metric_counter] + "}$" + "\n SGS model:")
    
    titles = ["dynamicKEqn", "WALE", "Smagorinsky"]
    nut_wall_function = ["cellCoBlended 2\nlimitedLinearV 1 4 upwind","limitedLinearV 1","linearUpwind grad(U)"]
    k_wall_function = ["0.75", "1.00", "1.50"]

    ax[0].set_ylabel("Advection scheme")

    bounds = [-2.5,-1.5,-0.5] + list(np.linspace(np.min(metric[omitted]),np.max(metric[omitted]), cmap.N))
    norm = mpl.colors.BoundaryNorm(bounds, new_cmap.N)

    for j in range(var_dims[0]):
        #print(MSE_Uz[i,j,:,:])
        ax[j].imshow(metric[j,:,:],cmap=new_cmap,norm=norm)
        ax[j].set_title(titles[j])
        ax[j].set_xticks(range(len(k_wall_function)))
        ax[j].set_xticklabels(k_wall_function)
        ax[j].set_yticks(range(len(nut_wall_function)))
        ax[j].set_yticklabels(nut_wall_function)
        ax[1].set_xlabel("In-cylinder base cell size (mm)")

    
        for k in range(var_dims[1]):
            for l in range(var_dims[2]):
                if omitted[j,k,l]:
                    text = ax[j].text(l, k, round(metric[j,k,l],2),
                                      ha="center", va="center", color="b")
                
    #plt.show()

    fig.set_size_inches(10,3.8)
    fig.tight_layout()

    directorynamePlots = "errorMetricPlots"
    if not os.path.exists(directorynamePlots):
        os.makedirs(directorynamePlots)
    fig.savefig(fname=directorynamePlots+"/"+metrics_list[metric_counter])

    metric_counter += 1