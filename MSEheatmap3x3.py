import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib as mpl
import os

var_dims = [3,3]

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

div_Uz = MSE_Uz / MAE_Uz
div_k = MSE_k / MAE_k

print(np.arange(maxCase).reshape(var_dims))
MSE_Uz = MSE_Uz.reshape(var_dims)
MSE_k = MSE_k.reshape(var_dims)
MAE_Uz = MAE_Uz.reshape(var_dims)
MAE_k = MAE_k.reshape(var_dims)
div_Uz = div_Uz.reshape(var_dims)
div_k = div_k.reshape(var_dims)

metrics_list = ["MSE_Uz","MSE_k","MAE_Uz","MAE_k","div_Uz", "div_k"]

metric_counter = 0

for metric in [MSE_Uz,MSE_k,MAE_Uz,MAE_k,div_Uz,div_k]:

    fig, ax = plt.subplots(1,1,sharey=True,sharex=True)

    #fig.suptitle("Base cellsize:")

    titles = ["4 mm", "6 mm", "8 mm"]
    nut_wall_function = ["RNGkEpsilon","kOmegaSSTSAS","kEpsilon"]
    #k_wall_function = ["0.125", "0.250","0.500"]

    ax.set_ylabel("Turbulence model")

    #for j in range(var_dims[0]):
        #print(MSE_Uz[i,j,:,:])
    ax.imshow(metric[:,:],cmap="Reds",vmin=np.min(metric),vmax=np.max(metric))
    #ax.set_title(titles)
    ax.set_xticks(range(len(titles)))
    ax.set_xticklabels(titles)
    ax.set_yticks(range(len(nut_wall_function)))
    ax.set_yticklabels(nut_wall_function)
    ax.set_xlabel("Base cell size")

    for k in range(var_dims[0]):
        for l in range(var_dims[1]):
            text = ax.text(l, k, round(metric[k,l],2),
                        ha="center", va="center", color="b")

    #plt.show()

    fig.set_size_inches(16,5)

    directorynamePlots = "errorMetricPlots"
    if not os.path.exists(directorynamePlots):
        os.makedirs(directorynamePlots)
    fig.savefig(fname=directorynamePlots+"/"+metrics_list[metric_counter])

    metric_counter += 1