import os
import sys
import imgD_process

# use_example: python Preprocess_MODIS_tmp_UPD_certain '20210228'
if __name__ == '__main__':
    try:
        time = sys.argv[1]
        # time  = '20210225'
        year = time[0:4]
        month = time[4:6]
        day = time[6:8]
        doy = str(imgD_process.date2doy(int(year), int(month), int(day))).zfill(3)
        # doyp for the LAI downlo
        # get information for month and day
        timex = year + doy
        # download modis data for doyc and doyp
        os.system('cd /home/phao/code/watersmart')
        # os.system('bash modisDailyDownload_2020.sh ' + timec + ' ' + MODIS_root_path)
        # os.system('bash modisDailyDownload_2020.sh ' + timep + ' ' + MODIS_root_path)
        # process MODIS data
        imgD_process.calculate_ETSM_ANA_IMG(timex)
    except Exception as e:
        # print(sys.argv)
        print(e)