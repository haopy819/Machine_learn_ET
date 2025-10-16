import netCDF4 as nc
import numpy as np
import glob
import shutil
import pandas as pd

#change the rainrate of the NSM files as 5 for all pixels
def change_value_PREPrate(nc_file, value):
    #readfile
    file = nc.Dataset(nc_file, 'r+')
    array_prep = file.variables['rainrate_nwm'][:]
    array_prep[:]=value
    file.variables['rainrate_nwm'][:] = array_prep
    file.close()
    print('done')

def change_pixel_PREPrate(nc_file, value, index_1, index_2):
    file = nc.Dataset(nc_file, 'r+')
    array_prep = file.variables['rainrate_nwm'][:]
    array_prep[0,index_1, index_2]=value
    file.variables['rainrate_nwm'][:] = array_prep
    file.close()
    print('done')

# usage:
if __name__ == '_main_':
    nc_ori_path = '/home/mbarlage/data/LDASIN/analysis/'
    nc_tmp_path = '/home/phao/Watersmart/nc_change/'
    record_csv = '/home/phao/Watersmart/nc_change/record.csv'
    csv_data = pd.read_csv(record_csv, low_memory = False)
    csv_df = pd.DataFrame(csv_data)
    dates = csv_df['Date']
    values = csv_df['value']
    lons = csv_df['Lon']
    lats = csv_df['Lat']
    x_index = csv_df['x_index']
    y_index = csv_df['y_index']
    IDs = csv_df['ID']
    for i in IDs:
        date_temp = str(dates[i-1])
        nc_file = glob.glob(nc_tmp_path + date_temp + '*')
        if len(nc_file) == 0:
            ori_file = glob.glob(nc_ori_path + date_temp + '00*')
            tmp_nc_name = shutil.copy(ori_file[0],nc_tmp_path)
        else:
            tmp_nc_name = nc_file[0]
        change_pixel_PREPrate(tmp_nc_name, values[i-1], x_index[i-1], x_index[i-1])
        print(i)
    #nc_files = glob.glob(nc_tmp_path + '*.LDASIN_DOMAIN1')
    #change_value_PREPrate(nc_files[0], 5)
