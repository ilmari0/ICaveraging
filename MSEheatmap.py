import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib as mpl
import os

var_dims = [5,2,3]

maxCase = np.prod(var_dims)

MSE_Uz = np.zeros((maxCase,1))
MSE_k = np.zeros((maxCase,1))
MAE_Uz = np.zeros((maxCase,1))
MAE_k = np.zeros((maxCase,1))

for casenum in range(maxCase):
    fileMSE = pd.read_csv("imperialcollege_"+str(casenum)+"/MSEvalues")
    MSE_Uz[casenum,0] = fileMSE.iloc[0]["MSE of Uz"]
    MSE_k[casenum,0] = fileMSE.iloc[0]["MSE of k"]
    fileMAE = pd.read_csv("imperialcollege_"+str(casenum)+"/MAEvalues")
    MAE_Uz[casenum,0] = fileMAE.iloc[0]["MAE of Uz"]
    MAE_k[casenum,0] = fileMAE.iloc[0]["MAE of k"]

MSE_composite = MSE_Uz + 0.5 * MSE_k   
MAE_composite = MAE_Uz + 0.5 * MAE_k


print(np.arange(maxCase).reshape(var_dims))
MSE_Uz = MSE_Uz.reshape(var_dims)
MSE_k = MSE_k.reshape(var_dims)
MAE_Uz = MAE_Uz.reshape(var_dims)
MAE_k = MAE_k.reshape(var_dims)
MSE_composite = MSE_composite.reshape(var_dims)
MAE_composite = MAE_composite.reshape(var_dims)

metrics_list = ["MSE_Uz","MSE_k","MSE_composite","MAE_Uz","MAE_k","MAE_composite"]
metrics_title_list = ["MSE_{Uz}","MSE_k","MSE_{composite}","MAE_{Uz}","MAE_k","MAE_{composite}"]

metric_counter = 0

for metric in [MSE_Uz,MSE_k,MSE_composite,MAE_Uz,MAE_k,MAE_composite]:

    fig, ax = plt.subplots(1,var_dims[0],sharey=True,sharex=True)

    fig.suptitle(r"$\bf{" + metrics_title_list[metric_counter] + "}$" + "\n In-cylinder base cell size:")
    
    titles = ["1.125 mm", "1.375 mm", "1.500 mm", "1.625 mm","1.875 mm"]
    nut_wall_function = ["2", "4"]
    k_wall_function = ["0.125", "0.250","0.500"]

    ax[0].set_ylabel("Number of surface layers")

    for j in range(var_dims[0]):
        #print(MSE_Uz[i,j,:,:])
        ax[j].imshow(metric[j,:,:],cmap="Reds",vmin=np.min(metric),vmax=np.max(metric))
        ax[j].set_title(titles[j])
        ax[j].set_xticks(range(len(k_wall_function)))
        ax[j].set_xticklabels(k_wall_function)
        ax[j].set_yticks(range(len(nut_wall_function)))
        ax[j].set_yticklabels(nut_wall_function)
        ax[j].set_xlabel("First layer thickness (mm)")

        for k in range(var_dims[1]):
            for l in range(var_dims[2]):
                text = ax[j].text(l, k, round(metric[j,k,l],2),
                            ha="center", va="center", color="b")
                
    #plt.show()

    fig.set_size_inches(16,3.5)
    fig.tight_layout()

    directorynamePlots = "errorMetricPlots"
    if not os.path.exists(directorynamePlots):
        os.makedirs(directorynamePlots)
    fig.savefig(fname=directorynamePlots+"/"+metrics_list[metric_counter])

    metric_counter += 1