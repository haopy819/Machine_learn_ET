import numpy as np
from osgeo import gdal,osr,ogr
import netCDF4 as nc
#calculating available water from soil moisture
def ava_water_HRLDAS_cal_mm_acm(SWC1, SWC2, SWC3, SWC4, wp, whc, rd):
    # @SWC1: soil moisture at layer 1 of HRLDAS output unit: m/m
    # @SWC2: soil moisture at layer 2 of HRLDAS output unit: m/m
    # @SWC3: soil moisture at layer 3 of HRLDAS output unit: m/m
    # @SWC4: soil moisture at layer 4 of HRLDAS output unit: m/m
    # @wp: wilting point unit m/m
    # @whc: available water holding capacity unit: m/m
    # @rd: root depth unit: m
    # get available water content of each layer
    #awc1 = SWC1 - (whc + wp) / 2
    #awc2 = SWC2 - (whc + wp) / 2
    #awc3 = SWC3 - (whc + wp) / 2
    #awc4 = SWC4 - (whc + wp) / 2
    awc1 = SWC1 - (whc + (whc + wp) / 2) / 2
    awc2 = SWC2 - (whc + (whc + wp) / 2) / 2
    awc3 = SWC3 - (whc + (whc + wp) / 2) / 2
    awc4 = SWC4 - (whc + (whc + wp) / 2) / 2
    #if awc1 < 0:
    #    awc1=0
    #if awc2 < 0:
    #    awc2=0
    #if awc3 < 0:
    #    awc3 = 0
    #if awc4 < 0:
    #    awc4=0
    #calculate total available water content of different conditions
    awc_total = 0
    if rd <= 0.1:
        awc_total = awc1 * rd
    elif rd <= 0.4:
        awc_total = awc1 * 0.1 + awc2 * (rd - 0.1)
    elif rd <= 1:
        awc_total = awc1 * 0.1 + awc2 * 0.3 + awc3 * (rd - 0.4)
    elif rd <= 2:
        awc_total = awc1 * 0.1 + awc2 * 0.3 + awc3 * 0.6 + awc4 * (rd - 1)
    else:
        awc_total = awc1 * 0.1 + awc2 * 0.3 + awc3 * 0.6 + awc4 * 1
    #convert the awc_total from meter to inch
    awc_total_in = awc_total * 39.3701
    #return the awc_total with unit as inch
    return awc_total_in
def ava_water_HRLDAS_cal_mm_acm_array(SWC1, SWC2, SWC3, SWC4, wp, whc, rd):
    # @SWC1: soil moisture at layer 1 of HRLDAS output unit: m/m
    # @SWC2: soil moisture at layer 2 of HRLDAS output unit: m/m
    # @SWC3: soil moisture at layer 3 of HRLDAS output unit: m/m
    # @SWC4: soil moisture at layer 4 of HRLDAS output unit: m/m
    # @wp: wilting point unit m/m
    # @whc: available water holding capacity unit: m/m
    # @rd: root depth unit: m
    # get available water content of each layer
    #awc1 = SWC1 - (whc + wp) / 2
    #awc2 = SWC2 - (whc + wp) / 2
    #awc3 = SWC3 - (whc + wp) / 2
    #awc4 = SWC4 - (whc + wp) / 2
    awc1 = SWC1 - (whc + (whc + wp) / 2) / 2
    awc2 = SWC2 - (whc + (whc + wp) / 2) / 2
    awc3 = SWC3 - (whc + (whc + wp) / 2) / 2
    awc4 = SWC4 - (whc + (whc + wp) / 2) / 2
    #awc1[np.where(awc1 < 0)] = 0
    #awc2[np.where(awc2 < 0)] = 0
    #awc3[np.where(awc3 < 0)] = 0
    #awc4[np.where(awc4 < 0)] = 0
    #if awc1 < 0:
    #    awc1=0
    #if awc2 < 0:
    #    awc2=0
    #if awc3 < 0:
    #    awc3 = 0
    #if awc4 < 0:
    #    awc4=0
    #calculate total available water content of different conditions
    #awc_total = 0
    if rd <= 0.1:
        awc_total = awc1 * rd
    elif rd <= 0.4:
        awc_total = awc1 * 0.1 + awc2 * (rd - 0.1)
    elif rd <= 1:
        awc_total = awc1 * 0.1 + awc2 * 0.3 + awc3 * (rd - 0.4)
    elif rd <= 2:
        awc_total = awc1 * 0.1 + awc2 * 0.3 + awc3 * 0.6 + awc4 * (rd - 1)
    else:
        awc_total = awc1 * 0.1 + awc2 * 0.3 + awc3 * 0.6 + awc4 * 1
    #convert the awc_total from meter to inch
    awc_total_in = awc_total * 39.3701
    #non-valid values
    awc_total_in[np.where(SWC1 == -1e+33)] = -9999
    awc_total_in[np.where(SWC2 == -1e+33)] = -9999
    awc_total_in[np.where(SWC3 == -1e+33)] = -9999
    awc_total_in[np.where(SWC4 == -1e+33)] = -9999
    awc_total_in[np.where(whc == -99.99)] = -9999
    awc_total_in[np.where(wp == 0)] = -9999
    #return the awc_total with unit as inch
    return awc_total_in
def ava_water_HRLDAS_cal_mm_sgl(SWC, wp, whc, depth):
    # @SWC1: soil moisture at layer 1 of HRLDAS output unit: m/m
    # @SWC2: soil moisture at layer 2 of HRLDAS output unit: m/m
    # @SWC3: soil moisture at layer 3 of HRLDAS output unit: m/m
    # @SWC4: soil moisture at layer 4 of HRLDAS output unit: m/m
    # @wp: wilting point unit m/m
    # @whc: available water holding capacity unit: m/m
    # @rd: root depth unit: m
    # get available water content of each layer
    #awc = SWC - (whc + wp) / 2
    swc1 = SWC.copy()
    sw_shape = swc1.shape
    for i in range(0,sw_shape[0]):
        swc1[i:] = SWC[sw_shape[0]-i-1]
    wwp = (whc + wp) / 2
    awc = swc1 - ((whc - wwp) * 0.25 + wwp)
    awc_mm = awc * 1000 * depth
    #awc = SWC - (whc + (whc + wp) / 2) / 2
    #awc[np.where(awc < 0)] = 0
    #if awc < 0:
    #    awc=0
    #calculate total available water content of different conditions
    #awc_total = 0
    #convert the awc_total to unit inch
    awc_total_in = awc * 12
    awc_mm[np.where(SWC == -1e+33)] = -9999
    awc_mm[np.where(whc == -199.98)] = -9999
    awc_mm[np.where(wp == 0)] = -9999
    #return the awc_total with unit as inch
    return awc_mm
def ava_water_HRLDAS_cal_mm_sgl_pd(SWC, wp, whc):
    # @SWC1: soil moisture at layer 1 of HRLDAS output unit: m/m
    # @SWC2: soil moisture at layer 2 of HRLDAS output unit: m/m
    # @SWC3: soil moisture at layer 3 of HRLDAS output unit: m/m
    # @SWC4: soil moisture at layer 4 of HRLDAS output unit: m/m
    # @wp: wilting point unit m/m
    # @whc: available water holding capacity unit: m/m
    # @rd: root depth unit: m
    # get available water content of each layer
    #awc = SWC - (whc + wp) / 2
    awc = SWC - (whc + (whc + wp) / 2) / 2
    #if awc < 0:
    #    awc=0
    #calculate total available water content of different conditions
    awc_total = 0
    #convert the awc_total to unit inch
    awc_total_in = awc * 12
    #return the awc_total with unit as inch
    return awc_total_in
#img_process for generating total available water content of given of different soil depth
def generate_awc_HRLDAS_acm(HRLDAS_file, out_path):
    #QHRLDAS_file: name of the HRLDAS file
    #@out_path: path of the output files
    file = nc.Dataset(HRLDAS_file)
    SM_array = np.asarray(file.variables['SOIL_M'])[0]
    #get the silting point and available water holding availablity files
    wp_filename = '/home/phao/Watersmart_2020/statistics_cropmask/wp.tif'
    awhc_filename = '/home/phao/Watersmart_2020/statistics_cropmask/awhc.tif'
    wp_file = gdal.Open(wp_filename)
    wp_data = wp_file.GetRasterBand(1)
    wp_array = wp_data.ReadAsArray()
    awhc_file = gdal.Open(awhc_filename)
    awhc_data = awhc_file.GetRasterBand(1)
    awhc_array = awhc_data.ReadAsArray()
    rows, cols = rows, cols = wp_array.shape
    #get projection information
    #get the transformation
    Lat = file.variables['south_north'][:]
    Lon = file.variables['west_east'][:]
    para_srs = osr.SpatialReference();
    wkt = 'PROJCS["USA_Contiguous_Albers_Equal_Area_Conic",GEOGCS["GCS_North_American_1983",DATUM["D_North_American_1983",SPHEROID["GRS_1980",6378137,298.257222101]],PRIMEM["Greenwich",0],UNIT["Degree",0.017453292519943295]],PROJECTION["Albers"],PARAMETER["False_Easting",0],PARAMETER["False_Northing",0],PARAMETER["central_meridian",-96],PARAMETER["Standard_Parallel_1",29.5],PARAMETER["Standard_Parallel_2",45.5],PARAMETER["latitude_of_origin",23],UNIT["Meter",1]]'
    para_srs.ImportFromWkt(wkt);
    #Lon_Res = file.DX
    #Lat_Res = file.DY
    para_N_Lat = len(Lat);
    para_N_Lon = len(Lon);
    para_LonMin, para_LatMax, para_LonMax, para_LatMin = [Lon.min(), Lat.max(), Lon.max(), Lat.min()];
    para_Lon_Res = (para_LonMax - para_LonMin) / (float(para_N_Lon) - 1);
    para_Lat_Res = (para_LatMax - para_LatMin) / (float(para_N_Lat) - 1);
    #define array of four awch layers
    awch1_array = np.zeros((rows, cols))
    awch2_array = np.zeros((rows, cols))
    awch3_array = np.zeros((rows, cols))
    awch4_array = np.zeros((rows, cols))
    #calculate water content for each depth
    awch1_array = ava_water_HRLDAS_cal_mm_acm_array(SM_array[0], SM_array[1], SM_array[2], SM_array[3], wp_array / 10, awhc_array / 100, 0.1)
    awch2_array = ava_water_HRLDAS_cal_mm_acm_array(SM_array[0], SM_array[1], SM_array[2], SM_array[3], wp_array / 10, awhc_array / 100, 0.4)
    awch3_array = ava_water_HRLDAS_cal_mm_acm_array(SM_array[0], SM_array[1], SM_array[2], SM_array[3], wp_array / 10, awhc_array / 100, 1.0)
    awch4_array = ava_water_HRLDAS_cal_mm_acm_array(SM_array[0], SM_array[1], SM_array[2], SM_array[3], wp_array / 10, awhc_array / 100, 2.0)
    #output names of the four layers
    loc_index = HRLDAS_file.find('M_')
    date = HRLDAS_file[loc_index + 2: loc_index + 12]
    awch1_name = out_path + '/AWHC_' + date + '_LY1.tif'
    awch2_name = out_path + '/AWHC_' + date + '_LY2.tif'
    awch3_name = out_path + '/AWHC_' + date + '_LY3.tif'
    awch4_name = out_path + '/AWHC_' + date + '_LY4.tif'
    #generate the files
    # output file awch layer 1
    driver = gdal.GetDriverByName('GTiff');
    out_tif = driver.Create(awch1_name, para_N_Lon, para_N_Lat, 1, gdal.GDT_Float32);
    geotransform = (para_LonMin, para_Lon_Res, 0, para_LatMax, 0, -para_Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    out_tif.SetProjection(para_srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(awch1_array)
    out_tif.FlushCache()
    out_tif = None
    # output file awch layer 1
    driver = gdal.GetDriverByName('GTiff');
    out_tif = driver.Create(awch2_name, para_N_Lon, para_N_Lat, 1, gdal.GDT_Float32);
    geotransform = (para_LonMin, para_Lon_Res, 0, para_LatMax, 0, -para_Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    out_tif.SetProjection(para_srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(awch2_array)
    out_tif.FlushCache()
    out_tif = None
    # output file awch layer 3
    driver = gdal.GetDriverByName('GTiff');
    out_tif = driver.Create(awch3_name, para_N_Lon, para_N_Lat, 1, gdal.GDT_Float32);
    geotransform = (para_LonMin, para_Lon_Res, 0, para_LatMax, 0, -para_Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    out_tif.SetProjection(para_srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(awch3_array)
    out_tif.FlushCache()
    out_tif = None
    # output file awch layer 4
    driver = gdal.GetDriverByName('GTiff');
    out_tif = driver.Create(awch4_name, para_N_Lon, para_N_Lat, 1, gdal.GDT_Float32);
    geotransform = (para_LonMin, para_Lon_Res, 0, para_LatMax, 0, -para_Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    out_tif.SetProjection(para_srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(awch4_array)
    out_tif.FlushCache()
    out_tif = None
    return 0
def generate_awc_HRLDAS_acm_100(HRLDAS_file, out_path):
    #QHRLDAS_file: name of the HRLDAS file
    #@out_path: path of the output files
    file = nc.Dataset(HRLDAS_file)
    SM_array = np.asarray(file.variables['SOIL_M'])[0]
    #get the silting point and available water holding availablity files
    wp_filename = '/home/phao/Watersmart_2020/statistics_cropmask/wp.tif'
    awhc_filename = '/home/phao/Watersmart_2020/statistics_cropmask/awhc.tif'
    wp_file = gdal.Open(wp_filename)
    wp_data = wp_file.GetRasterBand(1)
    wp_array = wp_data.ReadAsArray()
    awhc_file = gdal.Open(awhc_filename)
    awhc_data = awhc_file.GetRasterBand(1)
    awhc_array = awhc_data.ReadAsArray()
    rows, cols = rows, cols = wp_array.shape
    #get projection information
    #get the transformation
    Lat = file.variables['south_north'][:]
    Lon = file.variables['west_east'][:]
    para_srs = osr.SpatialReference();
    wkt = 'PROJCS["USA_Contiguous_Albers_Equal_Area_Conic",GEOGCS["GCS_North_American_1983",DATUM["D_North_American_1983",SPHEROID["GRS_1980",6378137,298.257222101]],PRIMEM["Greenwich",0],UNIT["Degree",0.017453292519943295]],PROJECTION["Albers"],PARAMETER["False_Easting",0],PARAMETER["False_Northing",0],PARAMETER["central_meridian",-96],PARAMETER["Standard_Parallel_1",29.5],PARAMETER["Standard_Parallel_2",45.5],PARAMETER["latitude_of_origin",23],UNIT["Meter",1]]'
    para_srs.ImportFromWkt(wkt);
    #Lon_Res = file.DX
    #Lat_Res = file.DY
    para_N_Lat = len(Lat);
    para_N_Lon = len(Lon);
    para_LonMin, para_LatMax, para_LonMax, para_LatMin = [Lon.min(), Lat.max(), Lon.max(), Lat.min()];
    para_Lon_Res = (para_LonMax - para_LonMin) / (float(para_N_Lon) - 1);
    para_Lat_Res = (para_LatMax - para_LatMin) / (float(para_N_Lat) - 1);
    #define array of four awch layers
    awch1_array = np.zeros((rows, cols))
    awch2_array = np.zeros((rows, cols))
    awch3_array = np.zeros((rows, cols))
    awch4_array = np.zeros((rows, cols))
    awch1_array = ava_water_HRLDAS_cal_mm_acm_array(SM_array[0], SM_array[1], SM_array[2], SM_array[3], wp_array / 10, awhc_array / 100, 0.1)
    awch2_array = ava_water_HRLDAS_cal_mm_acm_array(SM_array[0], SM_array[1], SM_array[2], SM_array[3], wp_array / 10, awhc_array / 100, 0.4)
    awch3_array = ava_water_HRLDAS_cal_mm_acm_array(SM_array[0], SM_array[1], SM_array[2], SM_array[3], wp_array / 10, awhc_array / 100, 1.0)
    awch4_array = ava_water_HRLDAS_cal_mm_acm_array(SM_array[0], SM_array[1], SM_array[2], SM_array[3], wp_array / 10, awhc_array / 100, 2.0)
    #data standard as mm/foot
    awch3_arrayx = awch3_array * 25.4 / 3.28
    awch3_arrayx[np.where(awch3_array == -9999)] = -9999
    #awch3_array[np.where(awch3_array == -1.2003079202224462e+34)] = -9999
    #output names of the four layers
    loc_index = HRLDAS_file.find('M_')
    date = HRLDAS_file[loc_index + 2: loc_index + 12]
    awch3_name = out_path + '/AWHC_' + date + '_ACM100.tif'
    #generate the files
    # output file awch layer 3
    driver = gdal.GetDriverByName('GTiff');
    out_tif = driver.Create(awch3_name, para_N_Lon, para_N_Lat, 1, gdal.GDT_Float32);
    geotransform = (para_LonMin, para_Lon_Res, 0, para_LatMax, 0, -para_Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    out_tif.SetProjection(para_srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(awch3_arrayx)
    out_tif.FlushCache()
    out_tif = None
    return 0
#img_process for generating total available water content of given of different soil depth
def generate_awc_HRLDAS_sgl(HRLDAS_file, out_path):
    #QHRLDAS_file: name of the HRLDAS file
    #@out_path: path of the output files
    file = nc.Dataset(HRLDAS_file)
    SM_array = np.asarray(file.variables['SOIL_M'])[0]
    #get the silting point and available water holding availablity files
    wp_filename = '/home/phao/Watersmart_2020/statistics_cropmask/wp.tif'
    awhc_filename = '/home/phao/Watersmart_2020/statistics_cropmask/awhc.tif'
    wp_file = gdal.Open(wp_filename)
    wp_data = wp_file.GetRasterBand(1)
    wp_array = wp_data.ReadAsArray()
    awhc_file = gdal.Open(awhc_filename)
    awhc_data = awhc_file.GetRasterBand(1)
    awhc_array = awhc_data.ReadAsArray()
    rows, cols = rows, cols = wp_array.shape
    #get projection information
    #get the transformation
    Lat = file.variables['south_north'][:]
    Lon = file.variables['west_east'][:]
    para_srs = osr.SpatialReference();
    wkt = 'PROJCS["USA_Contiguous_Albers_Equal_Area_Conic",GEOGCS["GCS_North_American_1983",DATUM["D_North_American_1983",SPHEROID["GRS_1980",6378137,298.257222101]],PRIMEM["Greenwich",0],UNIT["Degree",0.017453292519943295]],PROJECTION["Albers"],PARAMETER["False_Easting",0],PARAMETER["False_Northing",0],PARAMETER["central_meridian",-96],PARAMETER["Standard_Parallel_1",29.5],PARAMETER["Standard_Parallel_2",45.5],PARAMETER["latitude_of_origin",23],UNIT["Meter",1]]'
    para_srs.ImportFromWkt(wkt);
    #Lon_Res = file.DX
    #Lat_Res = file.DY
    para_N_Lat = len(Lat);
    para_N_Lon = len(Lon);
    para_LonMin, para_LatMax, para_LonMax, para_LatMin = [Lon.min(), Lat.max(), Lon.max(), Lat.min()];
    para_Lon_Res = (para_LonMax - para_LonMin) / (float(para_N_Lon) - 1);
    para_Lat_Res = (para_LatMax - para_LatMin) / (float(para_N_Lat) - 1);
    #define array of four awch layers
    #awch1_array = np.zeros((rows, cols))
    #awch2_array = np.zeros((rows, cols))
    #awch3_array = np.zeros((rows, cols))
    #awch4_array = np.zeros((rows, cols))
    awch1_array = ava_water_HRLDAS_cal_mm_sgl(SM_array[0], wp_array / 20, awhc_array / 50, 0.1)
    awch2_array = ava_water_HRLDAS_cal_mm_sgl(SM_array[1], wp_array / 20, awhc_array / 50, 0.3)
    awch3_array = ava_water_HRLDAS_cal_mm_sgl(SM_array[2], wp_array / 20, awhc_array / 50, 0.6)
    awch4_array = ava_water_HRLDAS_cal_mm_sgl(SM_array[3], wp_array / 20, awhc_array / 50, 1)
    awch01_array = awch1_array + awch2_array + awch3_array
    awch01_array[np.where(awch1_array == -9999)] = -9999
    #awch1_arrayx = 25.4 * awch1_array
    #awch2_arrayx = 25.4 * awch2_array
    #awch3_arrayx = 25.4 * awch3_array
    #awch4_arrayx = 25.4 * awch4_array
    #awch1_arrayx[np.where(awch1_array == -9999)] = -9999
    #awch2_arrayx[np.where(awch2_array == -9999)] = -9999
    #awch3_arrayx[np.where(awch3_array == -9999)] = -9999
    #awch4_arrayx[np.where(awch4_array == -9999)] = -9999
    #output names of the four layers
    loc_index = HRLDAS_file.find('M_')
    date = HRLDAS_file[loc_index + 2: loc_index + 12]
    awch1_name = out_path + '/AWHC_' + date + '_LY1.tif'
    awch2_name = out_path + '/AWHC_' + date + '_LY2.tif'
    awch3_name = out_path + '/AWHC_' + date + '_LY3.tif'
    awch4_name = out_path + '/AWHC_' + date + '_LY4.tif'
    awch01_name = out_path + '/AWHC_' + date + '_ACM100.tif'
    #generate the files
    # output file awch layer 1
    driver = gdal.GetDriverByName('GTiff');
    out_tif = driver.Create(awch1_name, para_N_Lon, para_N_Lat, 1, gdal.GDT_Float32);
    geotransform = (para_LonMin, para_Lon_Res, 0, para_LatMax, 0, -para_Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    out_tif.SetProjection(para_srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(awch1_array)
    out_tif.FlushCache()
    out_tif = None
    # output file awch layer 1
    driver = gdal.GetDriverByName('GTiff');
    out_tif = driver.Create(awch2_name, para_N_Lon, para_N_Lat, 1, gdal.GDT_Float32);
    geotransform = (para_LonMin, para_Lon_Res, 0, para_LatMax, 0, -para_Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    out_tif.SetProjection(para_srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(awch2_array)
    out_tif.FlushCache()
    out_tif = None
    # output file awch layer 3
    driver = gdal.GetDriverByName('GTiff');
    out_tif = driver.Create(awch3_name, para_N_Lon, para_N_Lat, 1, gdal.GDT_Float32);
    geotransform = (para_LonMin, para_Lon_Res, 0, para_LatMax, 0, -para_Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    out_tif.SetProjection(para_srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(awch3_array)
    out_tif.FlushCache()
    out_tif = None
    # output file awch layer 4
    driver = gdal.GetDriverByName('GTiff');
    out_tif = driver.Create(awch4_name, para_N_Lon, para_N_Lat, 1, gdal.GDT_Float32);
    geotransform = (para_LonMin, para_Lon_Res, 0, para_LatMax, 0, -para_Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    out_tif.SetProjection(para_srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(awch4_array)
    out_tif.FlushCache()
    out_tif = None
    # output file 0-1m
    driver = gdal.GetDriverByName('GTiff');
    out_tif = driver.Create(awch01_name, para_N_Lon, para_N_Lat, 1, gdal.GDT_Float32);
    geotransform = (para_LonMin, para_Lon_Res, 0, para_LatMax, 0, -para_Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    out_tif.SetProjection(para_srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(awch01_array)
    out_tif.FlushCache()
    out_tif = None
    return 0
#usage:
if __name__== '_main_':
    HRLDAS_file = '/home/hzhao/data/output/analysis/M_2020041820.LDASOUT_DOMAIN1'
    HRLDAS_forecast_file = '/home/hzhao/data/output/forecasting/2020070400/M_2020041820.LDASOUT_DOMAIN1'
    output_path = '/home/phao/Watersmart_2020/para'
    generate_awc_HRLDAS_sgl(HRLDAS_file, output_path)
    #generate_awc_HRLDAS_sgl(HRLDAS_forecast_file, output_path)
    #generate_awc_HRLDAS_acm_100(HRLDAS_file, output_path)