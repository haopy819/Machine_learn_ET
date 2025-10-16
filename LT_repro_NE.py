from osgeo import gdal
import imgD_process
import glob

year = '2018'
options = gdal.WarpOptions(format='GTiff', srcSRS='EPSG:32614', dstSRS='EPSG:4326')
LT_path = '/home/phao/Watersmart_2020/30m/'
input_path = LT_path + 'P030R031/'
output_path = LT_path + 'Repro/P030R031/'
for doy_i in range(181,301):
    doy = str(doy_i + 1).zfill(3)
    MMDD = imgD_process.JulianDate_to_MMDD(year, doy)
    input_path_tmp = input_path + year + MMDD + '/'
    input_file = glob.glob(input_path_tmp + '*.tif')
    output_file = output_path + year + doy + 'LT_pro.tif'
    gdal.Warp(output_file, input_file[0], options=options)