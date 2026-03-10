import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import os
from scipy.interpolate import griddata



######## USER-DETERMINED VARIABLES ########

comparisonMode = False
comparisonCases = ["18"]

R = 0.0375 #cylinder radius in metres
cads = np.array([36, 90, 144, 270]) #crank angles of measured data

crankAngles = ["36", "90", "144"]#, "270"]
planes36 = ["10", "20", "30"]
planes90 = ["10", "20", "30", "40", "50"]#, "55"]
planes144 = ["10", "20", "30", "40", "50", "60", "70"]#, "775"]
#planes270 = ["10", "20", "30", "40", "50", "55"]
planes = [planes36, planes90, planes144]#, planes270]

plotVerticalLimit_Uz = [[-10, 5], [-15, 10], [-15, 10]]#, [-10, 5]] #limits for the y-axis of the average axial velocity plots, different entries for different crank angles
plotTickMarkFrequency_Uz = [2.5, 5, 5]
plotVerticalLimit_k = [[-2, 10],[-10, 40],[-4, 12]]
plotTickMarkFrequency_k = [2, 10, 4]
plotVerticalLimit_rms = [[0, 4], [0, 6], [0, 5]]#, [0, 4]] #limits for the y-axis of the rms of axial velocity plots, different entries for different crank angles
plotTickMarkFrequency_rms = [0.5, 1, 1]
plotIndividualPlotTitleY = [0.85, 0.78, 0.72]

pointsAzimNumber = 180 #amount of points in the azimuthal direction for polar coordinate grid
pointsRadialNumber = 50 #amount of points in the radial direction for polar coordinate grid

omitted_first_cycles = 2 #the first n cycles are omitted from averaging, as they have heavy influence from initial conditions
omitted_last_cycles = 0 #the last n cycles that are omitted from averaging, if any

avg_piston_v = 0.4 #average piston speed, m/s

###########################################


deltaTheta = 2 * np.pi / pointsAzimNumber #grid size in azimuthal direction in degrees
deltaR = R / pointsRadialNumber #grid size in radial direction in metres

pointsAzim = np.linspace(0, 2 * np.pi, num=pointsAzimNumber) #create the grid points in the azimuthal direction
pointsRadial = np.linspace(0, R, num=pointsRadialNumber) #create the grid points in the radial direction

cosAzim = np.cos(pointsAzim)[:,np.newaxis] #respective cosines of points in azimuthal direction
sinAzim = np.sin(pointsAzim)[:,np.newaxis] #respective sines of points in azimuthal direction

#create an array where each grid point in radial direction is repeated with the number of grid points in azimuthal direction
#example: r1, r1, r1, ... r1, r2, r2, r2, ..., rn, rn
pointsRadial_repeated = np.repeat(pointsRadial,pointsAzimNumber)[:,np.newaxis]

#repeat the arrays of cosines and sines of azimuthal grid points for as many times as there are grid points in the radial direction
#example: a1, a2, a3, ... an, a1, a2, a3, ..., an-1, an
pointsAzim_resized = np.resize(np.concatenate([cosAzim,sinAzim],axis=1), (pointsAzimNumber*pointsRadialNumber,2))

#create a 2d array which has each of the points of the polar coordinate system in cartesian coordinates
polarCoord = np.multiply(pointsRadial_repeated, pointsAzim_resized)

CA_Counter = 0 #counter which is used to refer to different crank angles

#Mean square error
MSE_Uz = 0
MSE_k = 0

#Mean absolute error
MAE_Uz = 0
MAE_k = 0

for CA_planes in planes:

    planeCounter = 0 #counter for the number of planes for the same crank angle

    fig = plt.figure()
    fig_Uz = plt.figure()
    fig_k = plt.figure()

    labelax = fig.subplots(1,3) #subplot without cutplanes 
    ax = fig.subplots(len(CA_planes),3,sharex=True,sharey='col')
    ax_Uz = fig_Uz.subplots(len(CA_planes),1,sharex=True)
    ax_k = fig_k.subplots(len(CA_planes),1,sharex=True)

    MSE_Uz_CA = 0
    MSE_k_CA = 0

    MAE_Uz_CA = 0
    MAE_k_CA = 0

    for planeNum in CA_planes:
        
        secondary_CA_all = sorted(os.listdir("postProcessing/surfaces"+crankAngles[CA_Counter]),key=float)
        max_secondary_CA_number = len(secondary_CA_all) - omitted_last_cycles
        secondary_CA = secondary_CA_all[omitted_first_cycles:max_secondary_CA_number]

        Ux_interpolated = np.empty((polarCoord.shape[0],len(secondary_CA)))
        Uy_interpolated = np.empty((polarCoord.shape[0],len(secondary_CA)))
        Uz_interpolated = np.empty((polarCoord.shape[0],len(secondary_CA)))
        k_mod_interpolated = np.empty((polarCoord.shape[0],len(secondary_CA)))

        #different iterations of same crank angle are added to this array and averaged

        secondary_CA_counter = 0

        for CA in secondary_CA:

            sim_data = np.loadtxt("postProcessing/surfaces"+crankAngles[CA_Counter]+"/"+CA+"/plane"+planeNum+".xy",skiprows=1) #load simulation data

            Ux_interpolated[:,secondary_CA_counter] = griddata(sim_data[:,[0,1]], sim_data[:,3], polarCoord[:,[0,1]], method="linear", fill_value=0.) #interpolate axial velocity for polar coordinate point from simulated values
            Uy_interpolated[:,secondary_CA_counter] = griddata(sim_data[:,[0,1]], sim_data[:,4], polarCoord[:,[0,1]], method="linear", fill_value=0.) #interpolate axial velocity for polar coordinate point from simulated values
            Uz_interpolated[:,secondary_CA_counter] = griddata(sim_data[:,[0,1]], sim_data[:,5], polarCoord[:,[0,1]], method="linear", fill_value=0.) #interpolate axial velocity for polar coordinate point from simulated values
            k_mod_interpolated[:,secondary_CA_counter] = griddata(sim_data[:,[0,1]], sim_data[:,6], polarCoord[:,[0,1]], method="linear", fill_value=0.) #interpolate TKE for polar coordinate point from simulated values
                        
            secondary_CA_counter += 1

            #### CUSTOM INTERPOLATION ALGORITHM ####
            #distances = np.sqrt((polarCoord[:,0][:,np.newaxis] - data[:,0][:,np.newaxis].T) ** 2 + (polarCoord[:,1][:,np.newaxis] - data[:,1][:,np.newaxis].T) ** 2)
            #closest3_idx = np.argsort(distances, axis=1)[:,[0,1,2]]
            #closest3_distances = distances[np.arange(0,distances.shape[0])[:,np.newaxis],closest3_idx]
            #norm = np.sum(closest3_distances, axis=1)[:,np.newaxis]
            #Ux_interpolated[:,secondary_CA_counter] = np.sum((1 - (norm - closest3_distances) / norm) * data[:,3][closest3_idx], axis=1)
            #Uy_interpolated[:,secondary_CA_counter] = np.sum((1 - (norm - closest3_distances) / norm) * data[:,4][closest3_idx], axis=1)
            #Uz_interpolated[:,secondary_CA_counter] = np.sum((1 - (norm - closest3_distances) / norm) * data[:,5][closest3_idx], axis=1)
            #k_mod_interpolated[:,secondary_CA_counter] = np.sum((1 - (norm - closest3_distances) / norm) * data[:,6][closest3_idx], axis=1)
            ########################################

        #average of the interpolated field over different cycles of the same crank angle
        Ux_ensemble_avg = np.average(Ux_interpolated, axis=1) 
        Uy_ensemble_avg = np.average(Uy_interpolated, axis=1)
        Uz_ensemble_avg = np.average(Uz_interpolated, axis=1)
        k_mod_ensemble_avg = np.average(k_mod_interpolated, axis=1)

        #The difference of the velocitys field of individual cycles compared to the ensemble average (and squared). Analogous to turbulent velocity fluctuations ( U_cycle - U_mean ) ^ 2
        Ux_meansquare = np.average((Ux_interpolated - Ux_ensemble_avg[:,np.newaxis]) ** 2, axis=1)[:,np.newaxis] 
        Uy_meansquare = np.average((Uy_interpolated - Uy_ensemble_avg[:,np.newaxis]) ** 2, axis=1)[:,np.newaxis]
        Uz_meansquare = np.average((Uz_interpolated - Uz_ensemble_avg[:,np.newaxis]) ** 2, axis=1)[:,np.newaxis]

        #Modelled root mean square of axial velocity. Calculated from the ensemble average of the modelled TKE. 
        U_rms_mod = np.sqrt(2 / 3 * k_mod_ensemble_avg) 

        #Resolved root mean square of axial velocity. Calculated as the root mean square between different cycles
        Uz_rms_res = np.sqrt(Uz_meansquare)

        Uz_rms_tot = np.sqrt(Uz_rms_res[:,0] ** 2 + U_rms_mod ** 2)

        #resolved TKE from differences (fluctuations) between cycles 
        k_res = 0.5 * np.sum((Ux_meansquare, Uy_meansquare, Uz_meansquare), axis=0)
        
        #Azimuthal average of the ensemble average of axial velocity. 1D array of ensemble averaged values is rearranged to a 2D array with radial and azimuthal axes.
        #Average is calculated between all array entries with same values for the radial component.
        Uz_azim_avg = np.average(np.stack(np.split(Uz_ensemble_avg, pointsRadialNumber)),axis=1)

        #Azimuthal averages of the resolved and modelled rms of axial velocity.
        rms_res_azim_avg = np.average(np.stack(np.split(Uz_rms_res[:,0], pointsRadialNumber)), axis=1)
        rms_mod_azim_avg = np.average(np.stack(np.split(U_rms_mod, pointsRadialNumber)), axis=1)
        rms_tot_azim_avg = np.average(np.stack(np.split(Uz_rms_tot, pointsRadialNumber)), axis=1)

        #Azimuthal average of the resolved and modelled TKE
        k_res_azim_avg = np.average(np.stack(np.split(k_res[:,0], pointsRadialNumber)), axis=1)
        k_mod_azim_avg = np.average(np.stack(np.split(k_mod_ensemble_avg, pointsRadialNumber)), axis=1)
        
        #Writing calculated data into a dataframe and saving to a csv file
        directorynameDFs = "averagedData"
        if not os.path.exists(directorynameDFs):
            os.makedirs(directorynameDFs)
        DF = pd.DataFrame({"r [mm]": pointsRadial, "Uz [m/s]": Uz_azim_avg, 
                            "k (modelled) [m^2/s^2]": k_mod_azim_avg, "k (resolved) [m^2/s^2]": k_res_azim_avg,
                            "rms (modelled) [m/s]": rms_mod_azim_avg, "rms (resolved) [m/s]": rms_res_azim_avg})
        DF.to_csv(path_or_buf=directorynameDFs+"/CA"+crankAngles[CA_Counter]+"plane"+planeNum, index=False)

        #loading experimental and DNS data for reference
        location = "/lustre/home/ioi001/myrepos/imperialcollegeaveraging/referenceData/"
        exp_Uz = np.loadtxt(location+"experimental/Uz/CA"+crankAngles[CA_Counter]+"plane"+planeNum+"_Uz.csv",delimiter=",",skiprows=1)
        DNS_Uz = np.loadtxt(location+"DNS/Uz/CA"+crankAngles[CA_Counter]+"plane"+planeNum+"_Uz.csv",delimiter=",",skiprows=1)
        exp_rms = np.loadtxt(location+"experimental/rms/CA"+crankAngles[CA_Counter]+"plane"+planeNum+"_rms.csv",delimiter=",",skiprows=1)
        DNS_rms = np.loadtxt(location+"DNS/rms/CA"+crankAngles[CA_Counter]+"plane"+planeNum+"_rms.csv",delimiter=",",skiprows=1)
        DNS_k = np.loadtxt(location+"DNS/k/CA"+crankAngles[CA_Counter]+"plane"+planeNum+"_k.csv",delimiter=",",skiprows=1)

        pointsRadial_mm = pointsRadial / R #radial location into millimetres
        Uz_normed = Uz_azim_avg / avg_piston_v #axial velocity normalized with average piston speed
        k_res_normed = k_res_azim_avg / avg_piston_v ** 2 #resolved k normalized with square of average piston speed
        k_mod_normed = k_mod_azim_avg / avg_piston_v ** 2 #modelled k normalized with square of average piston speed
        DNS_k_normed = DNS_k[:,1] / avg_piston_v ** 2 #DNS k normalized with square of average piston speed
        rms_res_normed = rms_res_azim_avg / avg_piston_v #resolved rms of axial velocity normalized with average piston speed
        rms_mod_normed = rms_mod_azim_avg / avg_piston_v #modelled rms of axial velocity normalized with average piston speed
        rms_tot_normed = rms_tot_azim_avg / avg_piston_v 
        
        #1D interpolation of the DNS data to the radial grid points
        DNS_Uz_interpolated = np.interp(pointsRadial, DNS_Uz[:,0] / 1000, DNS_Uz[:,1])
        DNS_k_interpolated = np.interp(pointsRadial, DNS_k[:,0] / 1000, DNS_k_normed)
        
        #Summing the mean square errors between simulated and DNS data for each plane (average calculated later) 
        MSE_Uz_CA += np.average((Uz_normed - DNS_Uz_interpolated) ** 2)
        MSE_k_CA += np.average((k_mod_normed + k_res_normed - DNS_k_interpolated) ** 2)

        MAE_Uz_CA += np.average(np.absolute(Uz_normed - DNS_Uz_interpolated))
        MAE_k_CA += np.average(np.absolute(k_mod_normed + k_res_normed - DNS_k_interpolated))

        R_mm = R * 1000

        #plots for axial velocity
        ax[planeCounter,0].plot(exp_Uz[:,0] / R_mm, exp_Uz[:,1], 'o', color='r', label="Experimental")
        ax[planeCounter,0].plot(DNS_Uz[:,0] / R_mm, DNS_Uz[:,1], linestyle="dashed", color='g', label="DNS")
        if comparisonMode:
            ax[planeCounter,0].plot(pointsRadial_mm , Uz_normed, color='c', label="Simulation A")
        else:
            ax[planeCounter,0].plot(pointsRadial_mm , Uz_normed, color='c', label="Simulation")

        
        ax_Uz[planeCounter].plot(exp_Uz[:,0] / R_mm, exp_Uz[:,1], 'o', color='r', label="Experimental")
        ax_Uz[planeCounter].plot(DNS_Uz[:,0] / R_mm, DNS_Uz[:,1], linestyle="dashed", color='g', label="DNS")
        if comparisonMode:
            ax_Uz[planeCounter].plot(pointsRadial_mm , Uz_normed, color='c', label="Simulation A")
        else:
            ax_Uz[planeCounter].plot(pointsRadial_mm , Uz_normed, color='c', label="Simulation")


        #plots for average turbulent kinetic energy
        ax[planeCounter,1].plot(DNS_k[:,0] / R_mm, DNS_k_normed, linestyle="dashed", color='g')#, label="DNS")
        ax[planeCounter,1].plot(pointsRadial_mm , k_mod_normed, color='c')#, label="Simulation, modelled")
        ax[planeCounter,1].plot(pointsRadial_mm, k_res_normed, color='m', label="Simulation, resolved")
        ax[planeCounter,1].plot(pointsRadial_mm, k_res_normed + k_mod_normed, color='tab:orange')#, label="Simulation, total")

        ax_k[planeCounter].plot(DNS_k[:,0] / R_mm, DNS_k_normed, linestyle="dashed", color='g', label="DNS")
        #ax_k[planeCounter].plot(pointsRadial_mm , k_mod_normed, color='c')#, label="Simulation, modelled")
        #ax_k[planeCounter].plot(pointsRadial_mm, k_res_normed, color='m', label="Simulation, resolved")
        if comparisonMode:
            ax_k[planeCounter].plot(pointsRadial_mm, k_res_normed + k_mod_normed, color='c', label="Simulation C,\n total")
            ax_k[planeCounter].plot(pointsRadial_mm, k_mod_normed, color='b', linestyle="dashdot", label="Simulation C,\n modelled")
        else:
            ax_k[planeCounter].plot(pointsRadial_mm, k_res_normed + k_mod_normed, color='c', label="Simulation")
            ax_k[planeCounter].plot(pointsRadial_mm, k_mod_normed, color='b', linestyle="dashdot", label="Simulation, modelled")



        #plots for root mean square of axial velocity
        ax[planeCounter,2].plot(exp_rms[:,0] / R_mm, exp_rms[:,1], 'o', color='r')#, label="Experimental")
        ax[planeCounter,2].plot(DNS_rms[:,0] / R_mm, DNS_rms[:,1], linestyle="dashed", color='g')#, label="DNS")
        ax[planeCounter,2].plot(pointsRadial_mm , rms_res_normed, color='m')#, label="Simulation, resolved")
        ax[planeCounter,2].plot(pointsRadial_mm, rms_mod_normed, color='c', linestyle="dashdot", label="Simulation, modelled")
        ax[planeCounter,2].plot(pointsRadial_mm, rms_tot_normed, color='tab:orange', label="Simulation, total")

        if comparisonMode:
            for comparisonCase in comparisonCases:
                    fileName = "../imperialcollege_"+comparisonCase+"/averagedData/CA"+crankAngles[CA_Counter]+"plane"+planeNum
                    data_comparison = pd.read_csv(fileName,usecols=["r [mm]","Uz [m/s]","k (modelled) [m^2/s^2]","k (resolved) [m^2/s^2]"])
                    
                    r_comparison = data_comparison["r [mm]"].to_numpy()
                    Uz_comparison = data_comparison["Uz [m/s]"].to_numpy()
                    k_comparison = data_comparison["k (modelled) [m^2/s^2]"].to_numpy()+data_comparison["k (resolved) [m^2/s^2]"].to_numpy()
                    k_mod_comparison = data_comparison["k (modelled) [m^2/s^2]"].to_numpy()

                    #print(r_comparison * 1000)
                    #print(Uz_comparison / avg_piston_v)

                    ax[planeCounter,0].plot(r_comparison / R, Uz_comparison / avg_piston_v, color="y", label="Simulation B")
                    ax[planeCounter,1].plot(r_comparison / R, k_comparison / avg_piston_v ** 2, color="y", label="Simulation B,\n total")
                    ax[planeCounter,1].plot(r_comparison / R, k_mod_comparison / avg_piston_v ** 2, color="r", linestyle="dotted", label="Simulation B,\n modelled")

                    ax_Uz[planeCounter].plot(r_comparison / R, Uz_comparison / avg_piston_v, color="y", label="Simulation B")
                    ax_k[planeCounter].plot(r_comparison / R, k_comparison / avg_piston_v ** 2, color="y", label="Simulation B,\n total")
                    ax_k[planeCounter].plot(r_comparison / R, k_mod_comparison / avg_piston_v ** 2, color="r", linestyle="dotted", label="Simulation B,\n modelled")


        #vertical limits of plots
        ax[planeCounter,0].set_ylim(plotVerticalLimit_Uz[CA_Counter])
        ax_Uz[planeCounter].set_ylim(plotVerticalLimit_Uz[CA_Counter])
        ax[planeCounter,1].set_ylim(plotVerticalLimit_k[CA_Counter])
        ax_k[planeCounter].set_ylim(plotVerticalLimit_k[CA_Counter])
        ax[planeCounter,2].set_ylim(plotVerticalLimit_rms[CA_Counter])

        #horizontal limits of plots
        ax[planeCounter,0].set_xlim([0, 1])
        ax_Uz[planeCounter].set_xlim([0, 1])
        ax[planeCounter,1].set_xlim([0, 1])
        ax_k[planeCounter].set_xlim([0, 1])
        ax[planeCounter,2].set_xlim([0, 1])

        #cut plane vertical locations as titles of individual plots
        ax[planeCounter,0].set_title("z = -"+planeNum+" mm", y=plotIndividualPlotTitleY[CA_Counter])#, pad=-14
        ax_Uz[planeCounter].set_title("z = -"+planeNum+" mm", y=plotIndividualPlotTitleY[CA_Counter])#, pad=-14
        ax[planeCounter,1].set_title("z = -"+planeNum+" mm", y=plotIndividualPlotTitleY[CA_Counter])
        ax_k[planeCounter].set_title("z = -"+planeNum+" mm", y=plotIndividualPlotTitleY[CA_Counter])
        ax[planeCounter,2].set_title("z = -"+planeNum+" mm", y=plotIndividualPlotTitleY[CA_Counter])

        #titles of plot columns
        labelax[0].set_title("Average axial velocity")
        labelax[1].set_title("Average turbulent kinetic energy")
        labelax[2].set_title("Root mean square of axial velocity")

        #cleans tick mark area
        labelax[0].tick_params(bottom=False, left=False, labelcolor='w')
        labelax[1].tick_params(bottom=False, left=False, labelcolor='w')
        labelax[2].tick_params(bottom=False, left=False, labelcolor='w')

        ax[planeCounter,0].yaxis.set_ticks(np.arange(*(plotVerticalLimit_Uz[CA_Counter]),plotTickMarkFrequency_Uz[CA_Counter]))
        ax_Uz[planeCounter].yaxis.set_ticks(np.arange(*(plotVerticalLimit_Uz[CA_Counter]),plotTickMarkFrequency_Uz[CA_Counter]))
        ax[planeCounter,1].yaxis.set_ticks(np.arange(*(plotVerticalLimit_k[CA_Counter]),plotTickMarkFrequency_k[CA_Counter]))
        ax_k[planeCounter].yaxis.set_ticks(np.arange(*(plotVerticalLimit_k[CA_Counter]),plotTickMarkFrequency_k[CA_Counter]))
        ax[planeCounter,2].yaxis.set_ticks(np.arange(*(plotVerticalLimit_rms[CA_Counter]),plotTickMarkFrequency_rms[CA_Counter]))

        #ax[planeCounter,1].yaxis.set_ticks(np.arange(-20,20,0.25))

        labelax[0].set_xlabel("$r / R_c$",fontsize=10)
        labelax[0].set_ylabel(r'$\langle U_z \rangle _E / U_{p, mean}$',fontsize=12)
        labelax[1].set_xlabel("$r / R_c$",fontsize=10)
        labelax[1].set_ylabel(r'$\langle k \rangle _E / U_{p, mean}^2$',fontsize=12)
        labelax[2].set_xlabel("$r / R_c$",fontsize=10)
        labelax[2].set_ylabel(r'$U_{z, rms} / U_{p, mean}$',fontsize=12)

        ax[planeCounter,0].grid(visible=True)
        ax_Uz[planeCounter].grid(visible=True)
        ax[planeCounter,1].grid(visible=True)
        ax_k[planeCounter].grid(visible=True)
        ax[planeCounter,2].grid(visible=True)

        planeCounter += 1 #increase counter when moving to next plane

    #Summing the mean square errors together after averaging between planes
    MSE_Uz += MSE_Uz_CA / planeCounter
    MSE_k += MSE_k_CA / planeCounter

    MAE_Uz += MAE_Uz_CA / planeCounter
    MAE_k += MAE_k_CA / planeCounter

    ax_Uz[int(np.floor(len(CA_planes) / 2))].set_ylabel(r'$\langle U_z \rangle _E / U_{p, mean}$',fontsize=12)
    ax_k[int(np.floor(len(CA_planes) / 2))].set_ylabel(r'$\langle k \rangle _E / U_{p, mean}^2$',fontsize=12)

    ax_Uz[len(CA_planes)-1].set_xlabel("$r / R_c$",fontsize=12)
    ax_k[len(CA_planes)-1].set_xlabel("$r / R_c$",fontsize=12)

    lines_labels = [AX.get_legend_handles_labels() for AX in ax[-1,:]]
    lines, labels = [sum(lol1, []) for lol1 in zip(*lines_labels)]
    fig.legend(lines, labels, loc="lower center", ncol=len(labels))

    lines_labels_Uz = [AX_Uz.get_legend_handles_labels() for AX_Uz in ax_Uz]
    lines_Uz, labels_Uz = [sum(lol2, []) for lol2 in zip(*lines_labels_Uz)]
    fig_Uz.legend(lines_Uz[0:3+comparisonMode], labels_Uz[0:3+comparisonMode], loc="center right", ncol=1, bbox_to_anchor=(1,0.8))#len(labels_Uz))

    lines_labels_k = [AX_k.get_legend_handles_labels() for AX_k in ax_k]
    lines_k, labels_k = [sum(lol3, []) for lol3 in zip(*lines_labels_k)]
    fig_k.legend(lines_k[0:(3+2*comparisonMode)], labels_k[0:(3+2*comparisonMode)], loc="center right", ncol=1, bbox_to_anchor=(1,0.8))#len(labels_k))

    #fig_Uz.legend(lines, labels, loc="lower center", ncol=len(labels))
    #fig_k.legend(lines, labels, loc="lower center", ncol=len(labels))
    
    cycles=len(secondary_CA)
    fig.suptitle("Crank angle: "+crankAngles[CA_Counter]+" deg, "+str(cycles)+" cycles", fontsize=15)

    #fig.subplots_adjust(hspace=0)
    #fig_Uz.subplots_adjust(hspace=0)
    #fig_k.subplots_adjust(hspace=0)

    fig.set_size_inches(14,8)
    if CA_Counter == 0:
        fig_Uz.set_size_inches(9,6.5)
        fig_k.set_size_inches(9,6.5)
    else:
        fig_Uz.set_size_inches(6,9)
        fig_k.set_size_inches(6,9)

    fig_Uz.suptitle(crankAngles[CA_Counter]+r"$^\circ$", fontsize=15)
    fig_k.suptitle(crankAngles[CA_Counter]+r"$^\circ$", fontsize=15)

    fig.tight_layout(h_pad=0)
    fig_Uz.tight_layout(h_pad=0,rect=[0,0,0.78,1])
    fig_k.tight_layout(h_pad=0,rect=[0,0,0.78,1])

    directorynamePlots = "averagePlots"
    if not os.path.exists(directorynamePlots):
        os.makedirs(directorynamePlots)
    fig.savefig(fname=directorynamePlots+"/"+crankAngles[CA_Counter])
    fig_Uz.savefig(fname=directorynamePlots+"/"+crankAngles[CA_Counter]+"_Uz")
    fig_k.savefig(fname=directorynamePlots+"/"+crankAngles[CA_Counter]+"_k")

    #plt.show()

    CA_Counter += 1

#Averaging the mean square errors between crank angles for a single value from the simulation 
MSE_Uz = MSE_Uz / CA_Counter
MSE_k = MSE_k / CA_Counter

MAE_Uz = MAE_Uz / CA_Counter
MAE_k = MAE_k / CA_Counter

#print("MSE_Uz",MSE_Uz)
#print("MSE_k",MSE_k)

#file = open("MSEvalues", "w")
#file.write("MSE of Uz: "+MSE_Uz+" MSE of k: "+MSE_k)

DF2 = pd.DataFrame({"MSE of Uz" : [MSE_Uz], "MSE of k" : [MSE_k]})
DF2.to_csv("MSEvalues", index=False)

DF3 = pd.DataFrame({"MAE of Uz" : [MAE_Uz], "MAE of k" : [MAE_k]})
DF3.to_csv("MAEvalues", index=False)