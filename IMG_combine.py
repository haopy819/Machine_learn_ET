import glob
import numpy as np
from osgeo import gdal,osr,ogr
import imgD_process

ET_clear_path = '/home/phao/Watersmart_2020/product/ET_clear/'
ET_cloud_path = '/home/phao/Watersmart_2020/product/ET_cloud/'
SM_clear_path = '/home/phao/Watersmart_2020/product/SM_clear/'
SM_cloud_path = '/home/phao/Watersmart_2020/product/SM_cloud/'
ET_final_path = '/home/phao/Watersmart_2020/product/final/ET/'
SM_final_path = '/home/phao/Watersmart_2020/product/final/SM/'

def image_combine(clear_file, cloud_file, output_file):
    geo_file = gdal.Open(clear_file, gdal.GA_ReadOnly)
    #para_srs = osr.SpatialReference();
    array_clear = imgD_process.readtiff(clear_file)
    array_cloud = imgD_process.readtiff(cloud_file)
    array_out = array_clear
    array_out[np.where(array_clear==0)] = array_cloud[np.where(array_clear==0)]
    RS_size = array_clear.shape
    out_x = RS_size[0]
    out_y = RS_size[1]
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(output_file, out_y, out_x, 1, gdal.GDT_Float32)
    outRaster.SetGeoTransform(geo_file.GetGeoTransform())
    outRaster.SetProjection(geo_file.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_out)
    outRaster = None

year = '2020'
for doy in range(1,367):
    doyx = str(doy).zfill(3)
    mmdd = imgD_process.JulianDate_to_MMDD(year, doyx)
    file_ET_clear = ET_clear_path + 'ET_clear_' + year + mmdd + '.tif'
    file_ET_cloud = ET_cloud_path + 'ET_cloud_' + year + mmdd + '.tif'
    file_SM1_clear = SM_clear_path + 'SM1_clear_' + year + mmdd + '.tif'
    file_SM1_cloud = SM_cloud_path + 'SM1_cloud_' + year + mmdd + '.tif'
    file_SM2_clear = SM_clear_path + 'SM2_clear_' + year + mmdd + '.tif'
    file_SM2_cloud = SM_cloud_path + 'SM2_cloud_' + year + mmdd + '.tif'
    file_SM3_clear = SM_clear_path + 'SM3_clear_' + year + mmdd + '.tif'
    file_SM3_cloud = SM_cloud_path + 'SM3_cloud_' + year + mmdd + '.tif'
    file_ET_final = ET_final_path + 'ET_IMG_' + year + mmdd + '.tif'
    file_SM1_final = SM_final_path + 'SM1_IMG_' + year + mmdd + '.tif'
    file_SM2_final = SM_final_path + 'SM2_IMG_' + year + mmdd + '.tif'
    file_SM3_final = SM_final_path + 'SM3_IMG_' + year + mmdd + '.tif'
    image_combine(file_ET_clear, file_ET_cloud, file_ET_final)
    image_combine(file_SM1_clear, file_SM1_cloud, file_SM1_final)
    image_combine(file_SM2_clear, file_SM2_cloud, file_SM2_final)
    image_combine(file_SM3_clear, file_SM3_cloud, file_SM3_final)
    print(doyx)

