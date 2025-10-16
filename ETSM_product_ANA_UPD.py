import os
import sys
import imgD_process
from datetime import datetime

# use_example: python Preprocess_MODIS_tmp_UPD_certain '20210228'
if __name__ == '__main__':
    try:
        time = datetime.now().strftime('%Y%m%d')
        # time  = '20210225'
        year = time[0:4]
        month = time[4:6]
        day = time[6:8]
        doy = imgD_process.date2doy(int(year), int(month), int(day))
        # doyp for the LAI downlo
        yearp = year
        doyp = doy - 2
        if doyp <= 0 :
            year0 = int(year) - 1
            if year0 % 4 == 0 and (year0 % 100 != 0 or year0 % 400 == 0):
                doyc0 = 366
            else:
                doyc0 = 365
            yearp = str(year0)
            doyp = doyc0 + doyp
        doyp = str(doy - 2).zfill(3)
        # get information for month and day
        timex = yearp + str(doyp)
        mmddp = imgD_process.JulianDate_to_MMDD(yearp, doyp)
        timep = yearp + mmddp
        # download modis data for doyc and doyp
        os.system('cd /home/phao/code/watersmart')
        # os.system('bash modisDailyDownload_2020.sh ' + timec + ' ' + MODIS_root_path)
        # os.system('bash modisDailyDownload_2020.sh ' + timep + ' ' + MODIS_root_path)
        # process MODIS data
        imgD_process.calculate_ETSM_ANA_IMG(timep)
        #write the time list txt file
        txt_file = '/home/phao/Watersmart_2020/product/final/datalist.txt'
        with open(txt_file, 'w') as f:
            f.write(timex)
    except Exception as e:
        # print(sys.argv)
        print(e)

 