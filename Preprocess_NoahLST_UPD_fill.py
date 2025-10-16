import os
import sys
import glob
import mete_data_NTD
import imgD_process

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

def Noah_LST_process(year, doy_i):
    MOD_file_name = geo_file[0]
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
    LST_names = mete_data_NTD.NoahLST2tif_X1(file_doy[0], hourly_path)
    tmp_file = LST_names
    file_loc = tmp_file.find('.tif')
    tmp_name = tmp_file[file_loc-13: file_loc]
    out_file = use_doy_path + tmp_name + '_Noah.tif'
    imgD_process.repro2imgpro(tmp_file, out_file, geo_file[0])
    hourly_tmp_files = glob.glob(hourly_path + '*.tif')
    for file in hourly_tmp_files:
        os.remove(file)

#use_example: python Preprocess_MODIS_tmp_UPD_certain '20210228'
if __name__ == '__main__':
    try:
        #MODIS_root_path = '/home/phao/Watersmart_2020/MODIS'
        time = sys.argv[1]
        #time  = '20210225'
        year = time[0:4]
        month = time[4:6]
        day= time[6:8]
        doy = imgD_process.date2doy(int(year), int(month), int(day))
        #doyp for the LAI download
        doyc = doy
        doyp = doyc - 4
        if doyc <= 0:
            doyc = 1
        elif doyp <= 0:
            doyp = 1
        #get information for month and day
        mmddc = imgD_process.JulianDate_to_MMDD(year, doyc)
        mmddp = imgD_process.JulianDate_to_MMDD(year, doyp)
        yearc = year
        monthc = mmddc[0:2]
        dayc = mmddc[2:4]
        yearp = year
        monthp = mmddp[0:2]
        dayp = mmddp[2:4]
        timec = yearc + '.' + monthc + '.' + dayc
        timep = yearp + '.' + monthp + '.' + dayp
        #download modis data for doyc and doyp
        os.system('cd /home/phao/code/watersmart')
        #os.system('bash modisDailyDownload_2020.sh ' + timec + ' ' + MODIS_root_path)
        #os.system('bash modisDailyDownload_2020.sh ' + timep + ' ' + MODIS_root_path)
        #process MODIS data
        Noah_LST_process(year, doyc-1)
    except Exception as e:
        #print(sys.argv)
        print(e)