import netCDF4 as nc
import calendar
import numpy as np
from osgeo import gdal,osr,ogr
import metpy.calc as mpcalc
from metpy.units import units
import os
#os.environ['PROJ_LIB'] ='C:/Users/Administrator/Anaconda3/envs/WS/Lib/site-packages/osgeo/data/proj'#only for PC
import glob

def JulianDate_to_MMDD(years,jds):
    # convert the doy to Julian day
    year = int(years)
    jd = int(jds)
    month = 1
    day = 0
    while jd - calendar.monthrange(year,month)[1] > 0 and month <= 12:
        jd = jd - calendar.monthrange(year,month)[1]
        month = month + 1
    months = str(month).zfill(2)
    jdss = str(jd).zfill(2)
    md = months + jdss
    #print(md)
    return md

def date2doy(year, month, day):
    month_leapyear = [31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    month_notleap = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    doy = 0
    if month == 1:
        pass
    elif year % 4 == 0 and (year % 100 != 0 or year % 400 == 0):
        for i in range(month - 1):
            doy += month_leapyear[i]
    else:
        for i in range(month - 1):
            doy += month_notleap[i]
    doy += day
    return doy

def wind_speed2tif(path, year, doy):
    doyn = int(doy)
    file_sub_name='vs';
    file_path = path + file_sub_name + '_' + year+'.nc';
    file = nc.Dataset(file_path);
    Lon = file.variables['lon'][:];
    Lat = file.variables['lat'][:];

    #raster data
    coor=file.coordinate_system;
    coor_num=int(coor[5:]);
    wind_speed_arr = np.asarray(file.variables['wind_speed']);
    wind_speed_arr[np.where(wind_speed_arr == 32767)] = 0

    #max and min Lon/lat
    LonMin, LatMax, LonMax, LatMin = [Lon.min(), Lat.max(), Lon.max(), Lat.min()];

    #resolution
    N_Lat = len(Lat);
    N_Lon = len(Lon);
    Lon_Res = (LonMax - LonMin) / (float(N_Lon) - 1);
    Lat_Res = (LatMax - LatMin) / (float(N_Lat) - 1);

    i = doyn - 1
    driver = gdal.GetDriverByName('GTiff');
    out_tif_name=path+'/MET_'+year+str(i+1).zfill(3)+'_windspeed.tif';
    out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float64);

    geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
    out_tif.SetGeoTransform(geotransform);

    srs = osr.SpatialReference();
    srs.ImportFromEPSG(coor_num);
    out_tif.SetProjection(srs.ExportToWkt());

    out_tif.GetRasterBand(1).WriteArray(wind_speed_arr[i])
    out_tif.FlushCache()
    out_tif = None
    del driver  #
    del wind_speed_arr  #
    del file  #
    return None

def vpd2tif(path, year, doy):
    doyn = int(doy)
    file_sub_name='vpd';
    file_path = path + file_sub_name + '_' + year+'.nc';
    file = nc.Dataset(file_path);
    Lon = file.variables['lon'][:];
    Lat = file.variables['lat'][:];

    #raster data
    coor=file.coordinate_system;
    coor_num=int(coor[5:]);
    vpd_arr = np.asarray(file.variables['mean_vapor_pressure_deficit']);
    vpd_arr[np.where(vpd_arr == 32767)] = 0

    #max and min Lon/lat
    LonMin, LatMax, LonMax, LatMin = [Lon.min(), Lat.max(), Lon.max(), Lat.min()];

    #resolution
    N_Lat = len(Lat);
    N_Lon = len(Lon);
    Lon_Res = (LonMax - LonMin) / (float(N_Lon) - 1);
    Lat_Res = (LatMax - LatMin) / (float(N_Lat) - 1);

    i = doyn - 1
    driver = gdal.GetDriverByName('GTiff');
    out_tif_name=path+'/MET_'+year+str(i+1).zfill(3)+'_vpd.tif';
    out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float64);

    geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
    out_tif.SetGeoTransform(geotransform);

    srs = osr.SpatialReference();
    srs.ImportFromEPSG(coor_num);
    out_tif.SetProjection(srs.ExportToWkt());

    out_tif.GetRasterBand(1).WriteArray(vpd_arr[i])
    out_tif.FlushCache()
    out_tif = None
    del driver  #
    del vpd_arr  #
    del file  #
    return None

def prep2tif(path, year, doy):
    #path fold path of the file
    #year of the file
    doyn = int(doy)
    file_sub_name='pr';
    file_path = path + file_sub_name + '_' + year+'.nc';
    file = nc.Dataset(file_path);
    Lon = file.variables['lon'][:];
    Lat = file.variables['lat'][:];

    #raster data
    coor=file.coordinate_system;
    coor_num=int(coor[5:]);
    prep_arr = np.asarray(file.variables['precipitation_amount']);
    prep_arr[np.where(prep_arr == 32767)] = 0

    #max and min Lon/lat
    LonMin, LatMax, LonMax, LatMin = [Lon.min(), Lat.max(), Lon.max(), Lat.min()];

    #resolution
    N_Lat = len(Lat);
    N_Lon = len(Lon);
    Lon_Res = (LonMax - LonMin) / (float(N_Lon) - 1);
    Lat_Res = (LatMax - LatMin) / (float(N_Lat) - 1);

    i = doyn - 1
    driver = gdal.GetDriverByName('GTiff');
    out_tif_name=path+'/MET_'+year+str(i+1).zfill(3)+'_prep.tif';
    out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float64);

    geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
    out_tif.SetGeoTransform(geotransform);

    srs = osr.SpatialReference();
    srs.ImportFromEPSG(coor_num);
    out_tif.SetProjection(srs.ExportToWkt());

    out_tif.GetRasterBand(1).WriteArray(prep_arr[i])
    out_tif.FlushCache()
    out_tif = None
    del driver  #
    del prep_arr  #
    del file  #
    return None

def tmax2tif(path, year, doy):
    #path fold path of the file
    #year of the file
    doyn = int(doy)
    file_sub_name='tmmx';
    file_path = path + file_sub_name + '_' + year+'.nc';
    file = nc.Dataset(file_path);
    Lon = file.variables['lon'][:];
    Lat = file.variables['lat'][:];

    #raster data
    coor=file.coordinate_system;
    coor_num=int(coor[5:]);
    temp_arr = np.asarray(file.variables['air_temperature']);
    temp_arr[np.where(temp_arr == 32767)] = 0

    #max and min Lon/lat
    LonMin, LatMax, LonMax, LatMin = [Lon.min(), Lat.max(), Lon.max(), Lat.min()];

    #resolution
    N_Lat = len(Lat);
    N_Lon = len(Lon);
    Lon_Res = (LonMax - LonMin) / (float(N_Lon) - 1);
    Lat_Res = (LatMax - LatMin) / (float(N_Lat) - 1);

    i =doyn - 1
    driver = gdal.GetDriverByName('GTiff');
    out_tif_name=path+'/MET_'+year+str(i+1).zfill(3)+'_tmax.tif';
    out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float64);

    geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
    out_tif.SetGeoTransform(geotransform);

    srs = osr.SpatialReference();
    srs.ImportFromEPSG(coor_num);
    out_tif.SetProjection(srs.ExportToWkt());

    out_tif.GetRasterBand(1).WriteArray(temp_arr[i])
    out_tif.FlushCache()
    out_tif = None
    del driver  #
    del temp_arr  #
    del file  #
    return None

def tmin2tif(path, year, doy):
    #path fold path of the file
    #year of the file
    doyn = int(doy)
    file_sub_name='tmmn';
    file_path = path + file_sub_name + '_' + year+'.nc';
    file = nc.Dataset(file_path);
    Lon = file.variables['lon'][:];
    Lat = file.variables['lat'][:];

    #raster data
    coor=file.coordinate_system;
    coor_num=int(coor[5:]);
    temp_arr = np.asarray(file.variables['air_temperature']);
    temp_arr[np.where(temp_arr == 32767)] = 0

    #max and min Lon/lat
    LonMin, LatMax, LonMax, LatMin = [Lon.min(), Lat.max(), Lon.max(), Lat.min()];

    #resolution
    N_Lat = len(Lat);
    N_Lon = len(Lon);
    Lon_Res = (LonMax - LonMin) / (float(N_Lon) - 1);
    Lat_Res = (LatMax - LatMin) / (float(N_Lat) - 1);

    i = doyn - 1
    driver = gdal.GetDriverByName('GTiff');
    out_tif_name=path+'/MET_'+year+str(i+1).zfill(3)+'_tmin.tif';
    out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float64);

    geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
    out_tif.SetGeoTransform(geotransform);

    srs = osr.SpatialReference();
    srs.ImportFromEPSG(coor_num);
    out_tif.SetProjection(srs.ExportToWkt());

    out_tif.GetRasterBand(1).WriteArray(temp_arr[i])
    out_tif.FlushCache()
    out_tif = None
    del driver  #
    del temp_arr  #
    del file  #
    return None

def srad2tif(path, year, doy):
    #path fold path of the file
    #year of the file
    doyn = int(doy)
    file_sub_name='srad';
    file_path = path + file_sub_name + '_' + year+'.nc';
    file = nc.Dataset(file_path);
    Lon = file.variables['lon'][:];
    Lat = file.variables['lat'][:];

    #raster data
    coor=file.coordinate_system;
    coor_num=int(coor[5:]);
    srad_arr = np.asarray(file.variables['surface_downwelling_shortwave_flux_in_air']);
    srad_arr[np.where(srad_arr == 32767)] = 0

    #max and min Lon/lat
    LonMin, LatMax, LonMax, LatMin = [Lon.min(), Lat.max(), Lon.max(), Lat.min()];

    #resolution
    N_Lat = len(Lat);
    N_Lon = len(Lon);
    Lon_Res = (LonMax - LonMin) / (float(N_Lon) - 1);
    Lat_Res = (LatMax - LatMin) / (float(N_Lat) - 1);

    i = doyn - 1
    driver = gdal.GetDriverByName('GTiff');
    out_tif_name=path+'/MET_'+year+str(i+1).zfill(3)+'_srad.tif';
    out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float64);

    geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
    out_tif.SetGeoTransform(geotransform);

    srs = osr.SpatialReference();
    srs.ImportFromEPSG(coor_num);
    out_tif.SetProjection(srs.ExportToWkt());

    out_tif.GetRasterBand(1).WriteArray(srad_arr[i])
    out_tif.FlushCache()
    out_tif = None
    del driver  #
    del srad_arr  #
    del file  #
    return None

def rmax2tif(path, year, doy):
    # path fold path of the file
    # year of the file
    doyn = int(doy)
    file_sub_name = 'rmax';
    file_path = path + file_sub_name + '_' + year + '.nc';
    file = nc.Dataset(file_path);
    Lon = file.variables['lon'][:];
    Lat = file.variables['lat'][:];

    # raster file
    coor = file.coordinate_system;
    coor_num = int(coor[5:]);
    srad_arr = np.asarray(file.variables['relative_humidity']);
    srad_arr[np.where(srad_arr == 32767)] = 0

    # max and min Lon/lat
    LonMin, LatMax, LonMax, LatMin = [Lon.min(), Lat.max(), Lon.max(), Lat.min()];

    # resolution
    N_Lat = len(Lat);
    N_Lon = len(Lon);
    Lon_Res = (LonMax - LonMin) / (float(N_Lon) - 1);
    Lat_Res = (LatMax - LatMin) / (float(N_Lat) - 1);

    i = doyn - 1
    driver = gdal.GetDriverByName('GTiff');
    out_tif_name=path+'/MET_'+year+str(i+1).zfill(3)+'_rmax.tif';
    out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float64);

    geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
    out_tif.SetGeoTransform(geotransform);

    srs = osr.SpatialReference();
    srs.ImportFromEPSG(coor_num);
    out_tif.SetProjection(srs.ExportToWkt());

    out_tif.GetRasterBand(1).WriteArray(srad_arr[i])
    out_tif.FlushCache()
    out_tif = None
    del driver  #
    del srad_arr  #
    del file  #
    return None

def rmin2tif(path, year, doy):
    # path fold path of the file
    # year of the file
    doyn = int(doy)
    file_sub_name = 'rmin';
    file_path = path + file_sub_name + '_' + year + '.nc';
    file = nc.Dataset(file_path);
    Lon = file.variables['lon'][:];
    Lat = file.variables['lat'][:];

    # raster file
    coor = file.coordinate_system;
    coor_num = int(coor[5:]);
    srad_arr = np.asarray(file.variables['relative_humidity']);
    srad_arr[np.where(srad_arr == 32767)] = 0

    # max and min Lon/lat
    LonMin, LatMax, LonMax, LatMin = [Lon.min(), Lat.max(), Lon.max(), Lat.min()];

    # resolution
    N_Lat = len(Lat);
    N_Lon = len(Lon);
    Lon_Res = (LonMax - LonMin) / (float(N_Lon) - 1);
    Lat_Res = (LatMax - LatMin) / (float(N_Lat) - 1);

    i = doyn - 1
    driver = gdal.GetDriverByName('GTiff');
    out_tif_name=path+'/MET_'+year+str(i+1).zfill(3)+'_rmin.tif';
    out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float64);

    geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
    out_tif.SetGeoTransform(geotransform);

    srs = osr.SpatialReference();
    srs.ImportFromEPSG(coor_num);
    out_tif.SetProjection(srs.ExportToWkt());

    out_tif.GetRasterBand(1).WriteArray(srad_arr[i])
    out_tif.FlushCache()
    out_tif = None
    del driver  #
    del srad_arr  #
    del file  #
    return None

def hourlydata2tif(path, year, doy):
    # path fold path of the file
    # year of the file
    jd = JulianDate_to_MMDD(year, doy)
    file_sub_name = '1600';
    #file_sub_name = '1700';
    file_path = path + '*' + jd + '*' + file_sub_name + '*';
    filename = glob.glob(file_path)
    file = nc.Dataset(filename[0])
    Lon = file.variables['lon'][:];
    Lat = file.variables['lat'][:];

    # read array
    Ta_array = np.asarray(file.variables['TMP'])[0,0]
    Spfh_array = np.asarray(file.variables['SPFH'])[0,0]
    Pres_array = np.asarray(file.variables['PRES'])[0]
    Ugrd_array = np.asarray(file.variables['UGRD'])[0,0]
    Vgrd_array = np.asarray(file.variables['VGRD'])[0,0]
    DSWrad_array = np.asarray(file.variables['DSWRF'])[0]
    DLWrad_array = np.asarray(file.variables['DLWRF'])[0]
    PE_array = np.asarray(file.variables['PEVAP'])[0]

    # process bad value
    Ta_array[np.where(Ta_array == 1e+20)] = 0
    Spfh_array[np.where(Spfh_array == 1e+20)] = 0
    Pres_array[np.where(Pres_array == 1e+20)] = 0
    Ugrd_array[np.where(Ugrd_array == 1e+20)] = 0
    Vgrd_array[np.where(Vgrd_array == 1e+20)] = 0
    DSWrad_array[np.where(DSWrad_array == 1e+20)] = 0
    DLWrad_array[np.where(DLWrad_array == 1e+20)] = 0
    PE_array[np.where(PE_array == 1e+20)] = 0

    Ta_array_new = Ta_array - Ta_array
    Spfh_array_new = Ta_array - Ta_array
    Pres_array_new = Ta_array - Ta_array
    Ugrd_array_new = Ta_array - Ta_array
    Vgrd_array_new = Ta_array - Ta_array
    DSWrad_array_new = Ta_array - Ta_array
    DLWrad_array_new = Ta_array - Ta_array
    PE_array_new = Ta_array - Ta_array

    img_size = Ta_array.shape

    for i in range(int(img_size[0])):
        Ta_array_new[i, :] = abs(Ta_array[img_size[0]-1-i, :])
        Spfh_array_new[i, :] = abs(Spfh_array[img_size[0] - 1 - i, :])
        Pres_array_new[i, :] = abs(Pres_array[img_size[0] - 1 - i, :])
        Ugrd_array_new[i, :] = abs(Ugrd_array[img_size[0] - 1 - i, :])
        Vgrd_array_new[i, :] = abs(Vgrd_array[img_size[0] - 1 - i, :])
        DSWrad_array_new[i, :] = abs(DSWrad_array[img_size[0] - 1 - i, :])
        DLWrad_array_new[i, :] = abs(DLWrad_array[img_size[0] - 1 - i, :])
        PE_array_new[i, :] = abs(PE_array[img_size[0] - 1 - i, :])

    Ta_array_unit = Ta_array_new * units.degree_Kelvin
    Spfh_array_unit = Spfh_array_new * units.g/units.g
    Pres_array_unit = Pres_array_new * units.pascal
    Ugrd_array_unit = Ugrd_array_new * units.meter_per_second
    Vgrd_array_unit = Vgrd_array_new * units.meter_per_second
    DSWrad_array_unit = DSWrad_array_new * units.watt / units.meter / units.meter
    DLWrad_array_unit = DLWrad_array_new * units.watt / units.meter / units.meter
    PE_array_unit = PE_array_new * units.kilogram/units.meter/units.meter

    #calculate the relative humidity and windspeed
    rela_humidity_array_unit = mpcalc.relative_humidity_from_specific_humidity(Spfh_array_unit, Ta_array_unit, Pres_array_unit)
    rela_humidity_array_unit[np.isnan(rela_humidity_array_unit)] = 0
    windspeed_array_unit = np.sqrt(np.square(Ugrd_array_unit) + np.square(Vgrd_array_unit))

    #remove the unit from array
    Ta_array = np.array(Ta_array_unit)
    DLWrad_array = np.array(DLWrad_array_unit)
    DSWrad_array = np.array(DSWrad_array_unit)
    rela_humidity_array = np.array(rela_humidity_array_unit)
    windspeed_array = np.array(windspeed_array_unit)
    PE_array = np.array(PE_array_unit)
    Pres_array = np.array(Pres_array_unit)

    # max and min Lon/lat
    LonMin, LatMax, LonMax, LatMin = [Lon.min(), Lat.max(), Lon.max(), Lat.min()];
    # resolution
    N_Lat = len(Lat);
    N_Lon = len(Lon);
    Lon_Res = (LonMax - LonMin) / (float(N_Lon) - 1);
    Lat_Res = (LatMax - LatMin) / (float(N_Lat) - 1);

    # output file Ta
    driver = gdal.GetDriverByName('GTiff');
    out_tif_name = path + '/HMET_' + year + doy + '_Tah.tif';
    out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
    geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    srs = osr.SpatialReference();
    srs.ImportFromEPSG(4326);
    out_tif.SetProjection(srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(Ta_array)
    out_tif.FlushCache()
    out_tif = None
    '''
    # output file Ta
    driver = gdal.GetDriverByName('GTiff');
    out_tif_name = path + '/HMET_' + year + doy + '_Spfh.tif';
    out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
    geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    srs = osr.SpatialReference();
    srs.ImportFromEPSG(4326);
    out_tif.SetProjection(srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(Spfh_array_new)
    out_tif.FlushCache()
    out_tif = None
    '''
    # output file _Pres
    driver = gdal.GetDriverByName('GTiff');
    out_tif_name = path + '/HMET_' + year + doy + '_Presh.tif';
    out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
    geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    srs = osr.SpatialReference();
    srs.ImportFromEPSG(4326);
    out_tif.SetProjection(srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(Pres_array)
    out_tif.FlushCache()
    out_tif = None
    '''
    # output file Ta
    driver = gdal.GetDriverByName('GTiff');
    out_tif_name = path + '/HMET_' + year + doy + '_Ugrdh.tif';
    out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
    geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    srs = osr.SpatialReference();
    srs.ImportFromEPSG(4326);
    out_tif.SetProjection(srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(Ugrd_array_new)
    out_tif.FlushCache()
    out_tif = None

    # output file Ta
    driver = gdal.GetDriverByName('GTiff');
    out_tif_name = path + '/HMET_' + year + doy + '_Vgrdh.tif';
    out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
    geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    srs = osr.SpatialReference();
    srs.ImportFromEPSG(4326);
    out_tif.SetProjection(srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(Vgrd_array_new)
    out_tif.FlushCache()
    out_tif = None
    '''
    # output file _DSWrad
    driver = gdal.GetDriverByName('GTiff');
    out_tif_name = path + '/HMET_' + year + doy + '_DSWradh.tif';
    out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
    geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    srs = osr.SpatialReference();
    srs.ImportFromEPSG(4326);
    out_tif.SetProjection(srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(DSWrad_array)
    out_tif.FlushCache()
    out_tif = None

    # output file _DLWrad
    driver = gdal.GetDriverByName('GTiff');
    out_tif_name = path + '/HMET_' + year + doy + '_DLWradh.tif';
    out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
    geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    srs = osr.SpatialReference();
    srs.ImportFromEPSG(4326);
    out_tif.SetProjection(srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(DLWrad_array)
    out_tif.FlushCache()
    out_tif = None

    # output file rela_humidity
    driver = gdal.GetDriverByName('GTiff');
    out_tif_name = path + '/HMET_' + year + doy + '_Relahmdyh.tif';
    out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
    geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    srs = osr.SpatialReference();
    srs.ImportFromEPSG(4326);
    out_tif.SetProjection(srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(rela_humidity_array)
    out_tif.FlushCache()
    out_tif = None

    # output file windspeed
    driver = gdal.GetDriverByName('GTiff');
    out_tif_name = path + '/HMET_' + year + doy + '_windspeedh.tif';
    out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
    geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    srs = osr.SpatialReference();
    srs.ImportFromEPSG(4326);
    out_tif.SetProjection(srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(windspeed_array)
    out_tif.FlushCache()
    out_tif = None

    # output file potential ET
    driver = gdal.GetDriverByName('GTiff');
    out_tif_name = path + '/HMET_' + year + doy + '_PE.tif';
    out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
    geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    srs = osr.SpatialReference();
    srs.ImportFromEPSG(4326);
    out_tif.SetProjection(srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(PE_array)
    out_tif.FlushCache()
    out_tif = None

def hourlydata2tifD(path_in, path_out, year, doy):
    # path fold path of the file
    # year of the file
    sub_name = ['0000', '0100', '0200', '0300', '0400', '0500', '0600', '0700', '0800', '0900', '1000', '1100', '1200', '1300', '1400', '1500', '1600', '1700','1800','1900','2000','2100','2200','2300']
    Ta_names = []
    DSWrad_names = []
    DLWrad_names = []
    Pres_names = []
    RH_names = []
    WD_names = []

    jd = JulianDate_to_MMDD(year, doy)
    #get the names of the original meteorogical data with the fix time of 10:30 am
    filenames = []
    for subname in sub_name:
        path_temp = path_in + '*' + year + jd + '*' + subname + '*'; #for server
        file_temp = glob.glob(path_temp)
        filenames.append(file_temp[0])

    #convert all hourly nc files to geotif
    temperal_number = 0
    for filename in filenames:
        tempreal_sign = str(temperal_number).zfill(2)
        file = nc.Dataset(filename)
        Lon = file.variables['lon'][:];
        Lat = file.variables['lat'][:];

        # read array
        Ta_array = np.asarray(file.variables['TMP'])[0,0]
        DSWrad_array = np.asarray(file.variables['DSWRF'])[0]
        DLWrad_array = np.asarray(file.variables['DLWRF'])[0]
        Spfh_array = np.asarray(file.variables['SPFH'])[0,0]
        Ugrd_array = np.asarray(file.variables['UGRD'])[0,0]
        Vgrd_array = np.asarray(file.variables['VGRD'])[0,0]
        Pres_array = np.asarray(file.variables['PRES'])[0]

        # process bad value
        Ta_array[np.where(Ta_array == 1e+20)] = 0
        DSWrad_array[np.where(DSWrad_array == 1e+20)] = 0
        DLWrad_array[np.where(DLWrad_array == 1e+20)] = 0
        Spfh_array[np.where(Spfh_array ==1e+20)] = 0
        Ugrd_array[np.where(Ugrd_array == 1e+20)] = 0
        Vgrd_array[np.where(Vgrd_array == 1e+20)] = 0
        Pres_array[np.where(Pres_array == 1e+20)] = 0

        img_size = Ta_array.shape
        Ta_array_new = Ta_array - Ta_array
        Spfh_array_new = Ta_array - Ta_array
        Pres_array_new = Ta_array - Ta_array
        Ugrd_array_new = Ta_array - Ta_array
        Vgrd_array_new = Ta_array - Ta_array
        DSWrad_array_new = Ta_array - Ta_array
        DLWrad_array_new = Ta_array - Ta_array

        for i in range(int(img_size[0])):
            Ta_array_new[i, :] = abs(Ta_array[img_size[0] - 1 - i, :])
            Spfh_array_new[i, :] = abs(Spfh_array[img_size[0] - 1 - i, :])
            Pres_array_new[i, :] = abs(Pres_array[img_size[0] - 1 - i, :])
            Ugrd_array_new[i, :] = abs(Ugrd_array[img_size[0] - 1 - i, :])
            Vgrd_array_new[i, :] = abs(Vgrd_array[img_size[0] - 1 - i, :])
            DSWrad_array_new[i, :] = abs(DSWrad_array[img_size[0] - 1 - i, :])
            DLWrad_array_new[i, :] = abs(DLWrad_array[img_size[0] - 1 - i, :])

        '''
        Ta_array_new = Ta_array
        Spfh_array_new = Spfh_array
        Pres_array_new = Pres_array
        Ugrd_array_new = Ugrd_array
        Vgrd_array_new = Vgrd_array
        DSWrad_array_new = DSWrad_array
        DLWrad_array_new = DLWrad_array
        '''

        #all array transformed to united array
        Ta_array_unit = [Ta_array_new] * units.degree_Kelvin
        DSWrad_array_unit = [DSWrad_array_new] * units.watt/units.meter/units.meter
        DLWrad_array_unit = [DLWrad_array_new] * units.watt/units.meter/units.meter
        Spfh_array_unit = [Spfh_array_new] * units.g/units.g
        Ugrd_array_unit = [Ugrd_array_new] * units.meter_per_second
        Vgrd_array_unit = [Vgrd_array_new] * units.meter_per_second
        Pres_array_unit = [Pres_array_new] * units.pascal

        #calculate windspeed and relarive humidity
        rela_humidity_array_unit = mpcalc.relative_humidity_from_specific_humidity(Spfh_array_unit, Ta_array_unit, Pres_array_unit)
        windspeed_array_unit = np.sqrt(np.square(Ugrd_array_unit) + np.square(Vgrd_array_unit))
        rela_humidity_array_unit[np.isnan(rela_humidity_array_unit)] = 0

        #transform all united array to numpy array
        Ta_array = np.array(Ta_array_unit)
        DSWrad_array = np.array(DSWrad_array_unit)
        DLWrad_array = np.array(DLWrad_array_unit)
        Pres_array = np.array(Pres_array_unit)
        rela_humidity_array = np.array(rela_humidity_array_unit)
        windspeed_array = np.array(windspeed_array_unit)

        # max and min Lon/lat
        LonMin, LatMax, LonMax, LatMin = [Lon.min(), Lat.max(), Lon.max(), Lat.min()];

        # resolution
        N_Lat = len(Lat);
        N_Lon = len(Lon);
        Lon_Res = (LonMax - LonMin) / (float(N_Lon) - 1);
        Lat_Res = (LatMax - LatMin) / (float(N_Lat) - 1);

        # output file Ta
     #   driver = gdal.GetDriverByName('GTiff');
     #   out_tif_name = path_out + '/HMET_' + year + doy + '_Tah.tif';
     #   out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
     #   geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
     #   out_tif.SetGeoTransform(geotransform);
     #   srs = osr.SpatialReference();
     #   srs.ImportFromEPSG(4326);
     #   out_tif.SetProjection(srs.ExportToWkt());
     #   out_tif.GetRasterBand(1).WriteArray(Ta_array_new)
     #   out_tif.FlushCache()
     #   out_tif = None

        driver = gdal.GetDriverByName('GTiff');
        out_tif_name = path_out + '/HMET_' + year + doy + '_Tah_T' + tempreal_sign + '.tif';
        Ta_names.append(out_tif_name)
        out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
        geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
        out_tif.SetGeoTransform(geotransform);
        srs = osr.SpatialReference();
        srs.ImportFromEPSG(4326);
        out_tif.SetProjection(srs.ExportToWkt());
        out_tif.GetRasterBand(1).WriteArray(Ta_array_new)
        out_tif.FlushCache()
        out_tif = None

        # output file Ta
        driver = gdal.GetDriverByName('GTiff');
        out_tif_name = path_out + '/HMET_' + year + doy + '_DSWradh_T' + tempreal_sign + '.tif';
        DSWrad_names.append(out_tif_name)
        out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
        geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
        out_tif.SetGeoTransform(geotransform);
        srs = osr.SpatialReference();
        srs.ImportFromEPSG(4326);
        out_tif.SetProjection(srs.ExportToWkt());
        out_tif.GetRasterBand(1).WriteArray(DSWrad_array[0])
        out_tif.FlushCache()
        out_tif = None

        driver = gdal.GetDriverByName('GTiff');
        out_tif_name = path_out + '/HMET_' + year + doy + '_DLWradh_T' + tempreal_sign + '.tif';
        DLWrad_names.append(out_tif_name)
        out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
        geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
        out_tif.SetGeoTransform(geotransform);
        srs = osr.SpatialReference();
        srs.ImportFromEPSG(4326);
        out_tif.SetProjection(srs.ExportToWkt());
        out_tif.GetRasterBand(1).WriteArray(DLWrad_array[0])
        out_tif.FlushCache()
        out_tif = None

        driver = gdal.GetDriverByName('GTiff');
        out_tif_name = path_out + '/HMET_' + year + doy + '_Presh_T' + tempreal_sign + '.tif';
        Pres_names.append(out_tif_name)
        out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
        geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
        out_tif.SetGeoTransform(geotransform);
        srs = osr.SpatialReference();
        srs.ImportFromEPSG(4326);
        out_tif.SetProjection(srs.ExportToWkt());
        out_tif.GetRasterBand(1).WriteArray(Pres_array[0])
        out_tif.FlushCache()
        out_tif = None

        driver = gdal.GetDriverByName('GTiff');
        out_tif_name = path_out + '/HMET_' + year + doy + '_Relahmdyh_T' + tempreal_sign + '.tif';
        RH_names.append(out_tif_name)
        out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
        geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
        out_tif.SetGeoTransform(geotransform);
        srs = osr.SpatialReference();
        srs.ImportFromEPSG(4326);
        out_tif.SetProjection(srs.ExportToWkt());
        out_tif.GetRasterBand(1).WriteArray(rela_humidity_array[0])
        out_tif.FlushCache()
        out_tif = None

        driver = gdal.GetDriverByName('GTiff');
        out_tif_name = path_out + '/HMET_' + year + doy + '_windspeedh_T' + tempreal_sign + '.tif';
        WD_names.append(out_tif_name)
        out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
        geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
        out_tif.SetGeoTransform(geotransform);
        srs = osr.SpatialReference();
        srs.ImportFromEPSG(4326);
        out_tif.SetProjection(srs.ExportToWkt());
        out_tif.GetRasterBand(1).WriteArray(windspeed_array[0])
        out_tif.FlushCache()
        out_tif = None

        temperal_number = temperal_number + 1

    return Ta_names, DLWrad_names, DSWrad_names, Pres_names, RH_names, WD_names

def NWMhourlydata2tifT(path_in, path_out, year, doy):
    # path fold path of the file
    # year of the file
    jd = JulianDate_to_MMDD(year, doy)
    file_sub_name = 't16';
    Ta_names = []
    DSWrad_names = []
    DLWrad_names = []
    Pres_names = []
    RH_names = []
    WD_names = []
    file_path = path_in + '**/*' + jd + '*' + file_sub_name + '*'; #for server
    #file_path = path_in + '*' + jd + '*' + file_sub_name + '*'; #for PC
    filename = glob.glob(file_path)
    file = nc.Dataset(filename[0])
    Lon = file.variables['x'][:];
    Lat = file.variables['y'][:];
    pro_info = file.variables['ProjectionCoordinateSystem']
    proj = pro_info.esri_pe_string

    # read array
    Ta_array = np.asarray(file.variables['T2D'])[0]
    DSWrad_array = np.asarray(file.variables['SWDOWN'])[0]
    DLWrad_array = np.asarray(file.variables['LWDOWN'])[0]
    Spfh_array = np.asarray(file.variables['Q2D'])[0]
    Ugrd_array = np.asarray(file.variables['U2D'])[0]
    Vgrd_array = np.asarray(file.variables['V2D'])[0]
    Pres_array = np.asarray(file.variables['PSFC'])[0]

    # process bad value
    Ta_array[np.where(Ta_array == -1009900)] = 0
    DSWrad_array[np.where(DSWrad_array == -9999000)] = 0
    DLWrad_array[np.where(DLWrad_array == -9999000)] = 0
    Spfh_array[np.where(Spfh_array ==-9999000)] = 0
    Ugrd_array[np.where(Ugrd_array == -9999000)] = 0
    Vgrd_array[np.where(Vgrd_array == -9999000)] = 0
    Pres_array[np.where(Pres_array == -99990)] = 0

    Ta_array_new = Ta_array - Ta_array
    Spfh_array_new = Ta_array - Ta_array
    Pres_array_new = Ta_array - Ta_array
    Ugrd_array_new = Ta_array - Ta_array
    Vgrd_array_new = Ta_array - Ta_array
    DSWrad_array_new = Ta_array - Ta_array
    DLWrad_array_new = Ta_array - Ta_array

    img_size = Ta_array.shape

    for i in range(int(img_size[0])):
        Ta_array_new[i, :] = abs(Ta_array[img_size[0]-1-i, :])
        Spfh_array_new[i, :] = abs(Spfh_array[img_size[0] - 1 - i, :])
        Pres_array_new[i, :] = abs(Pres_array[img_size[0] - 1 - i, :])
        Ugrd_array_new[i, :] = abs(Ugrd_array[img_size[0] - 1 - i, :])
        Vgrd_array_new[i, :] = abs(Vgrd_array[img_size[0] - 1 - i, :])
        DSWrad_array_new[i, :] = abs(DSWrad_array[img_size[0] - 1 - i, :])
        DLWrad_array_new[i, :] = abs(DLWrad_array[img_size[0] - 1 - i, :])

    #all array transformed to united array
    Ta_array_unit = [Ta_array_new] * units.degree_Kelvin
    DSWrad_array_unit = [DSWrad_array_new] * units.watt/units.meter/units.meter
    DLWrad_array_unit = [DLWrad_array_new] * units.watt/units.meter/units.meter
    Spfh_array_unit = [Spfh_array_new] * units.g/units.g
    Ugrd_array_unit = [Ugrd_array_new] * units.meter_per_second
    Vgrd_array_unit = [Vgrd_array_new] * units.meter_per_second
    Pres_array_unit = [Pres_array_new] * units.pascal

    #calculate windspeed and relarive humidity
    rela_humidity_array_unit = mpcalc.relative_humidity_from_specific_humidity(Spfh_array_unit, Ta_array_unit, Pres_array_unit)
    windspeed_array_unit = np.sqrt(np.square(Ugrd_array_unit) + np.square(Vgrd_array_unit))

    #transform all united array to numpy array
    Ta_array = np.array(Ta_array_unit)
    DSWrad_array = np.array(DSWrad_array_unit)
    DLWrad_array = np.array(DLWrad_array_unit)
    Pres_array = np.array(Pres_array_unit)
    rela_humidity_array = np.array(rela_humidity_array_unit)
    windspeed_array = np.array(windspeed_array_unit)

    # max and min Lon/lat
    LonMin, LatMax, LonMax, LatMin = [Lon.min(), Lat.max(), Lon.max(), Lat.min()];

    # resolution
    N_Lat = len(Lat);
    N_Lon = len(Lon);
    Lon_Res = (LonMax - LonMin) / (float(N_Lon) - 1);
    Lat_Res = (LatMax - LatMin) / (float(N_Lat) - 1);

    # output file Ta
 #   driver = gdal.GetDriverByName('GTiff');
 #   out_tif_name = path_out + '/HMET_' + year + doy + '_Tah.tif';
 #   out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
 #   geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
 #   out_tif.SetGeoTransform(geotransform);
 #   srs = osr.SpatialReference();
 #   srs.ImportFromEPSG(4326);
 #   out_tif.SetProjection(srs.ExportToWkt());
 #   out_tif.GetRasterBand(1).WriteArray(Ta_array_new)
 #   out_tif.FlushCache()
 #   out_tif = None

    driver = gdal.GetDriverByName('GTiff');
    out_tif_name = path_out + '/HMET_' + year + doy + '_TahT.tif';
    Ta_names.append(out_tif_name)
    out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
    geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    srs = osr.SpatialReference();
    srs.ImportFromWkt(proj);
    out_tif.SetProjection(srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(Ta_array[0])
    out_tif.FlushCache()
    out_tif = None

    # output file Ta
    driver = gdal.GetDriverByName('GTiff');
    out_tif_name = path_out + '/HMET_' + year + doy + '_DSWradhT.tif';
    DSWrad_names.append(out_tif_name)
    out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
    geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    srs = osr.SpatialReference();
    srs.ImportFromWkt(proj);
    out_tif.SetProjection(srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(DSWrad_array[0])
    out_tif.FlushCache()
    out_tif = None

    driver = gdal.GetDriverByName('GTiff');
    out_tif_name = path_out + '/HMET_' + year + doy + '_DLWradhT.tif';
    DLWrad_names.append(out_tif_name)
    out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
    geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    srs = osr.SpatialReference();
    srs.ImportFromWkt(proj);
    out_tif.SetProjection(srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(DLWrad_array[0])
    out_tif.FlushCache()
    out_tif = None

    driver = gdal.GetDriverByName('GTiff');
    out_tif_name = path_out + '/HMET_' + year + doy + '_PreshT.tif';
    Pres_names.append(out_tif_name)
    out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
    geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    srs = osr.SpatialReference();
    srs.ImportFromWkt(proj);
    out_tif.SetProjection(srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(Pres_array[0])
    out_tif.FlushCache()
    out_tif = None

    driver = gdal.GetDriverByName('GTiff');
    out_tif_name = path_out + '/HMET_' + year + doy + '_RelahmdyhT.tif';
    RH_names.append(out_tif_name)
    out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
    geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    srs = osr.SpatialReference();
    srs.ImportFromWkt(proj);
    out_tif.SetProjection(srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(rela_humidity_array[0])
    out_tif.FlushCache()
    out_tif = None

    driver = gdal.GetDriverByName('GTiff');
    out_tif_name = path_out + '/HMET_' + year + doy + '_windspeedhT.tif';
    WD_names.append(out_tif_name)
    out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
    geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    srs = osr.SpatialReference();
    srs.ImportFromWkt(proj);
    out_tif.SetProjection(srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(windspeed_array[0])
    out_tif.FlushCache()
    out_tif = None

    return Ta_names, DLWrad_names, DSWrad_names, Pres_names, RH_names, WD_names

def NWMhourlydata2tifD(path_in, path_out, year, doy, doyp):
    # path fold path of the file
    # year of the file
    sub_name_listp = ['t17','t18','t19','t20','t21','t22','t23']
    sub_name_listc = ['t00', 't01', 't02', 't03', 't04', 't05', 't06', 't07', 't08', 't09', 't10', 't11', 't12', 't13', 't14', 't15', 't16']
    Ta_names = []
    DSWrad_names = []
    DLWrad_names = []
    Pres_names = []
    RH_names = []
    WD_names = []

    jdp = JulianDate_to_MMDD(year, doyp)
    jdc = JulianDate_to_MMDD(year, doy)
    #get the names of the original meteorogical data with the fix time of 10:30 am
    filenames = []
    for subname in sub_name_listp:
        path_temp = path_in + '**/*' + year + jdp + '*' + subname + '*'; #for server
        file_temp = glob.glob(path_temp)
        filenames.append(file_temp[0])
    for subname in sub_name_listc:
        path_temp = path_in + '**/*' + year + jdc + '*' + subname + '*'; #for server
        file_temp = glob.glob(path_temp)
        filenames.append(file_temp[0])

    #convert all hourly nc files to geotif
    temperal_number = 0
    for filename in filenames:
        tempreal_sign = str(temperal_number).zfill(2)
        file = nc.Dataset(filename)
        Lon = file.variables['x'][:];
        Lat = file.variables['y'][:];
        pro_info = file.variables['ProjectionCoordinateSystem']
        proj = pro_info.esri_pe_string

        # read array
        Ta_array = np.asarray(file.variables['T2D'])[0]
        DSWrad_array = np.asarray(file.variables['SWDOWN'])[0]
        DLWrad_array = np.asarray(file.variables['LWDOWN'])[0]
        Spfh_array = np.asarray(file.variables['Q2D'])[0]
        Ugrd_array = np.asarray(file.variables['U2D'])[0]
        Vgrd_array = np.asarray(file.variables['V2D'])[0]
        Pres_array = np.asarray(file.variables['PSFC'])[0]

        # process bad value
        Ta_array[np.where(Ta_array == -1009900)] = 0
        DSWrad_array[np.where(DSWrad_array == -9999000)] = 0
        DLWrad_array[np.where(DLWrad_array == -9999000)] = 0
        Spfh_array[np.where(Spfh_array ==-9999000)] = 0
        Ugrd_array[np.where(Ugrd_array == -9999000)] = 0
        Vgrd_array[np.where(Vgrd_array == -9999000)] = 0
        Pres_array[np.where(Pres_array == -99990)] = 0

        Ta_array_new = Ta_array - Ta_array
        Spfh_array_new = Ta_array - Ta_array
        Pres_array_new = Ta_array - Ta_array
        Ugrd_array_new = Ta_array - Ta_array
        Vgrd_array_new = Ta_array - Ta_array
        DSWrad_array_new = Ta_array - Ta_array
        DLWrad_array_new = Ta_array - Ta_array

        img_size = Ta_array.shape

        for i in range(int(img_size[0])):
            Ta_array_new[i, :] = abs(Ta_array[img_size[0]-1-i, :])
            Spfh_array_new[i, :] = abs(Spfh_array[img_size[0] - 1 - i, :])
            Pres_array_new[i, :] = abs(Pres_array[img_size[0] - 1 - i, :])
            Ugrd_array_new[i, :] = abs(Ugrd_array[img_size[0] - 1 - i, :])
            Vgrd_array_new[i, :] = abs(Vgrd_array[img_size[0] - 1 - i, :])
            DSWrad_array_new[i, :] = abs(DSWrad_array[img_size[0] - 1 - i, :])
            DLWrad_array_new[i, :] = abs(DLWrad_array[img_size[0] - 1 - i, :])

        #all array transformed to united array
        Ta_array_unit = [Ta_array_new] * units.degree_Kelvin
        DSWrad_array_unit = [DSWrad_array_new] * units.watt/units.meter/units.meter
        DLWrad_array_unit = [DLWrad_array_new] * units.watt/units.meter/units.meter
        Spfh_array_unit = [Spfh_array_new] * units.g/units.g
        Ugrd_array_unit = [Ugrd_array_new] * units.meter_per_second
        Vgrd_array_unit = [Vgrd_array_new] * units.meter_per_second
        Pres_array_unit = [Pres_array_new] * units.pascal

        #calculate windspeed and relarive humidity
        rela_humidity_array_unit = mpcalc.relative_humidity_from_specific_humidity(Spfh_array_unit, Ta_array_unit, Pres_array_unit)
        windspeed_array_unit = np.sqrt(np.square(Ugrd_array_unit) + np.square(Vgrd_array_unit))

        #transform all united array to numpy array
        Ta_array = np.array(Ta_array_unit)
        DSWrad_array = np.array(DSWrad_array_unit)
        DLWrad_array = np.array(DLWrad_array_unit)
        Pres_array = np.array(Pres_array_unit)
        rela_humidity_array = np.array(rela_humidity_array_unit)
        windspeed_array = np.array(windspeed_array_unit)

        # max and min Lon/lat
        LonMin, LatMax, LonMax, LatMin = [Lon.min(), Lat.max(), Lon.max(), Lat.min()];

        # resolution
        N_Lat = len(Lat);
        N_Lon = len(Lon);
        Lon_Res = (LonMax - LonMin) / (float(N_Lon) - 1);
        Lat_Res = (LatMax - LatMin) / (float(N_Lat) - 1);

        # output file Ta
     #   driver = gdal.GetDriverByName('GTiff');
     #   out_tif_name = path_out + '/HMET_' + year + doy + '_Tah.tif';
     #   out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
     #   geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
     #   out_tif.SetGeoTransform(geotransform);
     #   srs = osr.SpatialReference();
     #   srs.ImportFromEPSG(4326);
     #   out_tif.SetProjection(srs.ExportToWkt());
     #   out_tif.GetRasterBand(1).WriteArray(Ta_array_new)
     #   out_tif.FlushCache()
     #   out_tif = None

        driver = gdal.GetDriverByName('GTiff');
        out_tif_name = path_out + '/HMET_' + year + doy + '_Tah_T' + tempreal_sign + '.tif';
        Ta_names.append(out_tif_name)
        out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
        geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
        out_tif.SetGeoTransform(geotransform);
        srs = osr.SpatialReference();
        srs.ImportFromWkt(proj);
        out_tif.SetProjection(srs.ExportToWkt());
        out_tif.GetRasterBand(1).WriteArray(Ta_array[0])
        out_tif.FlushCache()
        out_tif = None

        # output file Ta
        driver = gdal.GetDriverByName('GTiff');
        out_tif_name = path_out + '/HMET_' + year + doy + '_DSWradh_T' + tempreal_sign + '.tif';
        DSWrad_names.append(out_tif_name)
        out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
        geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
        out_tif.SetGeoTransform(geotransform);
        srs = osr.SpatialReference();
        srs.ImportFromWkt(proj);
        out_tif.SetProjection(srs.ExportToWkt());
        out_tif.GetRasterBand(1).WriteArray(DSWrad_array[0])
        out_tif.FlushCache()
        out_tif = None

        driver = gdal.GetDriverByName('GTiff');
        out_tif_name = path_out + '/HMET_' + year + doy + '_DLWradh_T' + tempreal_sign + '.tif';
        DLWrad_names.append(out_tif_name)
        out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
        geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
        out_tif.SetGeoTransform(geotransform);
        srs = osr.SpatialReference();
        srs.ImportFromWkt(proj);
        out_tif.SetProjection(srs.ExportToWkt());
        out_tif.GetRasterBand(1).WriteArray(DLWrad_array[0])
        out_tif.FlushCache()
        out_tif = None

        driver = gdal.GetDriverByName('GTiff');
        out_tif_name = path_out + '/HMET_' + year + doy + '_Presh_T' + tempreal_sign + '.tif';
        Pres_names.append(out_tif_name)
        out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
        geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
        out_tif.SetGeoTransform(geotransform);
        srs = osr.SpatialReference();
        srs.ImportFromWkt(proj);
        out_tif.SetProjection(srs.ExportToWkt());
        out_tif.GetRasterBand(1).WriteArray(Pres_array[0])
        out_tif.FlushCache()
        out_tif = None

        driver = gdal.GetDriverByName('GTiff');
        out_tif_name = path_out + '/HMET_' + year + doy + '_Relahmdyh_T' + tempreal_sign + '.tif';
        RH_names.append(out_tif_name)
        out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
        geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
        out_tif.SetGeoTransform(geotransform);
        srs = osr.SpatialReference();
        srs.ImportFromWkt(proj);
        out_tif.SetProjection(srs.ExportToWkt());
        out_tif.GetRasterBand(1).WriteArray(rela_humidity_array[0])
        out_tif.FlushCache()
        out_tif = None

        driver = gdal.GetDriverByName('GTiff');
        out_tif_name = path_out + '/HMET_' + year + doy + '_windspeedh_T' + tempreal_sign + '.tif';
        WD_names.append(out_tif_name)
        out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
        geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
        out_tif.SetGeoTransform(geotransform);
        srs = osr.SpatialReference();
        srs.ImportFromWkt(proj);
        out_tif.SetProjection(srs.ExportToWkt());
        out_tif.GetRasterBand(1).WriteArray(windspeed_array[0])
        out_tif.FlushCache()
        out_tif = None

        temperal_number = temperal_number + 1

    return Ta_names, DLWrad_names, DSWrad_names, Pres_names, RH_names, WD_names

def NWMhourlydata2tifD_LD(path_in, path_out, year, yearp, doy, doyp):
    # path fold path of the file
    # year of the file
    sub_name_listp = ['17','18','19','20','21','22','23']
    sub_name_listc = ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16']
    Ta_names = []
    DSWrad_names = []
    DLWrad_names = []
    Pres_names = []
    RH_names = []
    WD_names = []

    jdp = JulianDate_to_MMDD(yearp, doyp)
    jdc = JulianDate_to_MMDD(year, doy)
    #get the names of the original meteorogical data with the fix time of 10:30 am
    filenames = []
    for subname in sub_name_listp:
        path_temp = path_in + yearp + jdp + subname + '*'; #for server
        file_temp = glob.glob(path_temp)
        filenames.append(file_temp[0])
    for subname in sub_name_listc:
        path_temp = path_in + year + jdc + subname + '*'; #for server
        file_temp = glob.glob(path_temp)
        filenames.append(file_temp[0])

    #convert all hourly nc files to geotif
    temperal_number = 0
    for filename in filenames:
        tempreal_sign = str(temperal_number).zfill(2)
        file = nc.Dataset(filename)
        Lat = file.variables['south_north'][:]
        Lon = file.variables['west_east'][:]
        para_srs = osr.SpatialReference();
        wkt = 'PROJCS["USA_Contiguous_Albers_Equal_Area_Conic",GEOGCS["GCS_North_American_1983",DATUM["D_North_American_1983",SPHEROID["GRS_1980",6378137,298.257222101]],PRIMEM["Greenwich",0],UNIT["Degree",0.017453292519943295]],PROJECTION["Albers"],PARAMETER["False_Easting",0],PARAMETER["False_Northing",0],PARAMETER["central_meridian",-96],PARAMETER["Standard_Parallel_1",29.5],PARAMETER["Standard_Parallel_2",45.5],PARAMETER["latitude_of_origin",23],UNIT["Meter",1]]'
        para_srs.ImportFromWkt(wkt);
        para_N_Lat = len(Lat);
        para_N_Lon = len(Lon);
        para_LonMin, para_LatMax, para_LonMax, para_LatMin = [Lon.min(), Lat.max(), Lon.max(), Lat.min()];
        para_Lon_Res = (para_LonMax - para_LonMin) / (float(para_N_Lon) - 1);
        para_Lat_Res = (para_LatMax - para_LatMin) / (float(para_N_Lat) - 1);

        #pro_info = file.variables['ProjectionCoordinateSystem']
        #proj = pro_info.esri_pe_string

        # read array
        Ta_array = np.asarray(file.variables['t2d_nwm'])[0]
        DSWrad_array = np.asarray(file.variables['swdown_nwm'])[0]
        DLWrad_array = np.asarray(file.variables['lwdown_nwm'])[0]
        Spfh_array = np.asarray(file.variables['q2d_nwm'])[0]
        Ugrd_array = np.asarray(file.variables['u2d_nwm'])[0]
        Vgrd_array = np.asarray(file.variables['v2d_nwm'])[0]
        Pres_array = np.asarray(file.variables['psfc_nwm'])[0]

        # process bad value
        Ta_array[np.where(Ta_array == 9.96921e+36)] = 0
        DSWrad_array[np.where(DSWrad_array == 9.96921e+36)] = 0
        DLWrad_array[np.where(DLWrad_array == 9.96921e+36)] = 0
        Spfh_array[np.where(Spfh_array == 9.96921e+36)] = 0
        Ugrd_array[np.where(Ugrd_array == 9.96921e+36)] = 0
        Vgrd_array[np.where(Vgrd_array == 9.96921e+36)] = 0
        Pres_array[np.where(Pres_array == 9.96921e+36)] = 0

        Ta_array_new = Ta_array - Ta_array
        Spfh_array_new = Ta_array - Ta_array
        Pres_array_new = Ta_array - Ta_array
        Ugrd_array_new = Ta_array - Ta_array
        Vgrd_array_new = Ta_array - Ta_array
        DSWrad_array_new = Ta_array - Ta_array
        DLWrad_array_new = Ta_array - Ta_array

        img_size = Ta_array.shape

        for i in range(int(img_size[0])):
            Ta_array_new[i, :] = abs(Ta_array[img_size[0]-1-i, :])
            Spfh_array_new[i, :] = abs(Spfh_array[img_size[0] - 1 - i, :])
            Pres_array_new[i, :] = abs(Pres_array[img_size[0] - 1 - i, :])
            Ugrd_array_new[i, :] = abs(Ugrd_array[img_size[0] - 1 - i, :])
            Vgrd_array_new[i, :] = abs(Vgrd_array[img_size[0] - 1 - i, :])
            DSWrad_array_new[i, :] = abs(DSWrad_array[img_size[0] - 1 - i, :])
            DLWrad_array_new[i, :] = abs(DLWrad_array[img_size[0] - 1 - i, :])

        #all array transformed to united array
        Ta_array_unit = [Ta_array_new] * units.degree_Kelvin
        DSWrad_array_unit = [DSWrad_array_new] * units.watt/units.meter/units.meter
        DLWrad_array_unit = [DLWrad_array_new] * units.watt/units.meter/units.meter
        Spfh_array_unit = [Spfh_array_new] * units.g/units.g
        Ugrd_array_unit = [Ugrd_array_new] * units.meter_per_second
        Vgrd_array_unit = [Vgrd_array_new] * units.meter_per_second
        Pres_array_unit = [Pres_array_new] * units.pascal

        #calculate windspeed and relarive humidity
        rela_humidity_array_unit = mpcalc.relative_humidity_from_specific_humidity(Spfh_array_unit, Ta_array_unit, Pres_array_unit)
        windspeed_array_unit = np.sqrt(np.square(Ugrd_array_unit) + np.square(Vgrd_array_unit))

        #transform all united array to numpy array
        Ta_array = np.array(Ta_array_unit)
        DSWrad_array = np.array(DSWrad_array_unit)
        DLWrad_array = np.array(DLWrad_array_unit)
        Pres_array = np.array(Pres_array_unit)
        rela_humidity_array = np.array(rela_humidity_array_unit)
        windspeed_array = np.array(windspeed_array_unit)

        # max and min Lon/lat
        LonMin, LatMax, LonMax, LatMin = [Lon.min(), Lat.max(), Lon.max(), Lat.min()];

        # resolution
        N_Lat = len(Lat);
        N_Lon = len(Lon);
        Lon_Res = (LonMax - LonMin) / (float(N_Lon) - 1);
        Lat_Res = (LatMax - LatMin) / (float(N_Lat) - 1);

        # output file Ta
     #   driver = gdal.GetDriverByName('GTiff');
     #   out_tif_name = path_out + '/HMET_' + year + doy + '_Tah.tif';
     #   out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
     #   geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
     #   out_tif.SetGeoTransform(geotransform);
     #   srs = osr.SpatialReference();
     #   srs.ImportFromEPSG(4326);
     #   out_tif.SetProjection(srs.ExportToWkt());
     #   out_tif.GetRasterBand(1).WriteArray(Ta_array_new)
     #   out_tif.FlushCache()
     #   out_tif = None

        driver = gdal.GetDriverByName('GTiff');
        out_tif_name = path_out + '/HMET_' + year + doy + '_Tah_T' + tempreal_sign + '.tif';
        Ta_names.append(out_tif_name)
        out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
        geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
        out_tif.SetGeoTransform(geotransform);
        out_tif.SetProjection(para_srs.ExportToWkt());
        out_tif.GetRasterBand(1).WriteArray(Ta_array[0])
        out_tif.FlushCache()
        out_tif = None

        # output file Ta
        driver = gdal.GetDriverByName('GTiff');
        out_tif_name = path_out + '/HMET_' + year + doy + '_DSWradh_T' + tempreal_sign + '.tif';
        DSWrad_names.append(out_tif_name)
        out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
        geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
        out_tif.SetGeoTransform(geotransform);
        out_tif.SetProjection(para_srs.ExportToWkt());
        out_tif.GetRasterBand(1).WriteArray(DSWrad_array[0])
        out_tif.FlushCache()
        out_tif = None

        driver = gdal.GetDriverByName('GTiff');
        out_tif_name = path_out + '/HMET_' + year + doy + '_DLWradh_T' + tempreal_sign + '.tif';
        DLWrad_names.append(out_tif_name)
        out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
        geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
        out_tif.SetGeoTransform(geotransform);
        out_tif.SetProjection(para_srs.ExportToWkt());
        out_tif.GetRasterBand(1).WriteArray(DLWrad_array[0])
        out_tif.FlushCache()
        out_tif = None

        driver = gdal.GetDriverByName('GTiff');
        out_tif_name = path_out + '/HMET_' + year + doy + '_Presh_T' + tempreal_sign + '.tif';
        Pres_names.append(out_tif_name)
        out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
        geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
        out_tif.SetGeoTransform(geotransform);
        out_tif.SetProjection(para_srs.ExportToWkt());
        out_tif.GetRasterBand(1).WriteArray(Pres_array[0])
        out_tif.FlushCache()
        out_tif = None

        driver = gdal.GetDriverByName('GTiff');
        out_tif_name = path_out + '/HMET_' + year + doy + '_Relahmdyh_T' + tempreal_sign + '.tif';
        RH_names.append(out_tif_name)
        out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
        geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
        out_tif.SetGeoTransform(geotransform);
        out_tif.SetProjection(para_srs.ExportToWkt());
        out_tif.GetRasterBand(1).WriteArray(rela_humidity_array[0])
        out_tif.FlushCache()
        out_tif = None

        driver = gdal.GetDriverByName('GTiff');
        out_tif_name = path_out + '/HMET_' + year + doy + '_windspeedh_T' + tempreal_sign + '.tif';
        WD_names.append(out_tif_name)
        out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
        geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
        out_tif.SetGeoTransform(geotransform);
        out_tif.SetProjection(para_srs.ExportToWkt());
        out_tif.GetRasterBand(1).WriteArray(windspeed_array[0])
        out_tif.FlushCache()
        out_tif = None

        temperal_number = temperal_number + 1

    return Ta_names, DLWrad_names, DSWrad_names, Pres_names, RH_names, WD_names

def GFShourlydata2tifD_LD(path_in, path_out, year, yearp, doy, doyp):
    # path fold path of the file
    # year of the file
    sub_name_listp = ['17','18','19','20','21','22','23']
    sub_name_listc = ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16']
    Ta_names = []
    DSWrad_names = []
    DLWrad_names = []
    Pres_names = []
    RH_names = []
    WD_names = []

    jdp = JulianDate_to_MMDD(yearp, doyp)
    jdc = JulianDate_to_MMDD(year, doy)
    #get the names of the original meteorogical data with the fix time of 10:30 am
    filenames = []
    for subname in sub_name_listp:
        path_temp = path_in + yearp + jdp + subname + '*'; #for server
        file_temp = glob.glob(path_temp)
        filenames.append(file_temp[0])
    for subname in sub_name_listc:
        path_temp = path_in + year + jdc + subname + '*'; #for server
        file_temp = glob.glob(path_temp)
        filenames.append(file_temp[0])

    #convert all hourly nc files to geotif
    temperal_number = 0
    for filename in filenames:
        tempreal_sign = str(temperal_number).zfill(2)
        file = nc.Dataset(filename)
        Lat = file.variables['south_north'][:]
        Lon = file.variables['west_east'][:]
        para_srs = osr.SpatialReference();
        wkt = 'PROJCS["USA_Contiguous_Albers_Equal_Area_Conic",GEOGCS["GCS_North_American_1983",DATUM["D_North_American_1983",SPHEROID["GRS_1980",6378137,298.257222101]],PRIMEM["Greenwich",0],UNIT["Degree",0.017453292519943295]],PROJECTION["Albers"],PARAMETER["False_Easting",0],PARAMETER["False_Northing",0],PARAMETER["central_meridian",-96],PARAMETER["Standard_Parallel_1",29.5],PARAMETER["Standard_Parallel_2",45.5],PARAMETER["latitude_of_origin",23],UNIT["Meter",1]]'
        para_srs.ImportFromWkt(wkt);
        para_N_Lat = len(Lat);
        para_N_Lon = len(Lon);
        para_LonMin, para_LatMax, para_LonMax, para_LatMin = [Lon.min(), Lat.max(), Lon.max(), Lat.min()];
        para_Lon_Res = (para_LonMax - para_LonMin) / (float(para_N_Lon) - 1);
        para_Lat_Res = (para_LatMax - para_LatMin) / (float(para_N_Lat) - 1);

        #pro_info = file.variables['ProjectionCoordinateSystem']
        #proj = pro_info.esri_pe_string

        # read array
        Ta_array = np.asarray(file.variables['t2d_gfs'])[0]
        DSWrad_array = np.asarray(file.variables['swdown_gfs'])[0]
        DLWrad_array = np.asarray(file.variables['lwdown_gfs'])[0]
        Spfh_array = np.asarray(file.variables['q2d_gfs'])[0]
        Ugrd_array = np.asarray(file.variables['u2d_gfs'])[0]
        Vgrd_array = np.asarray(file.variables['v2d_gfs'])[0]
        Pres_array = np.asarray(file.variables['psfc_gfs'])[0]

        # process bad value
        Ta_array[np.where(Ta_array == 9.96921e+36)] = 0
        DSWrad_array[np.where(DSWrad_array == 9.96921e+36)] = 0
        DLWrad_array[np.where(DLWrad_array == 9.96921e+36)] = 0
        Spfh_array[np.where(Spfh_array == 9.96921e+36)] = 0
        Ugrd_array[np.where(Ugrd_array == 9.96921e+36)] = 0
        Vgrd_array[np.where(Vgrd_array == 9.96921e+36)] = 0
        Pres_array[np.where(Pres_array == 9.96921e+36)] = 0

        Ta_array_new = Ta_array - Ta_array
        Spfh_array_new = Ta_array - Ta_array
        Pres_array_new = Ta_array - Ta_array
        Ugrd_array_new = Ta_array - Ta_array
        Vgrd_array_new = Ta_array - Ta_array
        DSWrad_array_new = Ta_array - Ta_array
        DLWrad_array_new = Ta_array - Ta_array

        img_size = Ta_array.shape

        for i in range(int(img_size[0])):
            Ta_array_new[i, :] = abs(Ta_array[img_size[0]-1-i, :])
            Spfh_array_new[i, :] = abs(Spfh_array[img_size[0] - 1 - i, :])
            Pres_array_new[i, :] = abs(Pres_array[img_size[0] - 1 - i, :])
            Ugrd_array_new[i, :] = abs(Ugrd_array[img_size[0] - 1 - i, :])
            Vgrd_array_new[i, :] = abs(Vgrd_array[img_size[0] - 1 - i, :])
            DSWrad_array_new[i, :] = abs(DSWrad_array[img_size[0] - 1 - i, :])
            DLWrad_array_new[i, :] = abs(DLWrad_array[img_size[0] - 1 - i, :])

        #all array transformed to united array
        Ta_array_unit = [Ta_array_new] * units.degree_Kelvin
        DSWrad_array_unit = [DSWrad_array_new] * units.watt/units.meter/units.meter
        DLWrad_array_unit = [DLWrad_array_new] * units.watt/units.meter/units.meter
        Spfh_array_unit = [Spfh_array_new] * units.g/units.g
        Ugrd_array_unit = [Ugrd_array_new] * units.meter_per_second
        Vgrd_array_unit = [Vgrd_array_new] * units.meter_per_second
        Pres_array_unit = [Pres_array_new] * units.pascal

        #calculate windspeed and relarive humidity
        rela_humidity_array_unit = mpcalc.relative_humidity_from_specific_humidity(Spfh_array_unit, Ta_array_unit, Pres_array_unit)
        windspeed_array_unit = np.sqrt(np.square(Ugrd_array_unit) + np.square(Vgrd_array_unit))

        #transform all united array to numpy array
        Ta_array = np.array(Ta_array_unit)
        DSWrad_array = np.array(DSWrad_array_unit)
        DLWrad_array = np.array(DLWrad_array_unit)
        Pres_array = np.array(Pres_array_unit)
        rela_humidity_array = np.array(rela_humidity_array_unit)
        windspeed_array = np.array(windspeed_array_unit)

        # max and min Lon/lat
        LonMin, LatMax, LonMax, LatMin = [Lon.min(), Lat.max(), Lon.max(), Lat.min()];

        # resolution
        N_Lat = len(Lat);
        N_Lon = len(Lon);
        Lon_Res = (LonMax - LonMin) / (float(N_Lon) - 1);
        Lat_Res = (LatMax - LatMin) / (float(N_Lat) - 1);

        # output file Ta
     #   driver = gdal.GetDriverByName('GTiff');
     #   out_tif_name = path_out + '/HMET_' + year + doy + '_Tah.tif';
     #   out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
     #   geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
     #   out_tif.SetGeoTransform(geotransform);
     #   srs = osr.SpatialReference();
     #   srs.ImportFromEPSG(4326);
     #   out_tif.SetProjection(srs.ExportToWkt());
     #   out_tif.GetRasterBand(1).WriteArray(Ta_array_new)
     #   out_tif.FlushCache()
     #   out_tif = None

        driver = gdal.GetDriverByName('GTiff');
        out_tif_name = path_out + '/HMET_' + year + doy + '_Tah_T' + tempreal_sign + '.tif';
        Ta_names.append(out_tif_name)
        out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
        geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
        out_tif.SetGeoTransform(geotransform);
        out_tif.SetProjection(para_srs.ExportToWkt());
        out_tif.GetRasterBand(1).WriteArray(Ta_array[0])
        out_tif.FlushCache()
        out_tif = None

        # output file Ta
        driver = gdal.GetDriverByName('GTiff');
        out_tif_name = path_out + '/HMET_' + year + doy + '_DSWradh_T' + tempreal_sign + '.tif';
        DSWrad_names.append(out_tif_name)
        out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
        geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
        out_tif.SetGeoTransform(geotransform);
        out_tif.SetProjection(para_srs.ExportToWkt());
        out_tif.GetRasterBand(1).WriteArray(DSWrad_array[0])
        out_tif.FlushCache()
        out_tif = None

        driver = gdal.GetDriverByName('GTiff');
        out_tif_name = path_out + '/HMET_' + year + doy + '_DLWradh_T' + tempreal_sign + '.tif';
        DLWrad_names.append(out_tif_name)
        out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
        geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
        out_tif.SetGeoTransform(geotransform);
        out_tif.SetProjection(para_srs.ExportToWkt());
        out_tif.GetRasterBand(1).WriteArray(DLWrad_array[0])
        out_tif.FlushCache()
        out_tif = None

        driver = gdal.GetDriverByName('GTiff');
        out_tif_name = path_out + '/HMET_' + year + doy + '_Presh_T' + tempreal_sign + '.tif';
        Pres_names.append(out_tif_name)
        out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
        geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
        out_tif.SetGeoTransform(geotransform);
        out_tif.SetProjection(para_srs.ExportToWkt());
        out_tif.GetRasterBand(1).WriteArray(Pres_array[0])
        out_tif.FlushCache()
        out_tif = None

        driver = gdal.GetDriverByName('GTiff');
        out_tif_name = path_out + '/HMET_' + year + doy + '_Relahmdyh_T' + tempreal_sign + '.tif';
        RH_names.append(out_tif_name)
        out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
        geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
        out_tif.SetGeoTransform(geotransform);
        out_tif.SetProjection(para_srs.ExportToWkt());
        out_tif.GetRasterBand(1).WriteArray(rela_humidity_array[0])
        out_tif.FlushCache()
        out_tif = None

        driver = gdal.GetDriverByName('GTiff');
        out_tif_name = path_out + '/HMET_' + year + doy + '_windspeedh_T' + tempreal_sign + '.tif';
        WD_names.append(out_tif_name)
        out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
        geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
        out_tif.SetGeoTransform(geotransform);
        out_tif.SetProjection(para_srs.ExportToWkt());
        out_tif.GetRasterBand(1).WriteArray(windspeed_array[0])
        out_tif.FlushCache()
        out_tif = None

        temperal_number = temperal_number + 1

    return Ta_names, DLWrad_names, DSWrad_names, Pres_names, RH_names, WD_names

def NLDAShourlydata2tifD_LD(path_in, path_out, year, yearp, doy, doyp):
    # path fold path of the file
    # year of the file
    sub_name_listp = ['17','18','19','20','21','22','23']
    sub_name_listc = ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16']
    Ta_names = []
    DSWrad_names = []
    DLWrad_names = []
    Pres_names = []
    RH_names = []
    WD_names = []
    jdp = JulianDate_to_MMDD(yearp, doyp)
    jdc = JulianDate_to_MMDD(year, doy)
    #get the names of the original meteorogical data with the fix time of 10:30 am
    filenames = []
    for subname in sub_name_listp:
        path_temp = path_in + 'NLDAS*' + yearp + jdp + '.' + subname + '*'; #for server
        file_temp = glob.glob(path_temp)
        filenames.append(file_temp[0])
    for subname in sub_name_listc:
        path_temp = path_in + 'NLDAS*' + year + jdc + '.' +  subname + '*'; #for server
        file_temp = glob.glob(path_temp)
        filenames.append(file_temp[0])
    #convert all hourly nc files to geotif
    temperal_number = 0
    for filename in filenames:
        tempreal_sign = str(temperal_number).zfill(2)
        file = nc.Dataset(filename)
        Lon = file.variables['lon'][:]
        Lat = file.variables['lat'][:]
        #coor = file.coordinate_system;
        #coor_num = int(coor[5:]);
        para_srs = osr.SpatialReference();
        para_srs.ImportFromEPSG(4326);
        #wkt = 'PROJCS["USA_Contiguous_Albers_Equal_Area_Conic",GEOGCS["GCS_North_American_1983",DATUM["D_North_American_1983",SPHEROID["GRS_1980",6378137,298.257222101]],PRIMEM["Greenwich",0],UNIT["Degree",0.017453292519943295]],PROJECTION["Albers"],PARAMETER["False_Easting",0],PARAMETER["False_Northing",0],PARAMETER["central_meridian",-96],PARAMETER["Standard_Parallel_1",29.5],PARAMETER["Standard_Parallel_2",45.5],PARAMETER["latitude_of_origin",23],UNIT["Meter",1]]'
        #para_srs.ImportFromWkt(wkt);
        para_N_Lat = len(Lat);
        para_N_Lon = len(Lon);
        para_LonMin, para_LatMax, para_LonMax, para_LatMin = [Lon.min(), Lat.max(), Lon.max(), Lat.min()];
        para_Lon_Res = (para_LonMax - para_LonMin) / (float(para_N_Lon) - 1);
        para_Lat_Res = (para_LatMax - para_LatMin) / (float(para_N_Lat) - 1);
        #pro_info = file.variables['ProjectionCoordinateSystem']
        #proj = pro_info.esri_pe_string
        # read array
        Ta_array = np.asarray(file.variables['TMP'])[0,0]
        DSWrad_array = np.asarray(file.variables['DSWRF'])[0]
        DLWrad_array = np.asarray(file.variables['DLWRF'])[0]
        Spfh_array = np.asarray(file.variables['SPFH'])[0,0]
        Ugrd_array = np.asarray(file.variables['UGRD'])[0,0]
        Vgrd_array = np.asarray(file.variables['VGRD'])[0,0]
        Pres_array = np.asarray(file.variables['PRES'])[0]
        # process bad value
        Ta_array[np.where(Ta_array == 1e+20)] = 0
        DSWrad_array[np.where(DSWrad_array == 1e+20)] = 0
        DLWrad_array[np.where(DLWrad_array == 1e+20)] = 0
        Spfh_array[np.where(Spfh_array == 1e+20)] = 0
        Ugrd_array[np.where(Ugrd_array == 1e+20)] = 0
        Vgrd_array[np.where(Vgrd_array == 1e+20)] = 0
        Pres_array[np.where(Pres_array == 1e+20)] = 0
        Ta_array_new = Ta_array - Ta_array
        Spfh_array_new = Ta_array - Ta_array
        Pres_array_new = Ta_array - Ta_array
        Ugrd_array_new = Ta_array - Ta_array
        Vgrd_array_new = Ta_array - Ta_array
        DSWrad_array_new = Ta_array - Ta_array
        DLWrad_array_new = Ta_array - Ta_array
        img_size = Ta_array.shape
        for i in range(int(img_size[0])):
            Ta_array_new[i, :] = abs(Ta_array[img_size[0]-1-i, :])
            Spfh_array_new[i, :] = abs(Spfh_array[img_size[0] - 1 - i, :])
            Pres_array_new[i, :] = abs(Pres_array[img_size[0] - 1 - i, :])
            Ugrd_array_new[i, :] = abs(Ugrd_array[img_size[0] - 1 - i, :])
            Vgrd_array_new[i, :] = abs(Vgrd_array[img_size[0] - 1 - i, :])
            DSWrad_array_new[i, :] = abs(DSWrad_array[img_size[0] - 1 - i, :])
            DLWrad_array_new[i, :] = abs(DLWrad_array[img_size[0] - 1 - i, :])
        #all array transformed to united array
        Ta_array_unit = [Ta_array_new] * units.degree_Kelvin
        DSWrad_array_unit = [DSWrad_array_new] * units.watt/units.meter/units.meter
        DLWrad_array_unit = [DLWrad_array_new] * units.watt/units.meter/units.meter
        Spfh_array_unit = [Spfh_array_new] * units.g/units.g
        Ugrd_array_unit = [Ugrd_array_new] * units.meter_per_second
        Vgrd_array_unit = [Vgrd_array_new] * units.meter_per_second
        Pres_array_unit = [Pres_array_new] * units.pascal
        #calculate windspeed and relarive humidity
        rela_humidity_array_unit = mpcalc.relative_humidity_from_specific_humidity(Spfh_array_unit, Ta_array_unit, Pres_array_unit)
        windspeed_array_unit = np.sqrt(np.square(Ugrd_array_unit) + np.square(Vgrd_array_unit))
        #transform all united array to numpy array
        Ta_array = np.array(Ta_array_unit)
        DSWrad_array = np.array(DSWrad_array_unit)
        DLWrad_array = np.array(DLWrad_array_unit)
        Pres_array = np.array(Pres_array_unit)
        rela_humidity_array = np.array(rela_humidity_array_unit)
        windspeed_array = np.array(windspeed_array_unit)
        # max and min Lon/lat
        LonMin, LatMax, LonMax, LatMin = [Lon.min(), Lat.max(), Lon.max(), Lat.min()];
        # resolution
        N_Lat = len(Lat);
        N_Lon = len(Lon);
        Lon_Res = (LonMax - LonMin) / (float(N_Lon) - 1);
        Lat_Res = (LatMax - LatMin) / (float(N_Lat) - 1);
        driver = gdal.GetDriverByName('GTiff');
        out_tif_name = path_out + '/HMET_' + year + doy + '_Tah_T' + tempreal_sign + '.tif';
        Ta_names.append(out_tif_name)
        out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
        geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
        out_tif.SetGeoTransform(geotransform);
        out_tif.SetProjection(para_srs.ExportToWkt());
        out_tif.GetRasterBand(1).WriteArray(Ta_array[0])
        out_tif.FlushCache()
        out_tif = None
        # output file Ta
        driver = gdal.GetDriverByName('GTiff');
        out_tif_name = path_out + '/HMET_' + year + doy + '_DSWradh_T' + tempreal_sign + '.tif';
        DSWrad_names.append(out_tif_name)
        out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
        geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
        out_tif.SetGeoTransform(geotransform);
        out_tif.SetProjection(para_srs.ExportToWkt());
        out_tif.GetRasterBand(1).WriteArray(DSWrad_array[0])
        out_tif.FlushCache()
        out_tif = None
        driver = gdal.GetDriverByName('GTiff');
        out_tif_name = path_out + '/HMET_' + year + doy + '_DLWradh_T' + tempreal_sign + '.tif';
        DLWrad_names.append(out_tif_name)
        out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
        geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
        out_tif.SetGeoTransform(geotransform);
        out_tif.SetProjection(para_srs.ExportToWkt());
        out_tif.GetRasterBand(1).WriteArray(DLWrad_array[0])
        out_tif.FlushCache()
        out_tif = None
        driver = gdal.GetDriverByName('GTiff');
        out_tif_name = path_out + '/HMET_' + year + doy + '_Presh_T' + tempreal_sign + '.tif';
        Pres_names.append(out_tif_name)
        out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
        geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
        out_tif.SetGeoTransform(geotransform);
        out_tif.SetProjection(para_srs.ExportToWkt());
        out_tif.GetRasterBand(1).WriteArray(Pres_array[0])
        out_tif.FlushCache()
        out_tif = None
        driver = gdal.GetDriverByName('GTiff');
        out_tif_name = path_out + '/HMET_' + year + doy + '_Relahmdyh_T' + tempreal_sign + '.tif';
        RH_names.append(out_tif_name)
        out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
        geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
        out_tif.SetGeoTransform(geotransform);
        out_tif.SetProjection(para_srs.ExportToWkt());
        out_tif.GetRasterBand(1).WriteArray(rela_humidity_array[0])
        out_tif.FlushCache()
        out_tif = None
        driver = gdal.GetDriverByName('GTiff');
        out_tif_name = path_out + '/HMET_' + year + doy + '_windspeedh_T' + tempreal_sign + '.tif';
        WD_names.append(out_tif_name)
        out_tif = driver.Create(out_tif_name, N_Lon, N_Lat, 1, gdal.GDT_Float32);
        geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
        out_tif.SetGeoTransform(geotransform);
        out_tif.SetProjection(para_srs.ExportToWkt());
        out_tif.GetRasterBand(1).WriteArray(windspeed_array[0])
        out_tif.FlushCache()
        out_tif = None
        temperal_number = temperal_number + 1
    return Ta_names, DLWrad_names, DSWrad_names, Pres_names, RH_names, WD_names

def NoahSM2tif(filename, outpath):
    file = nc.Dataset(filename)
    loc_index = filename.find('.1600')
    datex = filename[loc_index-8:loc_index]
    year = datex[0:4]
    month = datex[4:6]
    day = datex[6:8]
    doy = date2doy(int(year), int(month), int(day))
    outname1 = outpath + year + str(doy) + '_SM1.tif'
    outname2 = outpath + year + str(doy) + '_SM2.tif'
    outname3 = outpath + year + str(doy) + '_SM3.tif'
    file = nc.Dataset(filename)
    Lon = file.variables['lon'][:]
    Lat = file.variables['lat'][:]
    # coor = file.coordinate_system;
    # coor_num = int(coor[5:]);
    para_srs = osr.SpatialReference();
    para_srs.ImportFromEPSG(4326);
    # wkt = 'PROJCS["USA_Contiguous_Albers_Equal_Area_Conic",GEOGCS["GCS_North_American_1983",DATUM["D_North_American_1983",SPHEROID["GRS_1980",6378137,298.257222101]],PRIMEM["Greenwich",0],UNIT["Degree",0.017453292519943295]],PROJECTION["Albers"],PARAMETER["False_Easting",0],PARAMETER["False_Northing",0],PARAMETER["central_meridian",-96],PARAMETER["Standard_Parallel_1",29.5],PARAMETER["Standard_Parallel_2",45.5],PARAMETER["latitude_of_origin",23],UNIT["Meter",1]]'
    # para_srs.ImportFromWkt(wkt);
    para_N_Lat = len(Lat);
    para_N_Lon = len(Lon);
    para_LonMin, para_LatMax, para_LonMax, para_LatMin = [Lon.min(), Lat.max(), Lon.max(), Lat.min()];
    para_Lon_Res = (para_LonMax - para_LonMin) / (float(para_N_Lon) - 1);
    para_Lat_Res = (para_LatMax - para_LatMin) / (float(para_N_Lat) - 1);

    SML1_array = np.asarray(file.variables['SOILM'])[0, 2]
    SML2_array = np.asarray(file.variables['SOILM'])[0, 3]
    SML3_array = np.asarray(file.variables['SOILM'])[0, 4]
    SML1_array[np.where(SML1_array == 1e+20)] = 0
    SML2_array[np.where(SML2_array == 1e+20)] = 0
    SML3_array[np.where(SML3_array == 1e+20)] = 0
    SML1_array_new = SML1_array - SML1_array
    SML2_array_new = SML1_array - SML1_array
    SML3_array_new = SML1_array - SML1_array
    img_size = SML1_array.shape
    for i in range(int(img_size[0])):
        SML1_array_new[i, :] = abs(SML1_array[img_size[0] - 1 - i, :])
        SML2_array_new[i, :] = abs(SML2_array[img_size[0] - 1 - i, :])
        SML3_array_new[i, :] = abs(SML3_array[img_size[0] - 1 - i, :])
    SML1_array_new = SML1_array_new / 1000 / 0.1
    SML2_array_new = SML2_array_new / 1000 / 0.3
    SML3_array_new = SML3_array_new / 1000 / 0.6
    LonMin, LatMax, LonMax, LatMin = [Lon.min(), Lat.max(), Lon.max(), Lat.min()];
    # resolution
    N_Lat = len(Lat);
    N_Lon = len(Lon);
    Lon_Res = (LonMax - LonMin) / (float(N_Lon) - 1);
    Lat_Res = (LatMax - LatMin) / (float(N_Lat) - 1);
    driver = gdal.GetDriverByName('GTiff');
    #out_tif_name = outname1;
    #WD_names.append(out_tif_name)
    out_tif = driver.Create(outname1, N_Lon, N_Lat, 1, gdal.GDT_Float32);
    geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    out_tif.SetProjection(para_srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(SML1_array_new)
    out_tif.FlushCache()
    out_tif = None
    driver = gdal.GetDriverByName('GTiff');
    #out_tif_name = path_out + '/HMET_' + year + doy + '_windspeedh_T' + tempreal_sign + '.tif';
    #WD_names.append(out_tif_name)
    out_tif = driver.Create(outname2, N_Lon, N_Lat, 1, gdal.GDT_Float32);
    geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    out_tif.SetProjection(para_srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(SML2_array_new)
    out_tif.FlushCache()
    out_tif = None
    driver = gdal.GetDriverByName('GTiff');
    #out_tif_name = path_out + '/HMET_' + year + doy + '_windspeedh_T' + tempreal_sign + '.tif';
    #WD_names.append(out_tif_name)
    out_tif = driver.Create(outname3, N_Lon, N_Lat, 1, gdal.GDT_Float32);
    geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    out_tif.SetProjection(para_srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(SML3_array_new)
    out_tif.FlushCache()
    out_tif = None
    return [outname1, outname2, outname3]

def NoahLST2tif(filename, outpath):
    file = nc.Dataset(filename)
    loc_index = filename.find('.1600')
    datex = filename[loc_index-8:loc_index]
    year = datex[0:4]
    month = datex[4:6]
    day = datex[6:8]
    doy = date2doy(int(year), int(month), int(day))
    outname = outpath + year + str(doy).zfill(3) + '_LST.tif'
    file = nc.Dataset(filename)
    Lon = file.variables['lon'][:]
    Lat = file.variables['lat'][:]
    # coor = file.coordinate_system;
    # coor_num = int(coor[5:]);
    para_srs = osr.SpatialReference();
    para_srs.ImportFromEPSG(4326);
    # wkt = 'PROJCS["USA_Contiguous_Albers_Equal_Area_Conic",GEOGCS["GCS_North_American_1983",DATUM["D_North_American_1983",SPHEROID["GRS_1980",6378137,298.257222101]],PRIMEM["Greenwich",0],UNIT["Degree",0.017453292519943295]],PROJECTION["Albers"],PARAMETER["False_Easting",0],PARAMETER["False_Northing",0],PARAMETER["central_meridian",-96],PARAMETER["Standard_Parallel_1",29.5],PARAMETER["Standard_Parallel_2",45.5],PARAMETER["latitude_of_origin",23],UNIT["Meter",1]]'
    # para_srs.ImportFromWkt(wkt);
    para_N_Lat = len(Lat);
    para_N_Lon = len(Lon);
    para_LonMin, para_LatMax, para_LonMax, para_LatMin = [Lon.min(), Lat.max(), Lon.max(), Lat.min()];
    para_Lon_Res = (para_LonMax - para_LonMin) / (float(para_N_Lon) - 1);
    para_Lat_Res = (para_LatMax - para_LatMin) / (float(para_N_Lat) - 1);
    LST_array = np.asarray(file.variables['AVSFT'])[0]
    LST_array[np.where(LST_array == 1e+20)] = 0
    LST_array_new = LST_array - LST_array
    img_size = LST_array.shape
    for i in range(int(img_size[0])):
        LST_array_new[i, :] = abs(LST_array[img_size[0] - 1 - i, :])
    LonMin, LatMax, LonMax, LatMin = [Lon.min(), Lat.max(), Lon.max(), Lat.min()];
    # resolution
    N_Lat = len(Lat);
    N_Lon = len(Lon);
    Lon_Res = (LonMax - LonMin) / (float(N_Lon) - 1);
    Lat_Res = (LatMax - LatMin) / (float(N_Lat) - 1);
    driver = gdal.GetDriverByName('GTiff');
    #out_tif_name = outname1;
    #WD_names.append(out_tif_name)
    out_tif = driver.Create(outname, N_Lon, N_Lat, 1, gdal.GDT_Float32);
    geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    out_tif.SetProjection(para_srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(LST_array_new)
    out_tif.FlushCache()
    out_tif = None
    return outname

def NoahLST2tif_X1(filename, outpath):
    file = nc.Dataset(filename)
    loc_index = filename.find('_H.A')
    datex = filename[loc_index+4:loc_index+12]
    hour = filename[loc_index + 13:loc_index + 15]
    year = datex[0:4]
    month = datex[4:6]
    day = datex[6:8]
    doy = date2doy(int(year), int(month), int(day))
    outname = outpath + year + str(doy).zfill(3) + hour + '_LST.tif'
    file = nc.Dataset(filename)
    Lon = file.variables['lon_110'][:]
    Lat = file.variables['lat_110'][:]
    # coor = file.coordinate_system;
    # coor_num = int(coor[5:]);
    para_srs = osr.SpatialReference();
    para_srs.ImportFromEPSG(4326);
    # wkt = 'PROJCS["USA_Contiguous_Albers_Equal_Area_Conic",GEOGCS["GCS_North_American_1983",DATUM["D_North_American_1983",SPHEROID["GRS_1980",6378137,298.257222101]],PRIMEM["Greenwich",0],UNIT["Degree",0.017453292519943295]],PROJECTION["Albers"],PARAMETER["False_Easting",0],PARAMETER["False_Northing",0],PARAMETER["central_meridian",-96],PARAMETER["Standard_Parallel_1",29.5],PARAMETER["Standard_Parallel_2",45.5],PARAMETER["latitude_of_origin",23],UNIT["Meter",1]]'
    # para_srs.ImportFromWkt(wkt);
    para_N_Lat = len(Lat);
    para_N_Lon = len(Lon);
    para_LonMin, para_LatMax, para_LonMax, para_LatMin = [Lon.min(), Lat.max(), Lon.max(), Lat.min()];
    para_Lon_Res = (para_LonMax - para_LonMin) / (float(para_N_Lon) - 1);
    para_Lat_Res = (para_LatMax - para_LatMin) / (float(para_N_Lat) - 1);
    LST_array = np.asarray(file.variables['AVSFT_110_SFC'])
    LST_array[np.where(LST_array == 1e+20)] = 0
    LST_array_new = LST_array - LST_array
    img_size = LST_array.shape
    for i in range(int(img_size[0])):
        LST_array_new[i, :] = abs(LST_array[img_size[0] - 1 - i, :])
    LonMin, LatMax, LonMax, LatMin = [Lon.min(), Lat.max(), Lon.max(), Lat.min()];
    # resolution
    N_Lat = len(Lat);
    N_Lon = len(Lon);
    Lon_Res = (LonMax - LonMin) / (float(N_Lon) - 1);
    Lat_Res = (LatMax - LatMin) / (float(N_Lat) - 1);
    driver = gdal.GetDriverByName('GTiff');
    #out_tif_name = outname1;
    #WD_names.append(out_tif_name)
    out_tif = driver.Create(outname, N_Lon, N_Lat, 1, gdal.GDT_Float32);
    geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    out_tif.SetProjection(para_srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(LST_array_new)
    out_tif.FlushCache()
    out_tif = None
    return outname