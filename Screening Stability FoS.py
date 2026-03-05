##Screening Stability FoS
##the script is to run slope stability screening over a specific area, and then to output asc grids of FoS and Fos larger than a specific value
##by CSu 22/03/2021

import sys
import os
import math
import numpy as np

##A.1 Input asc grids: elevation and slope
in_file_slope='Slope_Merpati_Ridge_Res5m_t1.asc'
name_out_file_FoS='Fos_Merpati_Ridge_Res5m_t1_'
##A.2 Input parameters
#A.2.1 case
cases=['ELE','ALE']
PGAs=[0.14,0.21]

#A.2.2
#Input various factors to apply to PGA
topo_factor = 1.0;
load_factor = 1.0;
seismic_k_factor = 0.3
#Input strength ratio - monotonic undrained strength over vertical effective stress
s_ratio_mono = 16/8.8/9 #2.5/5.5
#Input Strength_factor to account for cyclic/rate effects etc, put '%' in front of line not used
#s_factor = 1.0 # Static Case
s_factor = 0.75 #0.86 # Earthquake Case
#Input material factor
material_factor = 1.0;
#Input Gamma ratio, g/g' ratio
gamma_ratio = 19.0/9.0 #15.5/5.5
#Calculate Undrained shear strength ratio
s_ratio = 0.15 #s_ratio_mono*s_factor/material_factor


#Specify slope angle in degrees beyond which soil profile is overconsolidated
#slope_angle_drape = 20
#slope_val = SLOPE(i,j)*math.pi()/180
#FOS_calc = (a*log(SLOPE(i,j))+b)* exp((c*log(SLOPE(i,j))+d)*kh)* s_ratio
for i in range(len(cases)):
#Calculate seismic acceleration to apply in model, in units of g
    pga=PGAs[i]
    kh = pga*seismic_k_factor*topo_factor*load_factor
    ##B.1 Processing asc grid
    #header
    with open(in_file_slope,'r') as f1:
       lines=list(line for line in f1)
       for line in lines[:6]:
          if 'ncols' in line:
             num_cols=int(line.split()[1])
          elif 'nrows' in line:
             num_rows=int(line.split()[1])
          elif 'xllcorner' in line:
             xlow = float(line.split()[1])
          elif 'yllcorner' in line:
             ylow = float(line.split()[1])
          elif 'cellsize' in line:
             size_cell = float(line.split()[1])
          else:
             pass
    #generation of the header
    header = "ncols        {0}\n".format(num_cols)
    header += "nrows        {0}\n".format(num_rows)
    header += "xllcorner    {0:.3f}\n".format(xlow)
    header += "yllcorner    {0:.3f}\n".format(ylow)
    header += "cellsize     {0}\n".format(size_cell)
    header += "NODATA_value -9999.0\n"
    
    ##read & crop data block(two-dimensional array)
    ##some thinking: asc-grid ncols/nrows represent the number of nodes in each direction not the number of cells?
    ##thus num_nodes = num_cells + 1
    ascii_grid=np.loadtxt(in_file_slope,skiprows=6)
    mask=(ascii_grid>=60)
    asc_grid_a=np.copy(ascii_grid)
    asc_grid_a[mask]=-9999.000
    slope_val=asc_grid_a*math.pi/180
    FOS_calc_a = s_ratio/((np.cos(slope_val)*np.sin(slope_val))+(gamma_ratio*kh*(np.cos(slope_val)*np.cos(slope_val))))
    mask=(slope_val<0)
    FOS_calc=np.copy(FOS_calc_a)
    FOS_calc[mask]=-9999.000
    #num_rows = ascii_grid.shape[0]
    #num_cols = ascii_grid.shape[1]
    #print('Number of Rows: ', num_rows)
    #print('Number of Columns: ', num_cols)
    
          
    ##write tt3 file
    out_file_FoS=name_out_file_FoS+cases[i]+'.asc'
    with open(out_file_FoS, "w") as f:
       f.write(header)
       np.savetxt(f, FOS_calc,fmt="%1.3f") 
