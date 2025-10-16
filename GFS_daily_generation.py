import netCDF4 as nc
import numpy as np
from osgeo import gdal,osr,ogr
import glob
import os

def daily_GFS_PREP(use_list, outname):
    temp_file = nc.Dataset(use_list[0]);
    Lat = temp_file.variables['south_north'][:]
    Lon = temp_file.variables['west_east'][:]
    gfs_srs = osr.SpatialReference();
    # wkt='PROJCS["USA_Contiguous_Albers_Equal_Area_Conic",GEOGCS["GCS_North_American_1983",DATUM["D_North_American_1983",SPHEROID["GRS_1980",6378137,298.257222101]],PRIMEM["Greenwich",0],UNIT["Degree",0.017453292519943295]],PROJECTION["Albers"],PARAMETER["False_Easting",0],PARAMETER["False_Northing",0],PARAMETER["central_meridian",-96],PARAMETER["Standard_Parallel_1",29.5],PARAMETER["Standard_Parallel_2",45.5],PARAMETER["latitude_of_origin",37.5],UNIT["Meter",1]]'
    wkt = 'PROJCS["USA_Contiguous_Albers_Equal_Area_Conic",GEOGCS["GCS_North_American_1983",DATUM["D_North_American_1983",SPHEROID["GRS_1980",6378137,298.257222101]],PRIMEM["Greenwich",0],UNIT["Degree",0.017453292519943295]],PROJECTION["Albers"],PARAMETER["False_Easting",0],PARAMETER["False_Northing",0],PARAMETER["central_meridian",-96],PARAMETER["Standard_Parallel_1",29.5],PARAMETER["Standard_Parallel_2",45.5],PARAMETER["latitude_of_origin",23],UNIT["Meter",1]]'
    gfs_srs.ImportFromWkt(wkt);
    # Lon_Res = file.DX
    # Lat_Res = file.DY
    gfs_N_Lat = len(Lat);
    gfs_N_Lon = len(Lon);
    gfs_LonMin, gfs_LatMax, gfs_LonMax, gfs_LatMin = [Lon.min(), Lat.max(), Lon.max(), Lat.min()];
    gfs_Lon_Res = (gfs_LonMax - gfs_LonMin) / (float(gfs_N_Lon) - 1);
    gfs_Lat_Res = (gfs_LatMax - gfs_LatMin) / (float(gfs_N_Lat) - 1);
    array_exp = np.asarray(temp_file.variables['rainrate_gfs'])[0]
    array_PREP_out = array_exp - array_exp
    array_PREP_new = array_exp - array_exp
    PREP_img_size = array_PREP_out.shape
    for file_name in use_list:
        file = nc.Dataset(file_name)
        PREP_array = np.asarray(file.variables['rainrate_gfs'])[0]
        PREP_array[np.where(PREP_array == 9.96921e+36)] = 0
        #print(PREP_array.max())
        array_PREP_out = array_PREP_out + PREP_array * 3600
    for i in range(int(PREP_img_size[0])):
        array_PREP_new[i, :] = array_PREP_out[PREP_img_size[0] - 1 - i, :]
    # output PREP
    driver = gdal.GetDriverByName('GTiff');
    #out_tif_name = path_out + 'Daily_PREP_' + datec + '.tif';
    out_tif = driver.Create(outname, gfs_N_Lon, gfs_N_Lat, 1, gdal.GDT_Float32);
    geotransform = (gfs_LonMin, gfs_Lon_Res, 0, gfs_LatMax, 0, -gfs_Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    # srs = osr.SpatialReference();
    # srs.ImportFromWkt(proj);
    out_tif.SetProjection(gfs_srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(array_PREP_new)
    out_tif.FlushCache()
    out_tif = None
    return 0

def GFS_daily_PREP(path_GFS, path_out, time):
    #get folder name
    input_folder = path_GFS + time + '/'
    output_folder = path_out + time + '/'
    if os.path.exists(output_folder) == False:
        os.makedirs(output_folder)
    #get the files in the input folder
    input_files = glob.glob(input_folder + '*')
    input_files.sort()
    #file for day 1
    file1 = input_files[0]
    loc_index = file1.find('.LDASIN')
    use_list = input_files[0:24]
    outname = output_folder + 'Daily_GFS_PREP_' + file1[loc_index - 10 : loc_index - 2] + '.tif'
    daily_GFS_PREP(use_list, outname)
    #file for day 2
    file2 = input_files[24]
    loc_index = file2.find('.LDASIN')
    use_list = input_files[24:48]
    outname = output_folder + 'Daily_GFS_PREP_' + file2[loc_index - 10 : loc_index - 2] + '.tif'
    daily_GFS_PREP(use_list, outname)
    #file for day 3
    file3 = input_files[48]
    loc_index = file3.find('.LDASIN')
    use_list = input_files[48:72]
    outname = output_folder + 'Daily_GFS_PREP_' + file3[loc_index - 10 : loc_index - 2] + '.tif'
    daily_GFS_PREP(use_list, outname)
    #file for day 4
    file4 = input_files[72]
    loc_index = file4.find('.LDASIN')
    use_list = input_files[72:96]
    outname = output_folder + 'Daily_GFS_PREP_' + file4[loc_index - 10 : loc_index - 2] + '.tif'
    daily_GFS_PREP(use_list, outname)
    #file for day 5
    file5 = input_files[96]
    loc_index = file5.find('.LDASIN')
    use_list = input_files[96:120]
    outname = output_folder + 'Daily_GFS_PREP_' + file5[loc_index - 10 : loc_index - 2] + '.tif'
    daily_GFS_PREP(use_list, outname)
    return 0

#test examples
path_GFS = '/home/mbarlage/data/LDASIN/GFS/'
path_out = '/home/phao/Watersmart/MCET/'
time1 = '2021012000'
GFS_daily_PREP(path_GFS, path_out, time1)
time2 = '2021012006'
GFS_daily_PREP(path_GFS, path_out, time2)
time3 = '2021012012'
GFS_daily_PREP(path_GFS, path_out, time3)
time4 = '2021012018'
GFS_daily_PREP(path_GFS, path_out, time4)
time5 = '2021012112'
GFS_daily_PREP(path_GFS, path_out, time5)