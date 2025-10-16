import os
import sys
import glob
import numpy as np
from osgeo import gdal
import mete_dataD
import mete_data_NTD
import MODIS_data
import imgD_process
import img_convert
import shutil
from datetime import datetime

#convert the mete nc files to tif
NoahSM_data_path = '/home/phao/Watersmart_2020/NoahSM/'
NoahLST_data_path = '/home/phao/Watersmart_2020/Noah_nc/'
#para_path_path ='/home/phao/Watersmart/para/2020NT/'
hourly_path = '/home/phao/Watersmart_2020/hourly/'
#hourly_path_out = '/home/phao/Watersmart_2020/hourly/'
use_data_path = '/home/phao/Watersmart_2020/use/'
record_path = '/home/phao/Watersmart_2020/use/record/'
#HRLDAS_path = '/home/hzhao/data/output/analysis/'
#mete_path = '/home/phao/Watersmart/metedata/';
#cdl_path = '/home/phao/Watersmart/cdl/'
#temp_path = '/home/phao/Watersmart/temp/'
#valid_path = '/home/phao/Watersmart/para/2020NT/'
geo_file = glob.glob('/home/phao/Watersmart_2020/use/geo*.tif')

year = '2021';
MOD_file_name = geo_file[0]
for doy_i in range(0,181):
    doy = str(doy_i + 1).zfill(3)
    use_doy_path = use_data_path + year + doy + '/'
    # doy of the previous day
    # doy_i = int(doy) - 1
    #doyp = str(doy_i).zfill(3)
    MMDD = mete_data_NTD.JulianDate_to_MMDD(year, doy)
    #soil moisture
    #file_doy = glob.glob(NoahSM_data_path + '*' + year + MMDD + '.1600*.nc4')
    #SM_names = mete_data_NTD.NoahSM2tif(file_doy[0],hourly_path)
    #for tmp_file in SM_names:
    #    file_loc = tmp_file.find('.tif')
    #    tmp_name = tmp_file[file_loc-11: file_loc]
    #    out_file = record_path + tmp_name + '.tif'
    #    imgD_process.repro2imgpro(tmp_file, out_file, geo_file[0])
    #LST
    file_doy = glob.glob(NoahLST_data_path + '*' + year + MMDD + '.1600*.nc')
    LST_names = mete_data_NTD.NoahLST2tif(file_doy[0], hourly_path)
    tmp_file = LST_names
    file_loc = tmp_file.find('.tif')
    tmp_name = tmp_file[file_loc-11: file_loc]
    out_file = use_doy_path + tmp_name + '_Noah.tif'
    imgD_process.repro2imgpro(tmp_file, out_file, geo_file[0])
    hourly_tmp_files = glob.glob(hourly_path + '*.tif')
    for file in hourly_tmp_files:
        os.remove(file)