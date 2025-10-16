import os
import re
import glob
import uuid
import calendar
import numpy as np
import netCDF4 as nc
from osgeo import gdal,osr,ogr
import rasterio as rio
#import earthpy as et
from rasterio.warp import calculate_default_transform, reproject, Resampling
import metpy.calc as mpcalc
from metpy.units import units
import calculator
import pandas as pd
import math
#from sklearn.cross_validation import train_test_split
from sklearn.preprocessing import StandardScaler
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestClassifier
from sklearn.ensemble import RandomForestRegressor
from sklearn import metrics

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

def img_reproject(inpath, outpath, dst_crs, dst_resolution):
    #dst_crs = new_crs # CRS for web meractor

    with rio.open(inpath) as src:
        transform, width, height = calculate_default_transform(
            #src.crs, dst_crs, src.width, src.height, resolution=dst_resolution)
            src.crs, dst_crs, src.width, src.height, resolution = dst_resolution, *src.bounds)
        #kwargs = src.meta.copy()
        kwargs = src.profile
        kwargs.update({
            'crs': dst_crs,
            'transform': transform,
            'width': width,
            'height': height,
            'nodata': 0
        })

        with rio.open(outpath, 'w', **kwargs) as dst:
            for i in range(1, src.count + 1):
                reproject(
                    source=rio.band(src, i),
                    destination=rio.band(dst, i),
                    src_transform=src.transform,
                    src_crs=src.crs,
                    dst_transform=transform,
                    dst_crs=dst_crs,
                    dst_nodata=0,
                    resampling=Resampling.nearest)
    return None

def getSRSPair(dataset):
    prosrs = osr.SpatialReference()
    prosrs.ImportFromWkt(dataset.GetProjection())
    geosrs = prosrs.CloneGeogCS()
    return prosrs, geosrs

def geo2lonlat(dataset, x, y):
    prosrs, geosrs = getSRSPair(dataset)
    ct = osr.CoordinateTransformation(prosrs, geosrs)
    coords = ct.TransformPoint(x, y)
    return coords[:2]

def lonlat2geo(dataset, lon, lat):
    prosrs, geosrs = getSRSPair(dataset)
    ct = osr.CoordinateTransformation(geosrs, prosrs)
    coords = ct.TransformPoint(lon, lat)
    return coords[:2]

def imagexy2geo(dataset, row, col):
    trans = dataset.GetGeoTransform()
    px = trans[0] + col * trans[1] + row * trans[2]
    py = trans[3] + col * trans[4] + row * trans[5]
    return px, py

def geo2imagexy(dataset, x, y):
    trans = dataset.GetGeoTransform()
    a = np.array([[trans[1], trans[2]], [trans[4], trans[5]]])
    b = np.array([x - trans[0], y - trans[3]])
    return np.linalg.solve(a, b)

def get_pixel_value(lon, lat, tif_name):
    #get the pixel value from tif file using lon and lat
    value = []
    with rio.open(tif_name) as src:
        for val in src.sample(zip(lon, lat)):
            value.append(val[0])
    return value

def Geos2CONUSAlbers(lon, lat):
    wkt = 'PROJCS["USA_Contiguous_Albers_Equal_Area_Conic",GEOGCS["GCS_North_American_1983",DATUM["D_North_American_1983",SPHEROID["GRS_1980",6378137,298.257222101]],PRIMEM["Greenwich",0],UNIT["Degree",0.017453292519943295]],PROJECTION["Albers"],PARAMETER["False_Easting",0],PARAMETER["False_Northing",0],PARAMETER["central_meridian",-96],PARAMETER["Standard_Parallel_1",29.5],PARAMETER["Standard_Parallel_2",45.5],PARAMETER["latitude_of_origin",23],UNIT["Meter",1]]'
    prosrs = osr.SpatialReference()
    geosrs = osr.SpatialReference()
    prosrs.ImportFromWkt(wkt)
    geosrs = prosrs.CloneGeogCS()
    ct = osr.CoordinateTransformation(geosrs, prosrs)
    lont = []
    latt = []
    for lonx, latx in zip(lon, lat):
        coordx = (ct.TransformPoint(lonx, latx))
        lont.append(coordx[0])
        latt.append(coordx[1])
    return lont, latt

def Geo2projection(lon, lat, EPSG_num):
    #wkt = 'PROJCS["USA_Contiguous_Albers_Equal_Area_Conic",GEOGCS["GCS_North_American_1983",DATUM["D_North_American_1983",SPHEROID["GRS_1980",6378137,298.257222101]],PRIMEM["Greenwich",0],UNIT["Degree",0.017453292519943295]],PROJECTION["Albers"],PARAMETER["False_Easting",0],PARAMETER["False_Northing",0],PARAMETER["central_meridian",-96],PARAMETER["Standard_Parallel_1",29.5],PARAMETER["Standard_Parallel_2",45.5],PARAMETER["latitude_of_origin",23],UNIT["Meter",1]]'
    prosrs = osr.SpatialReference()
    geosrs = osr.SpatialReference()
    prosrs.ImportFromEPSG(int(EPSG_num))
    #prosrs.ImportFromWkt(wkt)
    #geosrs = prosrs.CloneGeogCS()
    geosrs.ImportFromEPSG(4326)
    ct = osr.CoordinateTransformation(geosrs, prosrs)
    lont = []
    latt = []
    for lonx, latx in zip(lon, lat):
        coordx = (ct.TransformPoint(lonx, latx))
        lont.append(coordx[0])
        latt.append(coordx[1])
    return lont, latt

def get_pixel_value_tif(lon, lat, tif_name):
    #could be used for multiple pixel condition
    lont, latt = Geos2CONUSAlbers(lon, lat)
    value = []
        #coords = ct.TransformPoint(lon[0], lat[0])
    with rio.open(tif_name) as src:
        for val in src.sample(zip(lont, latt)):
            value.append(val[0])
    return np.array(value)

def find_all(a_str, sub):
    start = 0
    while True:
        start = a_str.find(sub, start)
        if start == -1: return
        yield start
        start += len(sub)

def get_pixel_value_tif_LT30(lon, lat, tif_name):
    #could be used for multiple pixel condition
    file  = gdal.Open(tif_name)
    value = []
        #coords = ct.TransformPoint(lon[0], lat[0])
    with rio.open(tif_name) as src:
        for val in src.sample(zip(lon, lat)):
            value.append(val)
    return np.array(value)

def get_pixel_value_nc(lon, lat, nc_name, para_name):
    #get the pixel value from nc file with given parameter name
    #get array for lon and lat
    file = nc.Dataset(nc_name, 'r')
    Lat = file.variables['south_north'][:]
    Lon = file.variables['west_east'][:]
    lons = np.repeat(Lon.data, len(Lat.data))
    lats = np.repeat(Lat.data, len(Lon.data))
    lons = lons.reshape(len(Lon.data), len(Lat.data))
    lons = np.transpose(lons)
    lats = lats.reshape(len(Lat.data), len(Lon.data))
    #trans lon lat to geolocation
    lont, latt = Geos2CONUSAlbers(lon, lat)
    value = []
    #get the array for the parameter
    array_exp = np.asarray(file.variables[para_name])[0]
    array_size = array_exp.shape
    for lonx, latx in zip(lont, latt):
        distance = np.sqrt((lons-lonx)**2 + (lats-latx)**2)
        locations = distance.argmin()
        i, j = np.unravel_index(locations, lons.shape)
        if len(array_size) == 2:
            value.append(array_exp[i,j])
        elif len(array_size) ==3:
            value.append(array_exp[:,i,j])
    return np.array(value)

def get_pixel_index_nc(lon, lat, nc_name):
    #get the pixel value from nc file with given parameter name
    #get array for lon and lat
    file = nc.Dataset(nc_name, 'r')
    Lat = file.variables['south_north'][:]
    Lon = file.variables['west_east'][:]
    lons = np.repeat(Lon.data, len(Lat.data))
    lats = np.repeat(Lat.data, len(Lon.data))
    lons = lons.reshape(len(Lon.data), len(Lat.data))
    lons = np.transpose(lons)
    lats = lats.reshape(len(Lat.data), len(Lon.data))
    #trans lon lat to geolocation
    lont, latt = Geos2CONUSAlbers(lon, lat)
    value = []
    #get the array for the parameter
    #array_exp = np.asarray(file.variables[rainrate_nwm])[0]
    #array_size = array_exp.shape
    lonx = lont[0]
    latx = latt[0]
    distance = np.sqrt((lons - lonx) ** 2 + (lats - latx) ** 2)
    locations = distance.argmin()
    i, j = np.unravel_index(locations, lons.shape)
    return i,j

def get_NOAH_LST_pixelvalue_nc(lon, lat, nc_name, para_name):
    #get the pixel value from nc file with given parameter name
    #get array for lon and lat
    file = nc.Dataset(nc_name, 'r')
    Lat = file.variables['lat'][:]
    Lon = file.variables['lon'][:]
    lons = np.repeat(Lon.data, len(Lat.data))
    lats = np.repeat(Lat.data, len(Lon.data))
    lons = lons.reshape(len(Lon.data), len(Lat.data))
    lons = np.transpose(lons)
    lats = lats.reshape(len(Lat.data), len(Lon.data))
    #trans lon lat to geolocation
    #lont, latt = Geos2CONUSAlbers(lon, lat)
    lont = lon
    latt = lat
    value = []
    #get the array for the parameter
    array_exp = np.asarray(file.variables[para_name])[0]
    array_size = array_exp.shape
    for lonx, latx in zip(lont, latt):
        distance = np.sqrt((lons-lonx)**2 + (lats-latx)**2)
        locations = distance.argmin()
        i, j = np.unravel_index(locations, lons.shape)
        if len(array_size) == 2:
            value.append(array_exp[i,j])
        elif len(array_size) ==3:
            value.append(array_exp[:,i,j])
    return np.array(value)

def get_pixel_value_mul(lon, lat, tif_name):
    #get the pixel value from tif file using lon and lat
    value = []
    with rio.open(tif_name) as src:
        for val in src.sample(zip(lon, lat)):
            value.append(val)
    return value

def repro2imgpro(inname, outname, expname):
    #@ inname: input file before reprojection
    #@ outname: output file after reprojection
    #@ expname: reference projection
    #@ tempname: temp file name for the reprojected file before clip
    #read projection parameters from the expname
    file = gdal.Open(expname, gdal.GA_ReadOnly)
    trans = file.GetGeoTransform()
    resolution = trans[1]
    proj = file.GetProjection()
    srs = osr.SpatialReference();
    srs.ImportFromWkt(proj);
    width = file.RasterXSize
    height = file.RasterYSize
    ulx = trans[0]
    lrx = ulx + trans[1] * (width - 1)
    lry = trans[3]
    uly = lry + trans[5] * (height - 1)
    bound = [ulx, uly, lrx, lry]

    gdal.Warp(outname,
              inname,
              dstSRS=srs,
              outputBounds=bound,
              xRes= resolution,
              yRes= resolution)

    # # read the repro file
    # file_repro = gdal.Open(tempname)
    # data_repro = file_repro.GetRasterBand(1)
    # array_repro = data_repro.ReadAsArray()
    # width_meterepro = file_repro.RasterXSize
    # height_meterepro = file_repro.RasterYSize
    #
    # # size nomolized mete data
    # array_metenomo = np.zeros((height, width))
    # array_metenomo[0: height_meterepro, 0: width_meterepro] = array_repro[0: height_meterepro, 0: width_meterepro]
    # array_metenomo[0: height_meterepro, width_meterepro: width] = array_metenomo[0: height_meterepro,
    #                                                               2 * width_meterepro - width: width_meterepro]
    # array_metenomo[height_meterepro: height, 0: width_meterepro] = array_metenomo[
    #                                                                2 * height_meterepro - height_meterepro: height,
    #                                                                0: width_meterepro]
    # array_metenomo[height_meterepro: height, height_meterepro: height] = array_metenomo[
    #                                                                      2 * height_meterepro - height_meterepro: height,
    #                                                                      2 * width_meterepro - width: width_meterepro]
    #
    # # write size nomolized file
    # driver = gdal.GetDriverByName('Gtiff')
    # outRaster = driver.Create(outname, width, height, 1, gdal.GDT_Float64)
    # outRaster.SetGeoTransform(trans)
    # outRaster.SetProjection(proj)
    # outRaster.GetRasterBand(1).WriteArray(array_metenomo)
    # file = None
    # outRaster = None

def readtiff(filename):
    # @ file name to read
    file = gdal.Open(filename, gdal.GA_ReadOnly)
    data = file.GetRasterBand(1)
    array = data.ReadAsArray()
    return array

def readtiff4(filename):
    # @ file name to read
    file = gdal.Open(filename, gdal.GA_ReadOnly)
    data = file.GetRasterBand(1)
    array1 = data.ReadAsArray()
    data = file.GetRasterBand(2)
    array2 = data.ReadAsArray()
    data = file.GetRasterBand(3)
    array3 = data.ReadAsArray()
    data = file.GetRasterBand(4)
    array4 = data.ReadAsArray()
    return array1, array2, array3, array4

def tiffile_sum(filenames, scale_factor=1):
    #filenames: the names list of the files for calculation
    filenames.sort()
    outname = filenames[0].replace('T00','sumD')
    print(outname)
    band_number = filenames.__len__()
    file_geo = gdal.Open(filenames[0], gdal.GA_ReadOnly)
    array0 = readtiff(filenames[0])
    size_array = array0.shape
    data_array = np.zeros([band_number, size_array[0], size_array[1]])
    out_array = array0 - array0
    file_index = 0
    for temp_name in filenames:
        temp_array = readtiff(temp_name)
        data_array[file_index,:,:] = temp_array
        file_index = file_index +1

    #calculate sum of every pixel
    for i in range(size_array[0]):
        for j in range(size_array[1]):
            out_array[i,j] = data_array[:,i,j].sum()
    out_array = out_array * scale_factor
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(outname, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float32)
    outRaster.SetGeoTransform(file_geo.GetGeoTransform())
    outRaster.SetProjection(file_geo.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(out_array)
    outRaster = None

    return outname

def tiffile_max(filenames, scale_factor=1):
    #filenames: the names list of the files for calculation
    filenames.sort()
    outname = filenames[0].replace('T00','maxD')
    band_number = filenames.__len__()
    file_geo = gdal.Open(filenames[0], gdal.GA_ReadOnly)
    array0 = readtiff(filenames[0])
    size_array = array0.shape
    data_array = np.zeros([band_number, size_array[0], size_array[1]])
    out_array = array0 - array0
    file_index = 0
    for temp_name in filenames:
        temp_array = readtiff(temp_name)
        data_array[file_index,:,:] = temp_array
        file_index = file_index +1

    #calculate sum of every pixel
    for i in range(size_array[0]):
        for j in range(size_array[1]):
            out_array[i,j] = data_array[:,i,j].max()
    out_array = out_array * scale_factor
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(outname, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float32)
    outRaster.SetGeoTransform(file_geo.GetGeoTransform())
    outRaster.SetProjection(file_geo.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(out_array)
    outRaster = None

    return outname

def tiffile_min(filenames, scale_factor=1):
    #filenames: the names list of the files for calculation
    filenames.sort()
    outname = filenames[0].replace('T00','minD')
    band_number = filenames.__len__()
    file_geo = gdal.Open(filenames[0], gdal.GA_ReadOnly)
    array0 = readtiff(filenames[0])
    size_array = array0.shape
    data_array = np.zeros([band_number, size_array[0], size_array[1]])
    out_array = array0 - array0
    file_index = 0
    for temp_name in filenames:
        temp_array = readtiff(temp_name)
        data_array[file_index,:,:] = temp_array
        file_index = file_index +1

    #calculate sum of every pixel
    for i in range(size_array[0]):
        for j in range(size_array[1]):
            out_array[i,j] = data_array[:,i,j].min()
    out_array = out_array * scale_factor
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(outname, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float32)
    outRaster.SetGeoTransform(file_geo.GetGeoTransform())
    proj=file_geo.GetProjection()
    outRaster.SetProjection(proj)
    outRaster.GetRasterBand(1).WriteArray(out_array)
    outRaster = None

    return outname

def tiffile_mean(filenames, scale_factor=1):
    #filenames: the names list of the files for calculation
    filenames.sort()
    outname = filenames[0].replace('T00','meanD')
    band_number = filenames.__len__()
    file_geo = gdal.Open(filenames[0], gdal.GA_ReadOnly)
    array0 = readtiff(filenames[0])
    size_array = array0.shape
    data_array = np.zeros([band_number, size_array[0], size_array[1]])
    out_array = array0 - array0
    file_index = 0
    for temp_name in filenames:
        temp_array = readtiff(temp_name)
        data_array[file_index,:,:] = temp_array
        file_index = file_index +1

    #calculate sum of every pixel
    for i in range(size_array[0]):
        for j in range(size_array[1]):
            out_array[i,j] = data_array[:,i,j].mean()
    out_array = out_array * scale_factor
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(outname, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float32)
    outRaster.SetGeoTransform(file_geo.GetGeoTransform())
    outRaster.SetProjection(file_geo.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(out_array)
    outRaster = None

    return outname

def img_gdd_related(in_path, out_path, year, doy):
    # read tmax and tmin files
    # @ inpath: inpath of the tmax and tmin files
    # @ output: output path
    # @ year: year (string)
    # @ doy: doy (string)
    # @ start-doy (int) start doy of growing season
    path_tmax = glob.glob(in_path + '*Tah_maxD*.tif')
    path_tmin = glob.glob(in_path + '*Tah_minD*.tif')
    #path_cdl = glob.glob(in_path + 'cdl*' + year + '*tif')

    file_geo = gdal.Open(path_tmax[0], gdal.GA_ReadOnly)
    array_tmax = readtiff(path_tmax[0])
    array_tmin = readtiff(path_tmin[0])
    #array_cdl = readtiff(cdl_name)
    img_size = array_tmax.shape
    array_gdd = array_tmax-array_tmax
    doy_n = int(doy)
    doyy = str(doy_n - 1).zfill(3)

    if doy == '001':
        # doy = 001, no need to read gdd of previous day, array of precious agdd is zero zrray
        # path of gdd001/agdd
        # array_preagdd array of aggd until previous day
        array_preagdd = array_tmax-array_tmax
    else:
        # path of gdd and agdd
        print(out_path + year + doyy + '*AGDD.tif')
        path_preagdd = glob.glob(out_path + year + doyy + '*AGDD.tif')
        file_preagdd = gdal.Open(path_preagdd[0], gdal.GA_ReadOnly)
        data_preagdd = file_preagdd.GetRasterBand(1)
        array_preagdd = data_preagdd.ReadAsArray()

    # array_agdd array of aggd until current day
    #array_agdd = array_preagdd + array_tmax-array_tmin

    # output file names
    out_agdd_name = out_path + year + doy + '_AGDD.tif'

    for i in range(img_size[0]):
        for j in range (img_size[1]):
            #calculate gdd
            if array_tmax[i,j] == 0:
                array_gdd[i,j] = 0
            else:
                array_gdd[i,j] = calculator.gdd(calculator.fah(array_tmax[i,j]), calculator.fah(array_tmin[i,j]))

    #array_gdd = array_gdd.astype(np.int16)
    # array_agdd array of aggd until current day
    array_agdd = array_preagdd + array_gdd
    array_agdd = array_agdd.astype(np.int16)

    # output the gdd
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(out_agdd_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Int16)
    outRaster.SetGeoTransform(file_geo.GetGeoTransform())
    outRaster.SetProjection(file_geo.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_agdd)
    outRaster = None

    #output the agdd file
    return out_agdd_name

def ULWradh_folder(in_path, out_path):
    #need albedo, emis, hourly temperature
    #name of the needed files
    Ta_names = glob.glob(in_path + '*_Tah_T23*')
    emis_name = glob.glob(in_path + '*_emis.tif')
    albedo_name = glob.glob(in_path + '*_albedo.tif')
    #geo file for projection and transformation
    if len(Ta_names) > 0 and len(emis_name) and len(albedo_name):
        file_geo = gdal.Open(emis_name[0], gdal.GA_ReadOnly)
        #files
        array_emis = readtiff(emis_name[0])
        array_albedo = readtiff(albedo_name[0])
        array_Ta = readtiff(Ta_names[0])
        #output file size
        size_RS = array_albedo.shape
        size_met = array_Ta.shape
        size_out = min(size_met, size_RS)
        array_albedo = array_albedo[0:size_out[0] - 1, 0:size_out[1] - 1]
        array_emis = array_emis[0:size_out[0] - 1, 0:size_out[1] - 1]
        #output file
        array_ULWradh = array_albedo - array_albedo
        out_names = []
        #calculate the upward longwave radiation
        for ta_file in Ta_names:
            ULWrad_name = ta_file.replace('_Tah_', '_ULWradh_')
            out_names.append(ULWrad_name)
            array_Ta = readtiff(ta_file)
            array_Ta = array_Ta[0:size_out[0]-1, 0:size_out[1]-1]
            array_ULWradh = calculator.Ls(array_emis, array_Ta)
            driver = gdal.GetDriverByName('Gtiff')
            outRaster = driver.Create(ULWrad_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
            outRaster.SetGeoTransform(file_geo.GetGeoTransform())
            outRaster.SetProjection(file_geo.GetProjection())
            outRaster.GetRasterBand(1).WriteArray(array_ULWradh)
            outRaster = None
    return 0

def mete_related_folder(in_path, out_path, year, doy):
    # @in_path: path of the 'use' folder
    # @out_path: path of the 'path' folder
    # @year
    # @doy
    #read names of hourly Ta and RH in the folder
    Ta_names_hourly = glob.glob(in_path + '*_Tah_*.tif')
    #DSWrad_names_hourly = glob.glob(in_path + '*_DSWrad_*.tif')
    RH_names_hourly = glob.glob(in_path + '*_Relahmdyh_*.tif')
    Ta_names_hourly.sort()
    RH_names_hourly.sort()
    length = Ta_names_hourly.__len__()

    file_geo = gdal.Open(RH_names_hourly[0], gdal.GA_ReadOnly)
    #output file names
    wvp_names=[]
    swvp_names=[]
    sswvp_names=[]
    psy_names=[]
    vpd_names=[]

    for file_number in range(0, length):
        #read Ta
        Ta_array = readtiff(Ta_names_hourly[file_number])
        RH_array = readtiff(RH_names_hourly[file_number])

        #img_size = array_ta.shape
        array_swvp = Ta_array - Ta_array
        array_sswvp = Ta_array - Ta_array
        array_wvp = Ta_array - Ta_array
        array_psy = Ta_array - Ta_array
        array_vpd = Ta_array - Ta_array

        img_size = array_vpd.shape
        #output filenames
        wvp_name = Ta_names_hourly[file_number].replace('_Tah_', '_wvp_')
        swvp_name = Ta_names_hourly[file_number].replace('_Tah_', '_swvp_')
        sswvp_name = Ta_names_hourly[file_number].replace('_Tah_', '_sswvp_')
        psy_name = Ta_names_hourly[file_number].replace('_Tah_', '_psy_')
        vpd_name = Ta_names_hourly[file_number].replace('_Tah_', '_vpd_')

        for i in range(img_size[0]):
            for j in range(img_size[1]):
                if Ta_array[i,j] == 0:
                    continue
                else:
                    array_swvp[i, j] = calculator.swvp(Ta_array[i, j])
                    array_sswvp[i, j] = calculator.sswvp(Ta_array[i, j])
                    array_wvp[i, j] = calculator.wvp(array_swvp[i, j], RH_array[i, j])
                    array_psy[i, j] = calculator.psy_cons(Ta_array[i, j])
                    array_vpd[i, j] = array_swvp[i, j] - array_wvp[i, j]

        #write water vapor pressure file
        driver = gdal.GetDriverByName('Gtiff')
        outRaster = driver.Create(wvp_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
        outRaster.SetGeoTransform(file_geo.GetGeoTransform())
        outRaster.SetProjection(file_geo.GetProjection())
        outRaster.GetRasterBand(1).WriteArray(array_wvp)
        outRaster = None
        wvp_names.append(wvp_name)

        # write saturated water vapor pressure file
        driver = gdal.GetDriverByName('Gtiff')
        outRaster = driver.Create(swvp_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
        outRaster.SetGeoTransform(file_geo.GetGeoTransform())
        outRaster.SetProjection(file_geo.GetProjection())
        outRaster.GetRasterBand(1).WriteArray(array_swvp)
        outRaster = None
        swvp_names.append(swvp_name)

        # write water vapor pressure file
        driver = gdal.GetDriverByName('Gtiff')
        outRaster = driver.Create(sswvp_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
        outRaster.SetGeoTransform(file_geo.GetGeoTransform())
        outRaster.SetProjection(file_geo.GetProjection())
        outRaster.GetRasterBand(1).WriteArray(array_sswvp)
        outRaster = None
        sswvp_names.append(sswvp_name)

        # write psy constant file
        driver = gdal.GetDriverByName('Gtiff')
        outRaster = driver.Create(psy_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
        outRaster.SetGeoTransform(file_geo.GetGeoTransform())
        outRaster.SetProjection(file_geo.GetProjection())
        outRaster.GetRasterBand(1).WriteArray(array_psy)
        outRaster = None
        psy_names.append(psy_name)

        # write longwave_veg file
        driver = gdal.GetDriverByName('Gtiff')
        outRaster = driver.Create(vpd_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
        outRaster.SetGeoTransform(file_geo.GetGeoTransform())
        outRaster.SetProjection(file_geo.GetProjection())
        outRaster.GetRasterBand(1).WriteArray(array_vpd)
        outRaster = None
        vpd_names.append(vpd_name)

    return [wvp_names, swvp_names, sswvp_names, vpd_names, psy_names]

def mete_related_folder_LE(in_path, out_path, year, doy):
    # @in_path: path of the 'use' folder
    # @out_path: path of the 'path' folder
    # @year
    # @doy
    #read names of hourly Ta and RH in the folder
    Ta_names_hourly = glob.glob(in_path + '*_Tah_T23*.tif')
    #DSWrad_names_hourly = glob.glob(in_path + '*_DSWrad_*.tif')
    RH_names_hourly = glob.glob(in_path + '*_Relahmdyh_T23*.tif')
    Ta_names_hourly.sort()
    RH_names_hourly.sort()
    length = Ta_names_hourly.__len__()

    file_geo = gdal.Open(RH_names_hourly[0], gdal.GA_ReadOnly)
    #output file names
    wvp_names=[]
    swvp_names=[]
    sswvp_names=[]
    psy_names=[]
    vpd_names=[]

    for file_number in range(0, length):
        #read Ta
        Ta_array = readtiff(Ta_names_hourly[file_number])
        RH_array = readtiff(RH_names_hourly[file_number])

        #img_size = array_ta.shape
        array_swvp = Ta_array - Ta_array
        array_sswvp = Ta_array - Ta_array
        array_wvp = Ta_array - Ta_array
        array_psy = Ta_array - Ta_array
        array_vpd = Ta_array - Ta_array

        img_size = array_vpd.shape
        #output filenames
        wvp_name = Ta_names_hourly[file_number].replace('_Tah_', '_wvp_')
        swvp_name = Ta_names_hourly[file_number].replace('_Tah_', '_swvp_')
        sswvp_name = Ta_names_hourly[file_number].replace('_Tah_', '_sswvp_')
        psy_name = Ta_names_hourly[file_number].replace('_Tah_', '_psy_')
        vpd_name = Ta_names_hourly[file_number].replace('_Tah_', '_vpd_')

        for i in range(img_size[0]):
            for j in range(img_size[1]):
                if Ta_array[i,j] == 0:
                    continue
                else:
                    array_swvp[i, j] = calculator.swvp(Ta_array[i, j])
                    array_sswvp[i, j] = calculator.sswvp(Ta_array[i, j])
                    array_wvp[i, j] = calculator.wvp(array_swvp[i, j], RH_array[i, j])
                    array_psy[i, j] = calculator.psy_cons(Ta_array[i, j])
                    array_vpd[i, j] = array_swvp[i, j] - array_wvp[i, j]

        #write water vapor pressure file
        driver = gdal.GetDriverByName('Gtiff')
        outRaster = driver.Create(wvp_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
        outRaster.SetGeoTransform(file_geo.GetGeoTransform())
        outRaster.SetProjection(file_geo.GetProjection())
        outRaster.GetRasterBand(1).WriteArray(array_wvp)
        outRaster = None
        wvp_names.append(wvp_name)

        # write saturated water vapor pressure file
        driver = gdal.GetDriverByName('Gtiff')
        outRaster = driver.Create(swvp_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
        outRaster.SetGeoTransform(file_geo.GetGeoTransform())
        outRaster.SetProjection(file_geo.GetProjection())
        outRaster.GetRasterBand(1).WriteArray(array_swvp)
        outRaster = None
        swvp_names.append(swvp_name)

        # write water vapor pressure file
        driver = gdal.GetDriverByName('Gtiff')
        outRaster = driver.Create(sswvp_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
        outRaster.SetGeoTransform(file_geo.GetGeoTransform())
        outRaster.SetProjection(file_geo.GetProjection())
        outRaster.GetRasterBand(1).WriteArray(array_sswvp)
        outRaster = None
        sswvp_names.append(sswvp_name)

        # write psy constant file
        driver = gdal.GetDriverByName('Gtiff')
        outRaster = driver.Create(psy_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
        outRaster.SetGeoTransform(file_geo.GetGeoTransform())
        outRaster.SetProjection(file_geo.GetProjection())
        outRaster.GetRasterBand(1).WriteArray(array_psy)
        outRaster = None
        psy_names.append(psy_name)

        # write longwave_veg file
        driver = gdal.GetDriverByName('Gtiff')
        outRaster = driver.Create(vpd_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
        outRaster.SetGeoTransform(file_geo.GetGeoTransform())
        outRaster.SetProjection(file_geo.GetProjection())
        outRaster.GetRasterBand(1).WriteArray(array_vpd)
        outRaster = None
        vpd_names.append(vpd_name)

    return [wvp_names, swvp_names, sswvp_names, vpd_names, psy_names]

def RS_related_folder(in_path, out_path, year, doy):
    # @in_path: path of the 'use' folder
    # @out_path: path of the 'path' folder
    # @year
    # @doy
    # input file names
    path_LAI = glob.glob(in_path + 'MODIS_' + year + doy + '*LAI*.tif')
    path_LSTday = glob.glob(in_path + 'MODIS_' + year + doy + '*LSTday*.tif')
    path_emis31 = glob.glob(in_path + 'MODIS_' + year + doy + '*emis31*.tif')
    path_emis32 = glob.glob(in_path + 'MODIS_' + year + doy + '*emis32*.tif')
    path_SRb1 = glob.glob(in_path + 'MODIS_' + year + doy + '_SRb1*.tif')
    path_SRb2 = glob.glob(in_path + 'MODIS_' + year + doy + '_SRb2*.tif')
    path_SRb3 = glob.glob(in_path + 'MODIS_' + year + doy + '_SRb3*.tif')
    path_SRb4 = glob.glob(in_path + 'MODIS_' + year + doy + '_SRb4*.tif')
    path_SRb5 = glob.glob(in_path + 'MODIS_' + year + doy + '_SRb5*.tif')
    path_SRb6 = glob.glob(in_path + 'MODIS_' + year + doy + '_SRb6*.tif')
    path_SRb7 = glob.glob(in_path + 'MODIS_' + year + doy + '_SRb7*.tif')
    # output filename
    albedo_out_name = out_path + year + doy + "_albedo.tif"
    NDVI_out_name = out_path + year + doy + "_NDVI.tif"
    LAI_out_name = out_path + year + doy + "_LAI.tif"
    fv_out_name = out_path + year + doy + "_fv.tif"
    LST_out_name = out_path + year + doy + "_LSTday.tif"
    emis_out_name = out_path + year + doy + "_emis.tif"
    # open files
    geo_name = '/home/phao/Watersmart_2020/use/geofile.tif'
    file_geo = gdal.Open(geo_name, gdal.GA_ReadOnly)
    array_tmp = readtiff(geo_name)
    # array from data
    if len(path_LAI):
        array_LAI = readtiff(path_LAI[0])*0.1
        array_LAI[np.where(array_LAI == 25.5)] = 0
    elif len(path_LAI) == 0:
        array_LAI = array_tmp - array_tmp
    if len(path_LSTday):
        array_LSTday = readtiff(path_LSTday[0])*0.02
        #array_emis31 = readtiff(path_emis31[0])*0.002
        array_emis32 = readtiff(path_emis32[0])*0.002 + 0.49
        array_emis = array_emis32 * 0.74 + 0.26
        array_emis[np.where(array_LSTday == 0)] = 0
    elif len(path_LSTday) == 0:
        array_LSTday = array_tmp - array_tmp
        array_emis = array_tmp - array_tmp
    if len(path_SRb1):
        array_SRb1 = readtiff(path_SRb1[0])*0.0001
        array_SRb2 = readtiff(path_SRb2[0])*0.0001
        array_SRb3 = readtiff(path_SRb3[0])*0.0001
        array_SRb4 = readtiff(path_SRb4[0])*0.0001
        array_SRb5 = readtiff(path_SRb5[0])*0.0001
        array_SRb6 = readtiff(path_SRb6[0])*0.0001
        array_SRb7 = readtiff(path_SRb7[0])*0.0001
        img_size = array_SRb1.shape
        array_albedo = array_SRb7 - array_SRb7
        array_NDVI = array_SRb7 - array_SRb7
        array_fv = array_SRb7 - array_SRb7
        for i in range(img_size[0]):
            for j in range(img_size[1]):
                # bad value of SR 0 or -1
                if array_SRb1[i,j] == 0 or array_SRb1[i,j] == -1:
                    array_albedo[i, j] = 0
                    array_NDVI[i, j] = 0
                    array_fv[i, j] = 0
                    continue
                if array_SRb1[i, j] > 1:
                    array_SRb1[i, j] = 0
                if array_SRb2[i, j] > 1:
                    array_SRb2[i, j] = 0
                if array_SRb3[i, j] > 1:
                    array_SRb3[i, j] = 0
                if array_SRb4[i, j] > 1:
                    array_SRb4[i, j] = 0
                if array_SRb5[i, j] > 1:
                    array_SRb5[i, j] = 0
                if array_SRb6[i, j] > 1:
                    array_SRb6[i, j] = 0
                if array_SRb7[i, j] > 1:
                    array_SRb7[i, j] = 0
                    array_albedo[i,j] = calculator.albedo_MODIS(array_SRb1[i,j], array_SRb2[i,j], array_SRb3[i,j], array_SRb4[i,j], array_SRb5[i,j], array_SRb6[i,j], array_SRb7[i,j])
                array_NDVI[i,j] = calculator.NDVI(array_SRb1[i, j], array_SRb2[i, j])
                array_fv[i,j] = calculator.ndvi_fv(array_NDVI[i, j])
        #array elements equal to 0
        array_albedo[np.isinf(array_albedo)] = 0
        array_NDVI[np.isinf(array_NDVI)] = 0
        array_fv[np.isinf(array_fv)] = 0
    elif len(path_SRb1)==0:
        array_albedo = array_tmp - array_tmp
        array_NDVI = array_tmp - array_tmp
        array_fv = array_tmp - array_tmp
    # output albedo
    if 'array_albedo' in dir():
        driver = gdal.GetDriverByName('Gtiff')
        outRaster = driver.Create(albedo_out_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
        outRaster.SetGeoTransform(file_geo.GetGeoTransform())
        outRaster.SetProjection(file_geo.GetProjection())
        outRaster.GetRasterBand(1).WriteArray(array_albedo)
        outRaster = None
    # output NDVI
    if 'array_NDVI' in dir():
        driver = gdal.GetDriverByName('Gtiff')
        outRaster = driver.Create(NDVI_out_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
        outRaster.SetGeoTransform(file_geo.GetGeoTransform())
        outRaster.SetProjection(file_geo.GetProjection())
        outRaster.GetRasterBand(1).WriteArray(array_NDVI)
        outRaster = None
    # output LAI
    if 'array_LAI' in dir():
        driver = gdal.GetDriverByName('Gtiff')
        outRaster = driver.Create(LAI_out_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
        outRaster.SetGeoTransform(file_geo.GetGeoTransform())
        outRaster.SetProjection(file_geo.GetProjection())
        outRaster.GetRasterBand(1).WriteArray(array_LAI)
        outRaster = None
    # output fv
    if 'array_fv' in dir():
        driver = gdal.GetDriverByName('Gtiff')
        outRaster = driver.Create(fv_out_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
        outRaster.SetGeoTransform(file_geo.GetGeoTransform())
        outRaster.SetProjection(file_geo.GetProjection())
        outRaster.GetRasterBand(1).WriteArray(array_fv)
        outRaster = None
    # output emis
    if 'array_emis' in dir():
        driver = gdal.GetDriverByName('Gtiff')
        outRaster = driver.Create(emis_out_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
        outRaster.SetGeoTransform(file_geo.GetGeoTransform())
        outRaster.SetProjection(file_geo.GetProjection())
        outRaster.GetRasterBand(1).WriteArray(array_emis)
        outRaster = None
    # output LSTday
    if 'array_LSTday' in dir():
        driver = gdal.GetDriverByName('Gtiff')
        outRaster = driver.Create(LST_out_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
        outRaster.SetGeoTransform(file_geo.GetGeoTransform())
        outRaster.SetProjection(file_geo.GetProjection())
        outRaster.GetRasterBand(1).WriteArray(array_LSTday)
        outRaster = None
    return 0

def RS_related_para_folder(use_doy_path, record_path, year, yearp, doy, doyp, para):
    file_tmp_path = glob.glob(use_doy_path + '*' + para + '*')
    file_recordp_path = glob.glob(record_path + yearp + doyp + '_' + para + '_fill.tif')
    file_recordc_name = record_path + year + doy + '_' + para + '_fill.tif'
    if len(file_tmp_path) > 0 and len(file_recordp_path) > 0:
        file_geo = gdal.Open(file_recordp_path[0], gdal.GA_ReadOnly)
        array_tmp = readtiff(file_tmp_path[0])
        array_doyp = readtiff(file_recordp_path[0])
        img_size = array_doyp.shape
        array_doyp1 = array_doyp[0:img_size[0], 0:img_size[1]]
        array_doyp1[np.where(array_doyp1 == 0)] = array_tmp[np.where(array_doyp1 == 0)]
        array_out = array_doyp1.astype(np.float32)
        # output albedo
        driver = gdal.GetDriverByName('Gtiff')
        outRaster = driver.Create(file_recordc_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
        outRaster.SetGeoTransform(file_geo.GetGeoTransform())
        outRaster.SetProjection(file_geo.GetProjection())
        outRaster.GetRasterBand(1).WriteArray(array_doyp1)
        outRaster = None
    return 0

def RS_related_LE_folder(in_path, out_path, year, doy):
    # @in_path: path of the 'use' folder
    # @out_path: path of the 'path' folder
    # @year
    # @doy
    # input file names
    path_LAI = glob.glob(in_path + '*' + year + doy + '*LAI*.tif')
    #path_LSTday = glob.glob(in_path + '*' + year + doy + '*LSTday*.tif')
    path_emis31 = glob.glob(in_path + '*' + year + doy + '*emis31*.tif')
    #path_emis32 = glob.glob(in_path + '*' + year + doy + '*emis32*.tif')
    path_SRb1 = glob.glob(in_path + '*' + year + doy + '_SRb1*.tif')
    path_SRb2 = glob.glob(in_path + '*' + year + doy + '_SRb2*.tif')
    path_SRb3 = glob.glob(in_path + '*' + year + doy + '_SRb3*.tif')
    path_SRb4 = glob.glob(in_path + '*' + year + doy + '_SRb4*.tif')
    path_SRb5 = glob.glob(in_path + '*' + year + doy + '_SRb5*.tif')
    path_SRb6 = glob.glob(in_path + '*' + year + doy + '_SRb6*.tif')
    path_SRb7 = glob.glob(in_path + '*' + year + doy + '_SRb7*.tif')

    # open files
    file_geo = gdal.Open(path_SRb1[0], gdal.GA_ReadOnly)

    # array from data
    array_LAI = readtiff(path_LAI[0])*0.1
    #array_LSTday = readtiff(path_LSTday[0])*0.02
    #array_emis31 = readtiff(path_emis31[0])*0.002
    #array_emis32 = readtiff(path_emis32[0])*0.002 + 0.49
    array_SRb1 = readtiff(path_SRb1[0])*0.0001
    array_SRb2 = readtiff(path_SRb2[0])*0.0001
    array_SRb3 = readtiff(path_SRb3[0])*0.0001
    array_SRb4 = readtiff(path_SRb4[0])*0.0001
    array_SRb5 = readtiff(path_SRb5[0])*0.0001
    array_SRb6 = readtiff(path_SRb6[0])*0.0001
    array_SRb7 = readtiff(path_SRb7[0])*0.0001
    #array_emis = array_emis32 * 0.74 + 0.26

    # output filename
    albedo_out_name = out_path + year + doy + "_albedo.tif"
    NDVI_out_name = out_path + year + doy + "_NDVI.tif"
    LAI_out_name = out_path + year + doy + "_LAI.tif"
    fv_out_name = out_path + year + doy + "_fv.tif"
    #LST_out_name = out_path + year + doy + "_LSTday.tif"
    #emis_out_name = out_path + year + doy + "_emis.tif"
    #albedo_soil_out_name = out_path + year + doy + "_albedo_soil.tif"
    #emis_soil_out_name = out_path + year + doy + "_emis_soil.tif"

    # array for out parameters albedo
    img_size = array_SRb7.shape

    array_albedo = array_SRb7 - array_SRb7
    array_NDVI = array_SRb7 - array_SRb7
    array_fv = array_SRb7 - array_SRb7
    #array_albedo_soil = array_SRb7 - array_SRb7
    #array_emis_soil = array_SRb7 - array_SRb7

    for i in range(img_size[0]):
        for j in range(img_size[1]):
            # bad value of SR 0 or -1
            if array_SRb1[i,j] == 0 or array_SRb1[i,j] == -1:
                continue
            if array_SRb1[i, j] > 1:
                array_SRb1[i, j] = 0
            if array_SRb2[i, j] > 1:
                array_SRb2[i, j] = 0
            if array_SRb3[i, j] > 1:
                array_SRb3[i, j] = 0
            if array_SRb4[i, j] > 1:
                array_SRb4[i, j] = 0
            if array_SRb5[i, j] > 1:
                array_SRb5[i, j] = 0
            if array_SRb6[i, j] > 1:
                array_SRb6[i, j] = 0
            if array_SRb7[i, j] > 1:
                array_SRb7[i, j] = 0

            array_albedo[i,j] = calculator.albedo_MODIS(array_SRb1[i,j], array_SRb2[i,j], array_SRb3[i,j], array_SRb4[i,j], array_SRb5[i,j], array_SRb6[i,j], array_SRb7[i,j])
            array_NDVI[i,j] = calculator.NDVI(array_SRb1[i, j], array_SRb2[i, j])
            array_fv[i,j] = calculator.ndvi_fv(array_NDVI[i, j])
            #array_albedo_soil[i,j] = calculator.albedo_soil(array_albedo[i, j], array_fv[i, j])
            #array_emis_soil[i, j] = calculator.emis_soil(array_emis_ave[i, j], array_fv[i, j])

    array_albedo[np.isinf(array_albedo)] = 0
    array_NDVI[np.isinf(array_NDVI)] = 0
    array_fv[np.isinf(array_fv)] = 0

    # output albedo
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(albedo_out_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
    outRaster.SetGeoTransform(file_geo.GetGeoTransform())
    outRaster.SetProjection(file_geo.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_albedo)
    outRaster = None

    # output NDVI
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(NDVI_out_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
    outRaster.SetGeoTransform(file_geo.GetGeoTransform())
    outRaster.SetProjection(file_geo.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_NDVI)
    outRaster = None

    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(LAI_out_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
    outRaster.SetGeoTransform(file_geo.GetGeoTransform())
    outRaster.SetProjection(file_geo.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_LAI)
    outRaster = None

    # output fv
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(fv_out_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
    outRaster.SetGeoTransform(file_geo.GetGeoTransform())
    outRaster.SetProjection(file_geo.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_fv)
    outRaster = None

    '''
    # output emis
    #driver = gdal.GetDriverByName('Gtiff')
    #outRaster = driver.Create(emis_out_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
    outRaster.SetGeoTransform(file_geo.GetGeoTransform())
    outRaster.SetProjection(file_geo.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_emis)
    outRaster = None

    # output LSTday
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(LST_out_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
    outRaster.SetGeoTransform(file_geo.GetGeoTransform())
    outRaster.SetProjection(file_geo.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_LSTday)
    outRaster = None
    
    # output albedo soil
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(albedo_soil_out_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
    outRaster.SetGeoTransform(file_geo.GetGeoTransform())
    outRaster.SetProjection(file_geo.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_albedo_soil)
    outRaster = None

    # output filenames
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(emis_soil_out_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
    outRaster.SetGeoTransform(file_geo.GetGeoTransform())
    outRaster.SetProjection(file_geo.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_emis_soil)
    outRaster = None
    return None
    '''
    return 0

def combine_RS_mete(use_path, para_path, year, doy):
    # @in_path: path of the 'use' folder
    # @out_path: path of the 'path' folder
    # @year
    # @doy
    # input file names
    path_ta = glob.glob(use_path + '*' + year + doy + '*Tah*.tif')
    path_Rg = glob.glob(use_path + '*' + year + doy + '*DSWradh*.tif')
    path_Lsky = glob.glob(use_path + '*' + year + doy + '*DLWradh*.tif')
    path_windspeed = glob.glob(use_path + '*' + year + doy + '*windspeed*.tif')
    path_vpd = glob.glob(use_path + '*' + year + doy + '*vpd*.tif')
    path_LSTday = glob.glob(use_path + '*' + year + doy + '*LSTday*.tif')
    path_LAI = glob.glob(use_path + '*' + year + doy + '*LAI*.tif')
    path_cdl = glob.glob(use_path + 'cdl*' + year + '*.tif')

    path_emis_soil = glob.glob(para_path + year + doy + '*emis_soil.tif')
    path_albedo_soil = glob.glob(para_path + year + doy + '*albedo_soil.tif')
    path_veghgt = glob.glob(para_path + year + doy + '*vege_hgt.tif')
    #path_Lsky = glob.glob(para_path + year + doy + '*Lsky.tif')
    path_Lv = glob.glob(para_path + year + doy + '*Lv.tif')
    path_fv = glob.glob(para_path + year + doy + '*fv.tif')
    path_psy = glob.glob(para_path + '*' + year + doy + '*psy_cons*.tif')
    path_sswvp = glob.glob(para_path + '*' + year + doy + '*SSWVP*.tif')

    # open files for geoinformantion
    file_geo = gdal.Open(path_ta[0], gdal.GA_ReadOnly)

    # array from data
    array_ta = readtiff(path_ta[0])
    array_Rg = readtiff(path_Rg[0])
    array_LSTday = readtiff(path_LSTday[0]) * 0.02
    array_windspeed = readtiff(path_windspeed[0])
    array_vpd = readtiff(path_vpd[0])
    array_psy = readtiff(path_psy[0])
    array_sswvp = readtiff(path_sswvp[0])
    array_LAI = readtiff(path_LAI[0]) * 0.1
    array_emis_soil = readtiff(path_emis_soil[0])
    array_albedo_soil = readtiff(path_albedo_soil[0])
    array_Lsky = readtiff(path_Lsky[0])
    array_veghgt = readtiff(path_veghgt[0])
    array_Lv = readtiff(path_Lv[0])
    array_fv = readtiff(path_fv[0])
    array_cdl = readtiff(path_cdl[0])
    # array for out parameters albedo
    img_size = array_ta.shape
    img_size_lst = array_LSTday.shape
    img_size = (img_size[0], img_size_lst[1])

    # output array
    array_Ts_out = array_ta - array_ta
    array_Ls = array_ta - array_ta
    array_Rns = array_ta - array_ta
    array_Rnv = array_ta - array_ta
    array_Gs = array_ta - array_ta

    array_Tsd = array_ta - array_ta
    array_Tvd = array_ta - array_ta
    array_Tsw = array_ta - array_ta
    array_Tvw = array_ta - array_ta

    array_LEv = array_ta - array_ta
    array_LEs = array_ta - array_ta
    array_LEall = array_ta - array_ta

    # output filename
    Ts_out_name = para_path + year + doy + '_Ts.tif'
    Ls_out_name = para_path + year + doy + '_Ls.tif'
    Rns_out_name = para_path + year + doy + '_Rns.tif'
    Rnv_out_name = para_path + year + doy + '_Rnv.tif'
    Gs_out_name = para_path + year + doy + '_Gs.tif'
    Tsd_out_name = para_path + year + doy + '_Tsd.tif'
    Tvd_out_name = para_path + year + doy + '_Tvd.tif'
    Tsw_out_name = para_path + year + doy + '_Tsw.tif'
    Tvw_out_name = para_path + year + doy + '_Tvw.tif'
    LEV_out_name = para_path + year + doy + '_LEv.tif'
    LEs_out_name = para_path + year + doy + '_LEs.tif'
    LE_out_name = para_path + year + doy + '_LEa.tif'

    for i in range(img_size[0]):
        for j in range(img_size[1]):
            if array_LSTday[i, j] == 0 or array_cdl[i, j] == 0:
                continue
            if array_LSTday[i,j] < array_ta[i,j]:
                array_LSTday[i,j] = array_ta[i, j] + 0.01
            array_Ts_out[i, j] = calculator.TS_trans(array_LSTday[i ,j], array_ta[i, j], array_fv[i, j])
            #array_Ls[i, j] = calculator.Ls(array_emis_soil[i, j], array_Ts_out[i, j])
            array_Ls[i, j] = calculator.Ls(array_emis_soil[i, j], array_Ts_out[i, j])
            array_Rns[i, j] = calculator.Rns(array_albedo_soil[i, j], array_Rg[i, j], array_LAI[i, j], array_Lsky[i, j], array_Lv[i, j], array_Ls[i, j])
            array_Rnv[i, j] = calculator.Rnv(array_Rg[i, j], array_LAI[i, j], array_Lsky[i, j], array_Lv[i, j], array_Ls[i, j])
            array_Gs[i, j] = calculator.G_soil(array_Rns[i, j])

            # resistence
            r_vw = 100 / array_LAI[i, j]
            r_vd = 2000

            # initial status
            PSIm = 0
            PSIh = 0
            r_as0 = calculator.r_as(array_windspeed[i, j], PSIm, PSIh)
            r_av0 = calculator.r_av(array_veghgt[i, j], array_windspeed[i, j], PSIm, PSIh)

            Tsd0, Tsw0, Tvd0, Tvw0, LEs0, LEv0, LEall0 = calculator.LE_cal(array_fv[i, j], array_LSTday[i, j], array_Rns[i, j], array_Rnv[i, j],
                                                                                 array_Gs[i, j], array_ta[i, j], array_vpd[i, j], array_psy[i, j], array_sswvp[i, j], r_as0, r_av0, r_vd, r_vw)

            #iterate for stable resistence
            while True:
                H = calculator.Sens_HE(array_LSTday[i, j], array_ta[i, j], r_av0, array_LAI[i, j])
                ux = calculator.friction_velocity(array_windspeed[i, j], array_veghgt[i, j], PSIm)
                L = calculator.L_cons(array_ta[i, j], ux, H)
                PSIm, PSIh = calculator.PSI(array_veghgt[i,j], L)
                r_as = calculator.r_as(array_windspeed[i, j], PSIm, PSIh)
                r_av = calculator.r_av(array_veghgt[i, j], array_windspeed[i, j], PSIm, PSIh)
                if abs(r_av/r_av0) > 3:
                    r_av= r_av0
                    r_as = r_as0
                if abs(r_av0 - r_av) >= 1:
                    r_as0 = r_as
                    r_av0 = r_av
                else:
                    break

            Tsdx, Tswx, Tvdx, Tvwx, LEsx, LEvx, LEallx = calculator.LE_cal(array_fv[i, j], array_LSTday[i, j], array_Rns[i, j], array_Rnv[i, j],
                                                                                 array_Gs[i, j], array_ta[i, j], array_vpd[i, j], array_psy[i, j], array_sswvp[i, j], r_as, r_av, r_vd, r_vw)

            if LEall0 <= LEallx:
                array_Tsd[i, j] = Tsd0
                array_Tsw[i, j] = Tsw0
                array_Tvd[i, j] = Tvd0
                array_Tvw[i, j] = Tvw0
                array_LEs[i, j] = LEs0
                array_LEv[i, j] = LEv0
                array_LEall[i, j] = LEall0
            else:
                array_Tsd[i, j] = Tsdx
                array_Tsw[i, j] = Tswx
                array_Tvd[i, j] = Tvdx
                array_Tvw[i, j] = Tvwx
                array_LEs[i, j] = LEsx
                array_LEv[i, j] = LEvx
                array_LEall[i, j] = LEallx

            # # temperature at four end
            # array_Tsd[i, j] = calculator.Tsd(r_as, array_Rns[i, j], array_Gs[i, j], array_ta[i, j])
            # array_Tvd[i, j] = calculator.Tvd(r_av, r_vd, array_Rnv[i, j], array_vpd[i, j], array_ta[i,j], array_psy[i, j], array_sswvp[i, j])
            # array_Tsw[i, j] = calculator.Tsw(r_as, array_Rns[i, j], array_Gs[i, j], array_vpd[i, j], array_ta[i, j], array_psy[i, j], array_sswvp[i, j])
            # array_Tvw[i, j] = calculator.Tvw(r_av, r_vw, array_Rnv[i, j], array_vpd[i, j], array_ta[i, j], array_psy[i, j], array_sswvp[i, j])
            #
            # # calculate the edge of vegetation water stressed
            # Tx = pow(pow(array_Tsd[i, j], 4) * (1 - array_fv[i, j]) + pow(array_Tvw[i, j], 4) * array_fv[i, j], 1/4)
            # if array_LSTday [i, j] <= Tx :
            #     Tv = array_Tvw[i, j]
            #     Ts = calculator.TS_trans(array_LSTday[i, j], Tv, array_fv[i, j])
            #
            #     scale_v = 1
            #     Rnn_v = array_sswvp[i, j] * array_Rnv[i,j]
            #     vpdn_v = 1.21 * 1004 * array_vpd[i, j] / r_av
            #     slo_v = array_sswvp[i, j] + array_psy[i, j] * (1 + r_vw / r_av)
            #     array_LEv[i, j] = calculator.end_mem_LE(scale_v, Rnn_v, vpdn_v, slo_v)
            #
            #     scale_v = (array_Tsd[i, j] - Ts) / (array_Tsd[i, j] - array_Tsw[i, j])
            #     Rnn_v = array_sswvp[i, j] * (array_Rns[i,j] - array_Gs[i, j])
            #     vpdn_v = 1.21 * 1004 * array_vpd[i, j] / r_as
            #     slo_v = array_sswvp[i, j] + array_psy[i, j]
            #     array_LEs[i, j] = calculator.end_mem_LE(scale_v, Rnn_v, vpdn_v, slo_v)
            # else:
            #     Ts = array_Tsd[i, j]
            #     Tv = calculator.TS_intrans(array_LSTday[i, j], Ts, array_fv[i, j])
            #
            #     scale_v = (array_Tvd[i, j] - Tv) / (array_Tvd[i, j] - array_Tvw[i, j])
            #     Rnn_v = array_sswvp[i, j] * array_Rnv[i, j]
            #     vpdn_v = 1.21 * 1004 * array_vpd[i, j] / r_av
            #     slo_v = array_sswvp[i, j] + array_psy[i, j] * (1 + r_vw / r_av)
            #     array_LEv[i, j] = calculator.end_mem_LE(abs(scale_v), Rnn_v, vpdn_v, slo_v)
            #     array_LEs[i, j] = 0
    array_LEall = array_LEv + array_LEs

    # output albedo
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(Ts_out_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
    outRaster.SetGeoTransform(file_geo.GetGeoTransform())
    outRaster.SetProjection(file_geo.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_Ts_out)
    outRaster = None

    # output albedo
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(Ls_out_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
    outRaster.SetGeoTransform(file_geo.GetGeoTransform())
    outRaster.SetProjection(file_geo.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_Ls)
    outRaster = None

    # output albedo
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(Rns_out_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
    outRaster.SetGeoTransform(file_geo.GetGeoTransform())
    outRaster.SetProjection(file_geo.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_Rns)
    outRaster = None

    # output albedo
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(Rnv_out_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
    outRaster.SetGeoTransform(file_geo.GetGeoTransform())
    outRaster.SetProjection(file_geo.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_Rnv)
    outRaster = None

    # output albedo
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(Gs_out_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
    outRaster.SetGeoTransform(file_geo.GetGeoTransform())
    outRaster.SetProjection(file_geo.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_Gs)
    outRaster = None

    # output albedo
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(Tsd_out_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
    outRaster.SetGeoTransform(file_geo.GetGeoTransform())
    outRaster.SetProjection(file_geo.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_Tsd)
    outRaster = None

    # output albedo
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(Tvd_out_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
    outRaster.SetGeoTransform(file_geo.GetGeoTransform())
    outRaster.SetProjection(file_geo.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_Tvd)
    outRaster = None

    # output albedo
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(Tsw_out_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
    outRaster.SetGeoTransform(file_geo.GetGeoTransform())
    outRaster.SetProjection(file_geo.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_Tsw)
    outRaster = None

    # output albedo
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(Tvw_out_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
    outRaster.SetGeoTransform(file_geo.GetGeoTransform())
    outRaster.SetProjection(file_geo.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_Tvw)
    outRaster = None

    # output albedo
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(LEV_out_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
    outRaster.SetGeoTransform(file_geo.GetGeoTransform())
    outRaster.SetProjection(file_geo.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_LEv)
    outRaster = None

    # output albedo
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(LEs_out_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
    outRaster.SetGeoTransform(file_geo.GetGeoTransform())
    outRaster.SetProjection(file_geo.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_LEs)
    outRaster = None

    # output albedo
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(LE_out_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
    outRaster.SetGeoTransform(file_geo.GetGeoTransform())
    outRaster.SetProjection(file_geo.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_LEall)
    outRaster = None

    return None;

def profile_process_veghgt(path):
    path_files = glob.glob(path+'*.csv')
    for file in path_files:
        loc = file.find('.csv')
        name = file[loc-6: loc]
        outname = path + 'vegh_' + name + '.csv'

        pwd = os.getcwd()
        os.chdir(os.path.dirname(file))
        trainData = pd.read_csv(os.path.basename(file))
        os.chdir(pwd)
        data = trainData.iloc[0:200, 0:33]

        array_tmax = data.tmax.values
        array_tmin = data.tmin.values
        array_cdl = data.CDL.values

        array_gdd = array_tmax - array_tmax
        array_agdd = array_tmax - array_tmax
        array_vegh = array_tmax - array_tmax

        profile_size = array_tmin.shape

        for i in range(profile_size[0]):
            array_gdd[i] = calculator.gdd(calculator.fah(array_tmax[i]), calculator.fah(array_tmin[i]))
            if i == 0:
                array_agdd[i] = array_gdd[i]
            else:
                array_agdd[i] = array_agdd[i-1] + array_gdd[i]

            array_vegh[i] = calculator.vegetation_height(array_agdd[i], array_cdl[i])

        data_out = pd.DataFrame({'veghgt': array_vegh, 'GDD': array_gdd, 'AGDD': array_agdd})
        #write data to hard drive
        data_out.to_csv(outname, index=False, sep=',')
    return 0

def profile_process_cloud_free(path):
    path_files = glob.glob(path+'*.csv')
    start_doy = 101
    for file in path_files:
        #print (file)

        loc = file.find('.csv')
        name = file[loc-8: loc]
        outname = path + 'para_' + name + '.csv'

        pwd = os.getcwd()
        os.chdir(os.path.dirname(file))
        trainData = pd.read_csv(os.path.basename(file))
        os.chdir(pwd)
        data = trainData.iloc[0:3000, 0:36]
        #cdl_data = trainData.iloc[0:1, 29:30]

        #cdl, crop type
        cdl = data.CDL.values

        # read array from data
        array_DSWrad = data.DSWrad.values
        array_DLWrad = data.DLWrad.values
        array_ULWrad = data.ULWrad.values
        array_Pres = data.Pres.values
        array_rh = data.rh.values
        array_windspeed = data.windspeed.values
        array_Ta = data.Ta.values
        array_Tamax = data.Ta_max.values
        array_Tamin = data.Ta_min.values
        array_LAI = data.LAI.values
        array_NDVI = data.NDVI.values
        array_albedo = data.albedo.values
        array_emis = data.emis.values
        array_fv = data.emis.values
        array_LST = data.LST.values

        # shape of the array
        profile_size = array_Ta.shape

        # output parameters using only remote sensing data
        array_agdd = array_Ta - array_Ta
        array_veghgt = array_Ta - array_Ta
        array_albedo_soil = array_Ta - array_Ta
        array_emis_soil = array_Ta - array_Ta
        array_wvp = array_Ta - array_Ta
        array_swvp = array_Ta - array_Ta
        array_sswvp = array_Ta - array_Ta
        array_vpd = array_Ta - array_Ta
        array_emis_air = array_Ta - array_Ta
        # array_Lsky = array_ta - array_ta
        array_psy = array_Ta - array_Ta
        array_Lv = array_Ta - array_Ta
        array_Ts_out = array_Ta - array_Ta
        array_Ls = array_Ta - array_Ta
        array_Rns = array_Ta - array_Ta
        array_Rnv = array_Ta - array_Ta
        array_Gs = array_Ta - array_Ta
        array_rvw = array_Ta - array_Ta
        array_rvd = array_Ta - array_Ta

        array_ras = array_Ta - array_Ta
        array_rav = array_Ta - array_Ta
        array_Tsd = array_Ta - array_Ta
        array_Tvd = array_Ta - array_Ta
        array_Tsw = array_Ta - array_Ta
        array_Tvw = array_Ta - array_Ta
        array_PLEv = array_Ta - array_Ta
        array_PLEs = array_Ta - array_Ta
        array_LEv = array_Ta - array_Ta
        array_LEs = array_Ta - array_Ta
        array_LEall = array_Ta - array_Ta

        array_ras0 = array_Ta - array_Ta
        array_rav0 = array_Ta - array_Ta
        array_Tsd0 = array_Ta - array_Ta
        array_Tvd0 = array_Ta - array_Ta
        array_Tsw0 = array_Ta - array_Ta
        array_Tvw0 = array_Ta - array_Ta
        array_PLEv0 = array_Ta - array_Ta
        array_PLEs0 = array_Ta - array_Ta
        array_LEv0 = array_Ta - array_Ta
        array_LEs0 = array_Ta - array_Ta
        array_LEall0 = array_Ta - array_Ta

        array_rasx = array_Ta - array_Ta
        array_ravx = array_Ta - array_Ta
        array_Tsdx = array_Ta - array_Ta
        array_Tvdx = array_Ta - array_Ta
        array_Tswx = array_Ta - array_Ta
        array_Tvwx = array_Ta - array_Ta
        array_PLEvx = array_Ta - array_Ta
        array_PLEsx = array_Ta - array_Ta
        array_LEvx = array_Ta - array_Ta
        array_LEsx = array_Ta - array_Ta
        array_LEallx = array_Ta - array_Ta

        for i in range(profile_size[0]):
            # bad value of SR 0 or -1
            gdd = calculator.gdd(calculator.fah(array_Tamax[i]), calculator.fah(array_Tamin[i]))
            if i == 0 :
                array_agdd[i] = calculator.agdd(0, gdd)
            else:
                array_agdd[i] = calculator.agdd(array_agdd[i-1], gdd)

            if array_Ta[i] == 0:
                continue
            elif array_LST[i] == 0 or cdl[i] == 0:
                continue
            elif array_LST[i] < array_Ta[i]:
                    array_LST[i] = array_Ta[i] + 0.01

            # calculate vegetation height
            array_veghgt[i] = calculator.vegetation_height(array_agdd[i], cdl[i])

            # mete parameter calculation
            array_swvp[i] = calculator.swvp(array_Ta[i])
            array_sswvp[i] = calculator.sswvp(array_Ta[i])
            array_wvp[i] = calculator.wvp(array_swvp[i], array_rh[i])
            array_vpd[i] = array_swvp[i] - array_wvp[i]
            array_emis_air[i] = calculator.emis_air(array_Ta[i], array_wvp[i])
            # array_Lsky[i, j] = calculator.Lsky(array_ta[i, j], array_emis_air[i, j])
            array_psy[i] = calculator.psy_cons(array_Ta[i])
            array_Lv[i] = calculator.Lv(array_Ta[i])

            # calculate albedo, NDVI fv and emis_soil
            array_albedo_soil[i] = calculator.albedo_soil(array_albedo[i], array_fv[i])
            array_emis_soil[i] = calculator.emis_soil(array_emis[i], array_fv[i])

            array_Ts_out[i] = calculator.TS_trans(array_LST[i], array_Ta[i], array_fv[i])
            # array_Ls[i, j] = calculator.Ls(array_emis_soil[i, j], array_Ts_out[i, j])
            array_Ls[i] = calculator.Ls(array_emis_soil[i], array_Ts_out[i])
            array_Rns[i] = calculator.Rns(array_albedo_soil[i], array_DSWrad[i], array_LAI[i],
                                             array_DLWrad[i], array_Lv[i], array_Ls[i])
            array_Rnv[i] = calculator.Rnv(array_DSWrad[i], array_LAI[i], array_DLWrad[i], array_Lv[i],
                                             array_Ls[i])
            array_Gs[i] = calculator.G_soil(array_Rns[i])

            # resistence
            r_vw = 100 / array_LAI[i]
            r_vd = 2000

            array_rvw[i] = r_vw
            array_rvd[i] = r_vd

            # initial status
            PSIm = 0
            PSIh = 0
            r_as0 = calculator.r_as(array_windspeed[i], PSIm, PSIh)
            r_av0 = calculator.r_av(array_veghgt[i], array_windspeed[i], PSIm, PSIh)

            Tsd0, Tsw0, Tvd0, Tvw0, PLEs0, PLEv0, LEs0, LEv0, LEall0 = calculator.LE_cal(array_fv[i], array_LST[i],
                                                                           array_Rns[i], array_Rnv[i],
                                                                           array_Gs[i], array_Ta[i],
                                                                           array_vpd[i], array_psy[i],
                                                                           array_sswvp[i], r_as0, r_av0, r_vd, r_vw)

                # iterate for stable resistence
            while True:
                H = calculator.Sens_HE(array_LST[i], array_Ta[i], r_av0, array_LAI[i])
                ux = calculator.friction_velocity(array_windspeed[i], array_veghgt[i], PSIm)
                L = calculator.L_cons(array_Ta[i], ux, H)
                PSIm, PSIh = calculator.PSI(array_veghgt[i], L)
                r_as = calculator.r_as(array_windspeed[i], PSIm, PSIh)
                r_av = calculator.r_av(array_veghgt[i], array_windspeed[i], PSIm, PSIh)
                if abs(r_av / r_av0) > 3:
                    r_av = r_av0
                    r_as = r_as0
                if abs(r_av0 - r_av) >= 1:
                    r_as0 = r_as
                    r_av0 = r_av
                else:
                    break

            Tsdx, Tswx, Tvdx, Tvwx, PLEsx, PLEvx, LEsx, LEvx, LEallx = calculator.LE_cal(array_fv[i], array_LST[i],
                                                                           array_Rns[i], array_Rnv[i],
                                                                           array_Gs[i], array_Ta[i],
                                                                           array_vpd[i], array_psy[i],
                                                                           array_sswvp[i], r_as, r_av, r_vd, r_vw)

            if LEall0 <= LEallx:
                array_Tsd[i] = Tsd0
                array_Tsw[i] = Tsw0
                array_Tvd[i] = Tvd0
                array_Tvw[i] = Tvw0
                array_ras[i] = r_as0
                array_rav[i] = r_av0
                array_PLEs[i] = PLEs0
                array_PLEv[i] = PLEv0
                array_LEs[i] = LEs0
                array_LEv[i] = LEv0
                array_LEall[i] = LEall0
            else:
                array_Tsd[i] = Tsdx
                array_Tsw[i] = Tswx
                array_Tvd[i] = Tvdx
                array_Tvw[i] = Tvwx
                array_ras[i] = r_as
                array_rav[i] = r_av
                array_PLEs[i] = PLEsx
                array_PLEv[i] = PLEvx
                array_LEs[i] = LEsx
                array_LEv[i] = LEvx
                array_LEall[i] = LEallx

            array_Tsd0[i] = Tsd0
            array_Tsw0[i] = Tsw0
            array_Tvd0[i] = Tvd0
            array_Tvw0[i] = Tvw0
            array_ras0[i] = r_as0
            array_rav0[i] = r_av0
            array_PLEs0[i] = PLEs0
            array_PLEv0[i] = PLEv0
            array_LEs0[i] = LEs0
            array_LEv0[i] = LEv0
            array_LEall0[i] = LEall0

            array_Tsdx[i] = Tsdx
            array_Tswx[i] = Tswx
            array_Tvdx[i] = Tvdx
            array_Tvwx[i] = Tvwx
            array_rasx[i] = r_as
            array_ravx[i] = r_av
            array_PLEsx[i] = PLEsx
            array_PLEvx[i] = PLEvx
            array_LEsx[i] = LEsx
            array_LEvx[i] = LEvx
            array_LEallx[i] = LEallx

        # merge the arrays to a dataframe
        data_out = pd.DataFrame({'AGDD': array_agdd, 'veghgt': array_veghgt, 'albedo_soil': array_albedo_soil, 'emis_air': array_emis_air, 'emis_soil': array_emis_soil,
                                 'wvp': array_wvp, 'swvp': array_swvp, 'sswvp': array_sswvp, 'psy_cons': array_psy, 'Lv': array_Lv,
                                 'Ls': array_Ls, 'Gs': array_Gs, 'Rns': array_Rns, 'Rnv': array_Rnv, 'r_vw': array_rvw, 'r_vd': array_rvd, 'Ts_out': array_Ts_out,
                                 'Tsd0': array_Tsd0, 'Tvd0': array_Tvd0, 'Tsw0': array_Tsw0, 'Tvw0':array_Tvw0, 'r_as0': array_ras0, 'r_av0': array_rav0, 'PLEs0': array_PLEs0, 'PLEv0': array_PLEv0, 'LEv0': array_LEv0, 'LEs0': array_LEs0, 'LEall0': array_LEall0,
                                 'Tsdx': array_Tsdx, 'Tvdx': array_Tvdx, 'Tswx': array_Tswx, 'Tvwx':array_Tvwx, 'r_asx': array_rasx, 'r_avx': array_ravx, 'PLEsx': array_PLEsx, 'PLEvx': array_PLEvx, 'LEvx': array_LEvx, 'LEsx': array_LEsx, 'LEallx': array_LEallx,
                                 'Tsd': array_Tsd, 'Tvd': array_Tvd, 'Tsw': array_Tsw, 'Tvw':array_Tvw, 'LEv': array_LEv, 'LEs': array_LEs, 'LEall': array_LEall})
        #write data to hard drive
        data_out.to_csv(outname, index=False, sep=',')
    return 0

def profile_process_cloud(path):
    path_files = glob.glob(path+'use*.csv')
    start_doy = 91
    for file in path_files:
        # print (file)

        loc = file.find('.csv')
        name = file[loc - 6: loc]
        outname = path + 'para_cloud_' + name + '.csv'

        pwd = os.getcwd()
        os.chdir(os.path.dirname(file))
        trainData = pd.read_csv(os.path.basename(file))
        os.chdir(pwd)
        data = trainData.iloc[0:200, 0:29]
        cdl_data = trainData.iloc[0:1, 29:30]

        # cdl, crop type
        cdl = cdl_data.CDL.values

        # read array from data
        array_ta = data.Tah.values
        array_rhmax = data.rmax.values
        array_rhmin = data.rmin.values
        array_rhave = (array_rhmax + array_rhmin) / 2

        # get the data for each parameter
        array_agdd = data.AGDD.values
        SRb1 = data.SRb1.values
        SRb2 = data.SRb2.values
        SRb3 = data.SRb3.values
        SRb4 = data.SRb4.values
        SRb5 = data.SRb5.values
        SRb6 = data.SRb6.values
        SRb7 = data.SRb7.values
        LAI = data.LAI.values
        LSTday = data.LSTday.values
        emis32 = data.emis_32.values

        array_Rg = data.Dswardh.values
        array_windspeed = data.windspeed.values
        array_vpd = data.vpd.values
        array_Lsky = data.Dlwardh.values

        # apply scaler
        array_LAI = LAI * 0.1
        array_LSTday = LSTday * 0.02
        # array_emis31 = readtiff(path_emis31[0])*0.002
        array_emis32 = emis32 * 0.002 + 0.49
        array_SRb1 = SRb1 * 0.0001
        array_SRb2 = SRb2 * 0.0001
        array_SRb3 = SRb3 * 0.0001
        array_SRb4 = SRb4 * 0.0001
        array_SRb5 = SRb5 * 0.0001
        array_SRb6 = SRb6 * 0.0001
        array_SRb7 = SRb7 * 0.0001
        array_emis_ave = array_emis32

        # array for out parameters albedo
        profile_size = array_SRb7.shape

        # output parameters using only remote sensing data
        array_veghgt = array_SRb7 - array_SRb7
        array_albedo = array_SRb7 - array_SRb7
        array_NDVI = array_SRb7 - array_SRb7
        array_fv = array_SRb7 - array_SRb7
        array_albedo_soil = array_SRb7 - array_SRb7
        array_emis_soil = array_SRb7 - array_SRb7
        array_wvp = array_SRb7 - array_SRb7
        array_swvp = array_SRb7 - array_SRb7
        array_sswvp = array_SRb7 - array_SRb7
        array_windspeed2 = array_SRb7 - array_SRb7
        array_emis_air = array_SRb7 - array_SRb7
        # array_Lsky = array_ta - array_ta
        array_psy = array_SRb7 - array_SRb7
        array_Lv = array_SRb7 - array_SRb7
        array_Ts_out = array_SRb7 - array_SRb7
        array_Ls = array_SRb7 - array_SRb7
        array_Rns = array_SRb7 - array_SRb7
        array_Rnv = array_SRb7 - array_SRb7
        array_Rn_short = array_SRb7 - array_SRb7
        array_Rn_long = array_SRb7 - array_SRb7
        array_Rn_cloud = array_SRb7 - array_SRb7
        array_Gs = array_SRb7 - array_SRb7
        array_rvw = array_SRb7 - array_SRb7
        array_rvd = array_SRb7 - array_SRb7

        array_ras = array_SRb7 - array_SRb7
        array_rav = array_SRb7 - array_SRb7
        array_ra_cloud = array_SRb7 - array_SRb7
        array_rs_cloud = array_SRb7 - array_SRb7
        array_Tsd = array_SRb7 - array_SRb7
        array_Tvd = array_SRb7 - array_SRb7
        array_Tsw = array_SRb7 - array_SRb7
        array_Tvw = array_SRb7 - array_SRb7
        array_PLEv = array_SRb7 - array_SRb7
        array_PLEs = array_SRb7 - array_SRb7
        array_LEv = array_SRb7 - array_SRb7
        array_LEs = array_SRb7 - array_SRb7
        array_LEall = array_SRb7 - array_SRb7
        array_ET_cloud = array_SRb7 - array_SRb7

        array_ras0 = array_SRb7 - array_SRb7
        array_rav0 = array_SRb7 - array_SRb7
        array_Tsd0 = array_SRb7 - array_SRb7
        array_Tvd0 = array_SRb7 - array_SRb7
        array_Tsw0 = array_SRb7 - array_SRb7
        array_Tvw0 = array_SRb7 - array_SRb7
        array_PLEv0 = array_SRb7 - array_SRb7
        array_PLEs0 = array_SRb7 - array_SRb7
        array_LEv0 = array_SRb7 - array_SRb7
        array_LEs0 = array_SRb7 - array_SRb7
        array_LEall0 = array_SRb7 - array_SRb7

        array_rasx = array_SRb7 - array_SRb7
        array_ravx = array_SRb7 - array_SRb7
        array_Tsdx = array_SRb7 - array_SRb7
        array_Tvdx = array_SRb7 - array_SRb7
        array_Tswx = array_SRb7 - array_SRb7
        array_Tvwx = array_SRb7 - array_SRb7
        array_PLEvx = array_SRb7 - array_SRb7
        array_PLEsx = array_SRb7 - array_SRb7
        array_LEvx = array_SRb7 - array_SRb7
        array_LEsx = array_SRb7 - array_SRb7
        array_LEallx = array_SRb7 - array_SRb7
        cloud_free_date = 0
        for i in range(profile_size[0]):
            if array_ta[i] == 0:
                continue
            elif cdl[0] == 0:
                continue
            elif array_SRb1[i] == 0 or array_SRb1[i] == -1:
                continue

            if array_LSTday[i] != 0 :
                cloud_free_date = i

            if array_SRb1[i] > 1:
                array_SRb1[i] = 0
            if array_SRb2[i] > 1:
                array_SRb2[i] = 0
            if array_SRb3[i] > 1:
                array_SRb3[i] = 0
            if array_SRb4[i] > 1:
                array_SRb4[i] = 0
            if array_SRb5[i] > 1:
                array_SRb5[i] = 0
            if array_SRb6[i] > 1:
                array_SRb6[i] = 0
            if array_SRb7[i] > 1:
                array_SRb7[i] = 0

            array_veghgt[i] = calculator.vegetation_height(array_agdd[i], cdl[0])

            # mete parameter calculation
            array_swvp[i] = calculator.swvp(array_ta[i])
            array_sswvp[i] = calculator.sswvp(array_ta[i])
            array_wvp[i] = calculator.wvp(array_swvp[i], array_rhave[i])
            array_emis_air[i] = calculator.emis_air(array_ta[i], array_wvp[i])
            array_psy[i] = calculator.psy_cons(array_ta[i])
            array_Lv[i] = calculator.Lv(array_ta[i])
            #NDVI albedo divided for cloud/cloud_free conditions
            #print(array_LSTday[i])
            if array_LSTday[i] != 0:
                array_albedo[i] = calculator.albedo_MODIS(array_SRb1[i], array_SRb2[i], array_SRb3[i],
                                                array_SRb4[i], array_SRb5[i], array_SRb6[i],
                                                array_SRb7[i])
                array_NDVI[i] = calculator.NDVI(array_SRb1[i], array_SRb2[i])
                array_fv[i] = calculator.ndvi_fv(array_NDVI[i])
            else:
                array_albedo[i] = array_albedo[cloud_free_date]
                array_NDVI[i] = array_NDVI[cloud_free_date]
                array_fv[i] = array_fv[cloud_free_date]
                array_Rn_short[i], array_Rn_long[i], array_Rn_cloud [i], array_Gs[i] = calculator.R_net_radiation_cloud(array_albedo[i], array_Rg[i], array_fv[i])
                array_ra_cloud[i], array_rs_cloud[i] = calculator.resis_cloud(array_veghgt[i], array_windspeed[i])
                array_ET_cloud[i] = calculator.ET_cloud(array_Rn_cloud[i], array_Gs[i], array_sswvp[i], array_swvp[i], array_wvp[i], array_psy[i], array_ta[i], array_windspeed2[i])
                array_LEall[i] = calculator.LE_cloud(array_Rn_cloud[i], array_Gs[i], array_sswvp[i], array_vpd[i], array_psy[i], array_rs_cloud[i], array_ra_cloud[i])

        data_out = pd.DataFrame(
                {'veghgt': array_veghgt, 'wvp': array_wvp, 'swvp': array_swvp, 'sswvp': array_sswvp, 'psy_cons': array_psy, 'Lv': array_Lv,
                 'Rn_cloud': array_Rn_cloud, 'Gs': array_Gs, 'Rn_short': array_Rn_short, 'Rn_long': array_Rn_long,
                 'ra_cloud': array_ra_cloud, 'rs_cloud': array_rs_cloud, 'LE_cloud': array_ET_cloud, 'LE_cloud': array_LEall})
        # write data to hard drive
        data_out.to_csv(outname, index=False, sep=',')
    return 0

def LE_calulating_all(use_path, para_path, valid_path, year, doy, doyp, start_doy = 101):
    # @ use _path: path of the use folder
    # @ para_path: path of the para folder
    doy_n = int(doy)
    LE_out_name = para_path + year + doy + '_LEcom.tif'
    out_AGDD_name = valid_path + year + doy + '_AGDD.tif'

    path_cdl = glob.glob(valid_path + 'cdl*' + year + '*.tif')
    array_cdl = readtiff(path_cdl[0])
    if doyp == '001':
        array_valid_NDVI = array_cdl - array_cdl
        array_valid_albedo = array_cdl - array_cdl
        array_valid_emis = array_cdl - array_cdl
        array_valid_LAI = array_cdl - array_cdl
        array_valid_fv = array_cdl - array_cdl
        array_AGDD_pre = array_cdl - array_cdl
    else:
        path_valid_NDVI = valid_path + 'NDVI_valid.tif'
        path_valid_albedo = valid_path + 'albedo_valid.tif'
        path_valid_emis = valid_path + 'emis_valid.tif'
        path_valid_LAI = valid_path + 'LAI_valid.tif'
        path_valid_fv = valid_path + 'fv_valid.tif'
        path_AGDD_pre = valid_path + year + doyp + '_AGDD.tif'

        #read the files of the three validation files
        array_valid_NDVI = readtiff(path_valid_NDVI)
        array_valid_albedo = readtiff(path_valid_albedo)
        array_valid_emis = readtiff(path_valid_emis)
        array_valid_LAI = readtiff(path_valid_LAI)
        array_valid_fv = readtiff(path_valid_fv)
        array_AGDD_pre = readtiff(path_AGDD_pre)


    #name of the remote sensing and meteorological data for the temporal ET calculation
    path_albedo = use_path + year + doy + '_albedo.tif'
    path_NDVI = use_path + year + doy + '_NDVI.tif'
    path_fv = use_path + year + doy + '_fv.tif'
    path_LST = use_path + year + doy + '_LSTday.tif'
    path_emis = use_path + year + doy + '_emis.tif'
    path_LAI = use_path + year + doy + '_LAI.tif'

    path_Tah = glob.glob(use_path + '*_Tah_T23_*')
    path_DSWradh = glob.glob(use_path + '*_DSWradh_T23_*')
    path_DLWradh = glob.glob(use_path + '*_DLWradh_T23_*')
    path_ULWradh = glob.glob(use_path + '*_ULWradh_T23_*')
    path_Presh = glob.glob(use_path + '*_Presh_T23_*')
    path_psyh = glob.glob(use_path + '*_psy_T23_*')
    path_RHh = glob.glob(use_path + '*_psy_T23_*')
    path_wvph = glob.glob(use_path + '*_wvp_T23_*')
    path_swvph = glob.glob(use_path + '*_swvp_T23_*')
    path_sswvph = glob.glob(use_path + '*_sswvp_T23_*')
    path_WDh = glob.glob(use_path + '*_windspeedh_T23_*')
    path_vpdh = glob.glob(use_path + '*_vpd_T23_*')
    path_tmax = glob.glob(use_path + '*' + year + doy + '*_Tah_maxD_*.tif')
    path_tmin = glob.glob(use_path + '*' + year + doy + '*_Tah_minD_*.tif')

    file_geo = gdal.Open(path_Tah[0], gdal.GA_ReadOnly)
    #arrays
    array_NDVI = readtiff(path_NDVI)
    array_Tah = readtiff(path_Tah[0])

    rs_shape = array_NDVI.shape
    met_shape = array_Tah.shape
    out_shape = min(rs_shape, met_shape)
    array_NDVI = array_NDVI[0:out_shape[0], 0:out_shape[1]]
    array_Tah = array_Tah[0:out_shape[0], 0:out_shape[1]]
    array_valid_NDVI = array_valid_NDVI[0:out_shape[0], 0:out_shape[1]]
    array_valid_albedo = array_valid_albedo[0:out_shape[0], 0:out_shape[1]]
    array_valid_emis = array_valid_emis[0:out_shape[0], 0:out_shape[1]]
    array_valid_LAI = array_valid_LAI[0:out_shape[0], 0:out_shape[1]]
    array_valid_fv = array_valid_fv[0:out_shape[0], 0:out_shape[1]]
    array_cdl = array_cdl[0:out_shape[0], 0:out_shape[1]]

    array_fv = readtiff(path_fv)
    array_fv = array_fv[0:out_shape[0], 0:out_shape[1]]
    array_LST = readtiff(path_LST)
    array_LST = array_LST[0:out_shape[0], 0:out_shape[1]]
    array_emis = readtiff(path_emis)
    array_emis = array_emis[0:out_shape[0], 0:out_shape[1]]
    array_LAI = readtiff(path_LAI)
    array_LAI = array_LAI[0:out_shape[0], 0:out_shape[1]]
    array_albedo = readtiff(path_albedo)
    array_albedo = array_albedo[0:out_shape[0], 0:out_shape[1]]

    array_DSWradh = readtiff(path_DSWradh[0])
    array_DSWradh = array_DSWradh[0:out_shape[0], 0:out_shape[1]]
    array_DLWradh = readtiff(path_DLWradh[0])
    array_DLWradh = array_DLWradh[0:out_shape[0], 0:out_shape[1]]
    array_ULWradh = readtiff(path_ULWradh[0])
    array_ULWradh = array_ULWradh[0:out_shape[0], 0:out_shape[1]]
    array_Presh = readtiff(path_Presh[0])
    array_Presh = array_Presh[0:out_shape[0], 0:out_shape[1]]
    array_psyh = readtiff(path_psyh[0])
    array_psyh = array_psyh[0:out_shape[0], 0:out_shape[1]]
    array_RHh = readtiff(path_RHh[0])
    array_RHh = array_RHh[0:out_shape[0], 0:out_shape[1]]
    array_wvph = readtiff(path_wvph[0])
    array_wvph = array_wvph[0:out_shape[0], 0:out_shape[1]]
    array_swvph = readtiff(path_swvph[0])
    array_swvph = array_swvph[0:out_shape[0], 0:out_shape[1]]
    array_sswvph = readtiff(path_sswvph[0])
    array_sswvph = array_sswvph[0:out_shape[0], 0:out_shape[1]]
    array_WDh = readtiff(path_WDh[0])
    array_WDh = array_WDh[0:out_shape[0], 0:out_shape[1]]
    array_vpdh = readtiff(path_vpdh[0])
    array_vpdh = array_vpdh[0:out_shape[0], 0:out_shape[1]]
    array_tmax = readtiff(path_tmax[0])
    array_tmax = array_tmax[0:out_shape[0], 0:out_shape[1]]
    array_tmin = readtiff(path_tmin[0])
    array_tmin= array_tmin[0:out_shape[0], 0:out_shape[1]]

    #gdd array
    array_GDD = array_tmax - array_tmax
    #AGDD_pre array
    array_AGDD_pre = array_AGDD_pre[0:out_shape[0], 0:out_shape[1]]

    #calculate daily GDD, AGDD and veghgt
    array_AGDD = array_tmax - array_tmax
    array_GDD = array_tmax - array_tmax
    array_veghgt = array_tmax - array_tmax
    array_start_day = np.asarray(array_tmax - array_tmax) + start_doy

    for i in range(out_shape[0]):
        for j in range (out_shape[1]):
            if array_NDVI[i,j] == 0:
                pass
            else:
                array_valid_NDVI[i,j] = array_NDVI[i,j]
                array_valid_albedo[i,j] = array_albedo[i,j]
                array_valid_emis[i,j] = array_emis[i,j]
                array_valid_LAI[i,j] = array_LAI[i,j]
                array_valid_fv[i,j] = array_fv[i,j]
            #calculate gdd
            if array_tmax[i,j] == 0:
                array_GDD[i,j] = 0
            else:
                array_GDD[i,j] = calculator.gdd(calculator.fah(array_tmax[i,j]), calculator.fah(array_tmin[i,j]))

            # calculate agdd
            if doy_n < array_start_day [i, j]:
                array_AGDD[i, j] = 0
                array_veghgt[i, j] = 0
            else:
                array_AGDD[i, j] = array_AGDD_pre[i, j] + array_GDD[i, j]
                array_veghgt[i, j] = calculator.vegetation_height(array_AGDD[i, j], array_cdl[i, j])

    array_GDD = array_GDD.astype(np.int16)
    array_AGDD = array_AGDD.astype(np.int16)

    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(out_AGDD_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Int16)
    outRaster.SetGeoTransform(file_geo.GetGeoTransform())
    outRaster.SetProjection(file_geo.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_AGDD)
    outRaster = None

    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(path_valid_NDVI, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Int16)
    outRaster.SetGeoTransform(file_geo.GetGeoTransform())
    outRaster.SetProjection(file_geo.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_valid_NDVI)
    outRaster = None

    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(path_valid_albedo, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Int16)
    outRaster.SetGeoTransform(file_geo.GetGeoTransform())
    outRaster.SetProjection(file_geo.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_valid_albedo)
    outRaster = None

    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(path_valid_emis, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Int16)
    outRaster.SetGeoTransform(file_geo.GetGeoTransform())
    outRaster.SetProjection(file_geo.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_valid_emis)
    outRaster = None

    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(path_valid_LAI, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Int16)
    outRaster.SetGeoTransform(file_geo.GetGeoTransform())
    outRaster.SetProjection(file_geo.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_valid_LAI)
    outRaster = None

    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(path_valid_fv, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Int16)
    outRaster.SetGeoTransform(file_geo.GetGeoTransform())
    outRaster.SetProjection(file_geo.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_valid_fv)
    outRaster = None

    # LE array for output
    LE_out = array_albedo - array_albedo

    #read training samples
    train_clear_file = use_path + 'training_clear.csv'
    #training data for clear condition
    train_clear_data = pd.read_csv(train_clear_file)
    train_clear_features = train_clear_data.drop(['LE_CORR'], axis=1)
    train_clear_targets = train_clear_data['LE_CORR']

    #train rf model for clear-condition
    rf_clear_model = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_clear_model.fit(train_clear_features, train_clear_targets)

    for i in range(out_shape[0]):
        for j in range(out_shape[1]):
            # bad value of SR 0 or -1
            if array_LST[i,j] == 0:
                continue

            # mete parameter calculation, these parameters are essential for both clear and cloud conditions
            agdd = array_AGDD[i,j]
            veghgt = array_veghgt[i,j]
            Rg = array_DSWradh[i,j]
            Lsky = array_DLWradh[i,j]
            Ta = array_Tah[i,j]
            swvp = array_swvph[i,j]
            sswvp = array_sswvph[i,j]
            wvp = array_wvph[i,j]
            vpd = array_vpdh[i,j]
            windspeed = array_WDh[i,j]
            emis_air = calculator.emis_air(Ta, wvp)
            # array_Lsky[i, j] = calculator.Lsky(array_ta[i, j], array_emis_air[i, j])
            psy = array_psyh[i,j]
            Lv = calculator.Lv(Ta)

            #clear condition
            if array_LST[i,j] < Ta:
                array_LST[i,j] = Ta + 0.01
            # calculate albedo, NDVI fv and emis_soil
            albedo = array_valid_albedo[i,j]
            NDVI = array_valid_NDVI[i,j]
            fv = array_valid_fv[i,j]
            LAI = array_valid_LAI[i,j]
            LST = array_LST[i,j]
            emis = array_valid_emis[i,j]
            albedo_soil = calculator.albedo_soil(albedo, fv)
            emis_soil = calculator.emis_soil(array_emis[i,j], fv)

            Ts_out = calculator.TS_trans(array_LST[i,j], Ta, fv)
            # array_Ls[i, j] = calculator.Ls(array_emis_soil[i, j], array_Ts_out[i, j])
            Ls = calculator.Ls(emis_soil, Ts_out)
            Rns = calculator.Rns(albedo_soil, Rg, LAI, Lsky, Lv, Ls)
            Rnv = calculator.Rnv(Rg, array_LAI[i,j], Lsky, Lv, Ls)
            Rn = Rns + Rnv
            Gs = calculator.G_soil(Rns)

            # resistence
            r_vw = 100 / array_LAI[i,j]
            r_vd = 2000

            rvw = r_vw
            rvd = r_vd

            # initial status
            PSIm = 0
            PSIh = 0
            r_as0 = calculator.r_as(windspeed, PSIm, PSIh)
            r_av0 = calculator.r_av(veghgt, windspeed, PSIm, PSIh)

            Tsd0, Tsw0, Tvd0, Tvw0, PLEs0, PLEv0, LEs0, LEv0, LEall0 = calculator.LE_cal(fv, LST, Rns, Rnv, Gs, Ta,
                                                                                         vpd, psy, sswvp,
                                                                                         r_as0, r_av0, r_vd, r_vw)

            # iterate for stable resistence
            while True:
                H = calculator.Sens_HE(LST, Ta, r_av0, LAI)
                ux = calculator.friction_velocity(windspeed, veghgt, PSIm)
                L = calculator.L_cons(Ta, ux, H)
                PSIm, PSIh = calculator.PSI(veghgt, L)
                r_as = calculator.r_as(windspeed, PSIm, PSIh)
                r_av = calculator.r_av(veghgt, windspeed, PSIm, PSIh)
                if abs(r_av / r_av0) > 3:
                    r_av = r_av0
                    r_as = r_as0
                if abs(r_av0 - r_av) >= 1:
                    r_as0 = r_as
                    r_av0 = r_av
                else:
                    break

            Tsdx, Tswx, Tvdx, Tvwx, PLEsx, PLEvx, LEsx, LEvx, LEallx = calculator.LE_cal(fv, LST, Rns, Rnv, Gs, Ta,
                                                                                         vpd, psy, sswvp,
                                                                                         r_as, r_av, r_vd, r_vw)

            if LEall0 <= LEallx:
                Tsd = Tsd0
                Tsw = Tsw0
                Tvd = Tvd0
                Tvw = Tvw0
                ras = r_as0
                rav = r_av0
                PLEs = PLEs0
                PLEv = PLEv0
                LEs = LEs0
                LEv = LEv0
                LEall = LEall0
            else:
                Tsd = Tsdx
                Tsw = Tswx
                Tvd = Tvdx
                Tvw = Tvwx
                ras = r_as
                rav = r_av
                PLEs = PLEsx
                PLEv = PLEvx
                LEs = LEsx
                LEv = LEvx
                LEall = LEallx

            # merge the arrays to a dataframe
            data_out = pd.DataFrame(
                {'r_vw': [r_vw], 'NDVI': [NDVI], 'fv': [fv], 'LSTday': [LST],
                 'PLEvx': [PLEvx], 'PLEv0': [PLEv0], 'Rnv': [Rnv], 'AGDD': [agdd],
                 'veghgt': [veghgt], 'Tvd0': [Tvd0], 'vpd': [vpd], 'LAI': [LAI],
                 'emis_air': [emis_air], 'wvp': [wvp], 'Tvd': [Tvd], 'Tvdx': [Tvdx]})
            data_out = data_out.fillna(value = 0)
            [LE_out[i,j]] = rf_clear_model.predict(data_out)

    #write the LE file to disk as tiff
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(LE_out_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
    outRaster.SetGeoTransform(file_geo.GetGeoTransform())
    outRaster.SetProjection(file_geo.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(LE_out)
    outRaster = None

    return 0

def AETD_folder(use_path, para_path, year, doy):
    #in_path: path of "use" folder
    #out_path: path of "para" folder
    path_albedo = glob.glob(use_path + '*_albedo.tif')
    path_Ta = glob.glob(use_path + '*_Tah_meanD_*')
    path_DSWrad = glob.glob(use_path + '*_DSWradh_sumD_*')
    path_DLWrad = glob.glob(use_path + '*_DLWradh_sumD_*')
    path_ULWrad = glob.glob(use_path + '*_ULWradh_sumD_*')
    path_psy = glob.glob(use_path + '*_psy_meanD_*')
    path_sswvp = glob.glob(use_path + '*_sswvp_meanD_*')
    path_WD = glob.glob(use_path + '*_windspeedh_meanD_*')
    path_vpd = glob.glob(use_path + '*_vpd_meanD_*')

    file_geo = gdal.Open(path_Ta[0], gdal.GA_ReadOnly)
    array_albedo = readtiff(path_albedo[0])
    rs_shape = array_albedo.shape
    array_Ta = readtiff(path_Ta[0])
    met_shape = array_Ta.shape
    out_shape = min(rs_shape, met_shape)

    array_albedo = array_albedo[0:out_shape[0], 0:out_shape[1]]
    array_Ta = array_Ta[0:out_shape[0], 0:out_shape[1]]
    array_DSWrad = readtiff(path_DSWrad[0])
    array_DSWrad = array_DSWrad[0:out_shape[0], 0:out_shape[1]]
    array_DLWrad = readtiff(path_DLWrad[0])
    array_DLWrad = array_DLWrad[0:out_shape[0], 0:out_shape[1]]
    array_ULWrad = readtiff(path_ULWrad[0])
    array_ULWrad = array_ULWrad[0:out_shape[0], 0:out_shape[1]]
    array_psy = readtiff(path_psy[0])
    array_psy = array_psy[0:out_shape[0], 0:out_shape[1]]
    array_sswvp = readtiff(path_sswvp[0])
    array_sswvp = array_sswvp[0:out_shape[0], 0:out_shape[1]]
    array_WD = readtiff(path_WD[0])
    array_WD = array_WD[0:out_shape[0], 0:out_shape[1]]
    array_vpd = readtiff(path_vpd[0])
    array_vpd = array_vpd[0:out_shape[0], 0:out_shape[1]]

    #calculate Rn (J)
    array_Rn = (1 - array_albedo) * array_DSWrad + array_DLWrad - array_ULWrad
    #calculate Gs (J)
    array_Gs = 0.296 * array_Rn

    #calculate daily Potential ET
    array_PETD = (0.408 * array_sswvp * (array_Rn - array_Gs) / 1000000 + 900 * array_psy * array_WD * array_vpd / array_Ta) / (array_sswvp + array_psy * (1 + 0.34 * array_WD))
    array_PETD[array_albedo == 0] = 0

    path_Tah = glob.glob(use_path + '*_Tah_T23_*')
    path_DSWradh = glob.glob(use_path + '*_DSWradh_T23_*')
    path_DLWradh = glob.glob(use_path + '*_DLWradh_T23_*')
    path_ULWradh = glob.glob(use_path + '*_ULWradh_T23_*')
    path_psyh = glob.glob(use_path + '*_psy_T23_*')
    path_sswvph = glob.glob(use_path + '*_sswvp_T23_*')
    path_WDh = glob.glob(use_path + '*_windspeedh_T23_*')
    path_vpdh = glob.glob(use_path + '*_vpd_T23_*')

    array_Tah = readtiff(path_Tah[0])
    array_Tah = array_Tah[0:out_shape[0], 0:out_shape[1]]
    array_DSWradh = readtiff(path_DSWradh[0])
    array_DSWradh = array_DSWradh[0:out_shape[0], 0:out_shape[1]]
    array_DLWradh = readtiff(path_DLWradh[0])
    array_DLWradh = array_DLWradh[0:out_shape[0], 0:out_shape[1]]
    array_ULWradh = readtiff(path_ULWradh[0])
    array_ULWradh = array_ULWradh[0:out_shape[0], 0:out_shape[1]]
    array_psyh = readtiff(path_psyh[0])
    array_psyh = array_psyh[0:out_shape[0], 0:out_shape[1]]
    array_sswvph = readtiff(path_sswvph[0])
    array_sswvph = array_sswvph[0:out_shape[0], 0:out_shape[1]]
    array_WDh = readtiff(path_WDh[0])
    array_WDh = array_WDh[0:out_shape[0], 0:out_shape[1]]
    array_vpdh = readtiff(path_vpdh[0])
    array_vpdh = array_vpdh[0:out_shape[0], 0:out_shape[1]]

    #hourly Rn and Gs at the observation time
    array_Rnh = 3600 * ((1 - array_albedo) * array_DSWradh + array_DLWradh - array_ULWradh)
    #calculate Gs (J)
    array_Gsh = 0.296 * array_Rnh

    #calculate daily Potential ET
    array_PETH = (0.408 * array_sswvph * (array_Rnh - array_Gsh) / 1000000 + 37 * array_psyh * array_WDh * array_vpdh / array_Tah) / (array_sswvph + array_psyh * (1 + 0.34 * array_WDh))
    array_PETH[array_albedo == 0] = 0

    #read the actual hourly ET at the observation time
    path_AETH = para_path + year + doy + '_AETH.tif'
    array_AETH = readtiff(path_AETH)
    array_AETH = array_AETH[0:out_shape[0], 0:out_shape[1]]
    array_ETF = array_AETH / array_PETH
    array_AETD = array_PETD * array_ETF
    #calculated from the in-situ Fluxnet data between 2003 and 2012, R-square is 0.800
    array_AETDE = array_AETH * 8.413 + 0.4229
    array_AETD[np.isnan(array_AETD)] = 0
    print(out_shape)
    for i in range(0,out_shape[0]):
        for j in range(0,out_shape[1]):
            if array_PETD[i,j]/array_PETH[i,j] > 12:
                array_AETD[i,j] = array_AETDE[i,j]
            elif array_PETD[i,j]/array_PETH[i,j] < 6:
                array_AETD[i, j] = array_AETDE[i, j]

    AETD_name = para_path + year + doy + '_AETD.tif'
    monthday = JulianDate_to_MMDD(year, doy)
    month = monthday[0:2]
    day = monthday[2:4]
    julian_name = para_path + 'ETC-0.01Deg-DAILY_' + year + '.' + month + '.' + day + '.tif'

    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(AETD_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
    outRaster.SetGeoTransform(file_geo.GetGeoTransform())
    outRaster.SetProjection(file_geo.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_AETD)
    outRaster = None

    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(julian_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
    outRaster.SetGeoTransform(file_geo.GetGeoTransform())
    outRaster.SetProjection(file_geo.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_AETD)
    outRaster = None

    return 0

def AETH_file(in_path, out_path, year, doy):
    #calculate the actual ET from the temporal LE
    path_LE = glob.glob(in_path + year + doy + '*LEcom.tif')
    AETH_name = out_path + year + doy + '_AETH.tif'
    file_geo = gdal.Open(path_LE[0], gdal.GA_ReadOnly)
    array_LE = readtiff(path_LE[0])
    array_AETH = 0.408 * array_LE * 3600 / 1000000

    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(AETH_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
    outRaster.SetGeoTransform(file_geo.GetGeoTransform())
    outRaster.SetProjection(file_geo.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_AETH)
    outRaster = None

    return 0

def daily_ET_calculation(use_path, para_path, valid_path, year, doy, doyp):
    # @ use _path: path of the use folder
    # @ para_path: path of the para folder
    start_doy = 101
    doy_n = int(doy)
    LE_out_name = para_path + year + doy + '__LEcom.tif'

    path_cdl = glob.glob(valid_path + 'cdl*' + year + '*.tif')
    path_agdd = glob.glob(valid_path + year + doy + '*AGDD*')
    array_cdl = readtiff(path_cdl[0])

    #name of the remote sensing and meteorological data for the temporal ET calculation
    path_albedo = use_path + year + doy + '_albedo.tif'
    path_NDVI = use_path + year + doy + '_NDVI.tif'
    path_fv = use_path + year + doy + '_fv.tif'
    path_LST = use_path + year + doy + '_LSTday.tif'
    path_emis = use_path + year + doy + '_emis.tif'
    path_LAI = use_path + year + doy + '_LAI.tif'

    path_Tah = glob.glob(use_path + '*_Tah_T16_*')
    path_DSWradh = glob.glob(use_path + '*_DSWradh_T16_*')
    path_DLWradh = glob.glob(use_path + '*_DLWradh_T16_*')
    path_ULWradh = glob.glob(use_path + '*_ULWradh_T16_*')
    path_Presh = glob.glob(use_path + '*_Presh_T16_*')
    path_psyh = glob.glob(use_path + '*_psy_T16_*')
    path_RHh = glob.glob(use_path + '*_psy_T16_*')
    path_wvph = glob.glob(use_path + '*_wvp_T16_*')
    path_swvph = glob.glob(use_path + '*_swvp_T16_*')
    path_sswvph = glob.glob(use_path + '*_sswvp_T16_*')
    path_WDh = glob.glob(use_path + '*_windspeedh_T16_*')
    path_vpdh = glob.glob(use_path + '*_vpd_T16_*')
    #path_tmax = glob.glob(use_path + '*' + year + doy + '*_Tah_maxD_*.tif')
    #path_tmin = glob.glob(use_path + '*' + year + doy + '*_Tah_minD_*.tif')

    file_geo = gdal.Open(path_Tah[0], gdal.GA_ReadOnly)
    #arrays
    array_NDVI = readtiff(path_NDVI)
    array_Tah = readtiff(path_Tah[0])

    rs_shape = array_NDVI.shape
    met_shape = array_Tah.shape
    out_shape = min(rs_shape, met_shape)
    array_NDVI = array_NDVI[0:out_shape[0], 0:out_shape[1]]
    array_Tah = array_Tah[0:out_shape[0], 0:out_shape[1]]
    array_cdl = array_cdl[0:out_shape[0], 0:out_shape[1]]

    array_fv = readtiff(path_fv)
    array_fv = array_fv[0:out_shape[0], 0:out_shape[1]]
    array_LST = readtiff(path_LST)
    array_LST = array_LST[0:out_shape[0], 0:out_shape[1]]
    array_emis = readtiff(path_emis)
    array_emis = array_emis[0:out_shape[0], 0:out_shape[1]]
    array_LAI = readtiff(path_LAI)
    array_LAI = array_LAI[0:out_shape[0], 0:out_shape[1]]
    array_albedo = readtiff(path_albedo)
    array_albedo = array_albedo[0:out_shape[0], 0:out_shape[1]]

    array_DSWradh = readtiff(path_DSWradh[0])
    array_DSWradh = array_DSWradh[0:out_shape[0], 0:out_shape[1]]
    array_DLWradh = readtiff(path_DLWradh[0])
    array_DLWradh = array_DLWradh[0:out_shape[0], 0:out_shape[1]]
    array_ULWradh = readtiff(path_ULWradh[0])
    array_ULWradh = array_ULWradh[0:out_shape[0], 0:out_shape[1]]
    array_Presh = readtiff(path_Presh[0])
    array_Presh = array_Presh[0:out_shape[0], 0:out_shape[1]]
    array_psyh = readtiff(path_psyh[0])
    array_psyh = array_psyh[0:out_shape[0], 0:out_shape[1]]
    array_RHh = readtiff(path_RHh[0])
    array_RHh = array_RHh[0:out_shape[0], 0:out_shape[1]]
    array_wvph = readtiff(path_wvph[0])
    array_wvph = array_wvph[0:out_shape[0], 0:out_shape[1]]
    array_swvph = readtiff(path_swvph[0])
    array_swvph = array_swvph[0:out_shape[0], 0:out_shape[1]]
    array_sswvph = readtiff(path_sswvph[0])
    array_sswvph = array_sswvph[0:out_shape[0], 0:out_shape[1]]
    array_WDh = readtiff(path_WDh[0])
    array_WDh = array_WDh[0:out_shape[0], 0:out_shape[1]]
    array_vpdh = readtiff(path_vpdh[0])
    array_vpdh = array_vpdh[0:out_shape[0], 0:out_shape[1]]
    array_agdd = readtiff(path_agdd[0])
    array_agdd = array_agdd[0:out_shape[0], 0:out_shape[1]]
    #array_tmax = readtiff(path_tmax[0])
    #array_tmax = array_tmax[0:out_shape[0], 0:out_shape[1]]
    #array_tmin = readtiff(path_tmin[0])
    #array_tmin= array_tmin[0:out_shape[0], 0:out_shape[1]]
    if doy_n <= start_doy:
        array_agdd = array_agdd - array_agdd
    else:
        #path of the agdd file of the previous day
        path_agddp = glob.glob(valid_path + year + str(start_doy).zfill(3) + '*AGDD*')
        array_agddp = readtiff(path_agdd[0])
        array_agddp = array_agddp[0:out_shape[0], 0:out_shape[1]]
        array_agdd = array_agdd - array_agddp

    # LE array for output
    LE_out = array_Tah - array_Tah

    #read training samples
    train_clear_file = valid_path + 'training_clear.csv'
    #training data for clear condition
    train_clear_data = pd.read_csv(train_clear_file)
    train_clear_features = train_clear_data.drop(['LE_CORR'], axis=1)
    train_clear_targets = train_clear_data['LE_CORR']

    #train rf model for clear-condition
    rf_clear_model = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_clear_model.fit(train_clear_features, train_clear_targets)

    for i in range(out_shape[0]):
        for j in range(out_shape[1]):
            # bad value of SR 0 or -1
            if array_LST[i,j] == 0:
                continue

            # mete parameter calculation, these parameters are essential for both clear and cloud conditions
            #to see whether AGDD is zero, if yes, set vegetation height as 0.01 for the further calculation
            agdd = array_agdd[i,j]
            if agdd == 0:
                veghgt = 0.01
            else:
                veghgt = calculator.vegetation_height(agdd, array_cdl[i, j])

            Rg = array_DSWradh[i,j]
            Lsky = array_DLWradh[i,j]
            Ta = array_Tah[i,j]
            swvp = array_swvph[i,j]
            sswvp = array_sswvph[i,j]
            wvp = array_wvph[i,j]
            vpd = array_vpdh[i,j]
            windspeed = array_WDh[i,j]
            emis_air = calculator.emis_air(Ta, wvp)
            # array_Lsky[i, j] = calculator.Lsky(array_ta[i, j], array_emis_air[i, j])
            psy = array_psyh[i,j]
            Lv = calculator.Lv(Ta)

            #clear condition
            if array_LST[i,j] < Ta:
                array_LST[i,j] = Ta + 0.01
            # calculate albedo, NDVI fv and emis_soil
            albedo = array_albedo[i,j]
            NDVI = array_NDVI[i,j]
            fv = array_fv[i,j]
            LAI = array_LAI[i,j]
            LST = array_LST[i,j]
            emis = array_emis[i,j]
            albedo_soil = calculator.albedo_soil(albedo, fv)
            emis_soil = calculator.emis_soil(array_emis[i,j], fv)

            Ts_out = calculator.TS_trans(array_LST[i,j], Ta, fv)
            # array_Ls[i, j] = calculator.Ls(array_emis_soil[i, j], array_Ts_out[i, j])
            Ls = calculator.Ls(emis_soil, Ts_out)
            Rns = calculator.Rns(albedo_soil, Rg, LAI, Lsky, Lv, Ls)
            Rnv = calculator.Rnv(Rg, array_LAI[i,j], Lsky, Lv, Ls)
            Rn = Rns + Rnv
            Gs = calculator.G_soil(Rns)

            # resistence
            r_vw = 100 / array_LAI[i,j]
            r_vd = 2000

            rvw = r_vw
            rvd = r_vd

            # initial status
            PSIm = 0
            PSIh = 0
            r_as0 = calculator.r_as(windspeed, PSIm, PSIh)
            r_av0 = calculator.r_av(veghgt, windspeed, PSIm, PSIh)

            Tsd0, Tsw0, Tvd0, Tvw0, PLEs0, PLEv0, LEs0, LEv0, LEall0 = calculator.LE_cal(fv, LST, Rns, Rnv, Gs, Ta,
                                                                                         vpd, psy, sswvp,
                                                                                         r_as0, r_av0, r_vd, r_vw)

            # iterate for stable resistence
            while True:
                H = calculator.Sens_HE(LST, Ta, r_av0, LAI)
                ux = calculator.friction_velocity(windspeed, veghgt, PSIm)
                L = calculator.L_cons(Ta, ux, H)
                PSIm, PSIh = calculator.PSI(veghgt, L)
                r_as = calculator.r_as(windspeed, PSIm, PSIh)
                r_av = calculator.r_av(veghgt, windspeed, PSIm, PSIh)
                if abs(r_av / r_av0) > 3:
                    r_av = r_av0
                    r_as = r_as0
                if abs(r_av0 - r_av) >= 1:
                    r_as0 = r_as
                    r_av0 = r_av
                else:
                    break

            Tsdx, Tswx, Tvdx, Tvwx, PLEsx, PLEvx, LEsx, LEvx, LEallx = calculator.LE_cal(fv, LST, Rns, Rnv, Gs, Ta,
                                                                                         vpd, psy, sswvp,
                                                                                         r_as, r_av, r_vd, r_vw)

            if LEall0 <= LEallx:
                Tsd = Tsd0
                Tsw = Tsw0
                Tvd = Tvd0
                Tvw = Tvw0
                ras = r_as0
                rav = r_av0
                PLEs = PLEs0
                PLEv = PLEv0
                LEs = LEs0
                LEv = LEv0
                LEall = LEall0
            else:
                Tsd = Tsdx
                Tsw = Tswx
                Tvd = Tvdx
                Tvw = Tvwx
                ras = r_as
                rav = r_av
                PLEs = PLEsx
                PLEv = PLEvx
                LEs = LEsx
                LEv = LEvx
                LEall = LEallx

            # merge the arrays to a dataframe
            data_out = pd.DataFrame(
                {'NDVI': [NDVI], 'fv': [fv], 'LST': [LST], 'LAI': [LAI],
                 'Ta': [Ta], 'DSWrad': [Rg], 'AGDD': [agdd], 'veghgt': [veghgt],
                 'PLEvx': [PLEvx], 'PLEv0': [PLEv0], 'Rnv': [Rnv], 'r_vw': [r_vw]})
            data_out = data_out.fillna(value = 0)
            [LE_out[i,j]] = rf_clear_model.predict(data_out)

    #write the LE file to disk as tiff
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(LE_out_name, file_geo.RasterXSize, file_geo.RasterYSize, 1, gdal.GDT_Float64)
    outRaster.SetGeoTransform(file_geo.GetGeoTransform())
    outRaster.SetProjection(file_geo.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(LE_out)
    outRaster = None

    return LE_out_name

def calculate_ET_pixel(use_path, lon, lat, year, doy_start, doy_end, doy_planting, cdl):
    #calculate the ET time series of a given series
    folder_names = glob.glob(use_path + '*')
    folder_names.sort()
    folder_num = folder_names.__len__()
    lon = [lon[0]]
    lat = [lat[0]]

    #get the max doy in the folder
    doy_last = folder_names[folder_num - 2][-3:]
    if int(doy_start) > int(doy_last):
        excep_df = pd.DataFrame({'DOY': ['000']})
        return excep_df
    if int(doy_end) > int(doy_last):
        doy_end = doy_last

    # get the doy range and doy number
    doy_range = []
    date_range = []
    for doy_i in range(int(doy_start), int(doy_end) + 1):
        doy_temp = str(doy_i).zfill(3)
        doy_range.append(doy_temp)
        date_temp = year + JulianDate_to_MMDD(year, doy_temp)
        date_range.append(date_temp)
    doy_num = doy_range.__len__()

    #get the record folder
    record_path = folder_names[folder_num - 1]
    record_path = record_path.replace('\\', '/') + '/'

    #define the input and the proccessing arraies
    array_cdl = np.zeros(doy_num)

    # read array from data
    array_DSWrad = np.zeros(doy_num)
    array_DLWrad = np.zeros(doy_num)
    array_ULWrad = np.zeros(doy_num)
    array_Pres = np.zeros(doy_num)
    array_rh = np.zeros(doy_num)
    array_windspeed = np.zeros(doy_num)
    array_Ta = np.zeros(doy_num)
    array_Tamax = np.zeros(doy_num)
    array_Tamin = np.zeros(doy_num)
    array_LAI = np.zeros(doy_num)
    array_NDVI = np.zeros(doy_num)
    array_albedo = np.zeros(doy_num)
    array_emis = np.zeros(doy_num)
    array_fv = np.zeros(doy_num)
    array_LST = np.zeros(doy_num)
    array_agdd = np.zeros(doy_num)
    #array_agdd_planting = np.zeros(doy_num)

    # output parameters using only remote sensing data
    array_veghgt = array_Ta - array_Ta
    array_albedo_soil = array_Ta - array_Ta
    array_emis_soil = array_Ta - array_Ta
    array_wvp = array_Ta - array_Ta
    array_swvp = array_Ta - array_Ta
    array_sswvp = array_Ta - array_Ta
    array_vpd = array_Ta - array_Ta
    array_emis_air = array_Ta - array_Ta
    # array_Lsky = array_ta - array_ta
    array_psy = array_Ta - array_Ta
    array_Lv = array_Ta - array_Ta
    array_Ts_out = array_Ta - array_Ta
    array_Ls = array_Ta - array_Ta
    array_Rns = array_Ta - array_Ta
    array_Rnv = array_Ta - array_Ta
    array_Gs = array_Ta - array_Ta
    array_rvw = array_Ta - array_Ta
    array_rvd = array_Ta - array_Ta

    array_ras = array_Ta - array_Ta
    array_rav = array_Ta - array_Ta
    array_Tsd = array_Ta - array_Ta
    array_Tvd = array_Ta - array_Ta
    array_Tsw = array_Ta - array_Ta
    array_Tvw = array_Ta - array_Ta
    array_PLEv = array_Ta - array_Ta
    array_PLEs = array_Ta - array_Ta
    array_LEv = array_Ta - array_Ta
    array_LEs = array_Ta - array_Ta
    array_LEall = array_Ta - array_Ta

    array_ras0 = array_Ta - array_Ta
    array_rav0 = array_Ta - array_Ta
    array_Tsd0 = array_Ta - array_Ta
    array_Tvd0 = array_Ta - array_Ta
    array_Tsw0 = array_Ta - array_Ta
    array_Tvw0 = array_Ta - array_Ta
    array_PLEv0 = array_Ta - array_Ta
    array_PLEs0 = array_Ta - array_Ta
    array_LEv0 = array_Ta - array_Ta
    array_LEs0 = array_Ta - array_Ta
    array_LEall0 = array_Ta - array_Ta

    array_rasx = array_Ta - array_Ta
    array_ravx = array_Ta - array_Ta
    array_Tsdx = array_Ta - array_Ta
    array_Tvdx = array_Ta - array_Ta
    array_Tswx = array_Ta - array_Ta
    array_Tvwx = array_Ta - array_Ta
    array_PLEvx = array_Ta - array_Ta
    array_PLEsx = array_Ta - array_Ta
    array_LEvx = array_Ta - array_Ta
    array_LEsx = array_Ta - array_Ta
    array_LEallx = array_Ta - array_Ta
    array_AETH = array_Ta - array_Ta
    array_AETD = array_Ta - array_Ta
    array_AETD_str = []

    #daily parameters for daily ET calculation
    array_DSWradD = array_Ta - array_Ta
    array_DLWradD = array_Ta - array_Ta
    array_ULWradD = array_Ta - array_Ta
    array_TaD = array_Ta - array_Ta
    array_psyD = array_Ta - array_Ta
    array_sswvpD = array_Ta - array_Ta
    array_WDD = array_Ta - array_Ta
    array_vpdD = array_Ta - array_Ta
    array_RnD = array_Ta - array_Ta
    array_GsD = array_Ta - array_Ta
    array_PETD = array_Ta - array_Ta
    array_Rnh = array_Ta - array_Ta
    array_Gsh = array_Ta - array_Ta
    array_PETH = array_Ta - array_Ta
    array_ETF = array_Ta - array_Ta
    array_AETDE = array_Ta - array_Ta

    #read training samples
    train_clear_file = record_path + 'training_clear.csv'
    #training data for clear condition
    train_clear_data = pd.read_csv(train_clear_file)
    train_clear_features = train_clear_data.drop(['LE_CORR'], axis=1)
    train_clear_targets = train_clear_data['LE_CORR']

    #train rf model for clear-condition
    rf_clear_model = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_clear_model.fit(train_clear_features, train_clear_targets)

    #array for LE and ET output
    array_LE_out = array_Ta - array_Ta
    array_ETH = array_Ta - array_Ta
    array_ETD = array_Ta - array_Ta

    #read input parameters from the tif files
    for doy in doy_range:
        #index of doy
        #print(doy)
        index = int(doy) - int(doy_range[0])
        #get the folder of the files
        use_doy_path = use_path + doy + '/'
        #albedo
        albedo_tif_path = glob.glob(use_doy_path + '*albedo*')
        temp = get_pixel_value(lon, lat, albedo_tif_path[0])
        array_albedo[index] = temp[0]
        #LAI
        LAI_tif_path = glob.glob(use_doy_path + '*LAI*')
        temp = get_pixel_value(lon, lat, LAI_tif_path[0])
        array_LAI[index] = temp[0]
        #NDVI
        NDVI_tif_path = glob.glob(use_doy_path + '*NDVI*')
        temp = get_pixel_value(lon, lat, NDVI_tif_path[0])
        array_NDVI[index] = temp[0]
        #emis
        emis_tif_path = glob.glob(use_doy_path + '*emis*')
        temp = get_pixel_value(lon, lat, emis_tif_path[0])
        array_emis[index] = temp[0]
        #fv
        fv_tif_path = glob.glob(use_doy_path + '*fv*')
        temp = get_pixel_value(lon, lat, fv_tif_path[0])
        array_fv[index] = temp[0]
        #LST
        LST_tif_path = glob.glob(use_doy_path + '*LST*')
        temp = get_pixel_value(lon, lat, LST_tif_path[0])
        array_LST[index] = temp[0]
        #DSWrad
        DSWrad_tif_path = glob.glob(use_doy_path + '*DSWradh_T23*')
        temp = get_pixel_value(lon, lat, DSWrad_tif_path[0])
        array_DSWrad[index] = temp[0]
        #DLWrad
        DLWrad_tif_path = glob.glob(use_doy_path + '*DLWradh_T23*')
        temp = get_pixel_value(lon, lat, DLWrad_tif_path[0])
        array_DLWrad[index] = temp[0]
        #ULWrad
        ULWrad_tif_path = glob.glob(use_doy_path + '*ULWradh_T23*')
        temp = get_pixel_value(lon, lat, ULWrad_tif_path[0])
        array_ULWrad[index] = temp[0]
        #Pres
        Pres_tif_path = glob.glob(use_doy_path + '*Presh_T23*')
        temp = get_pixel_value(lon, lat, Pres_tif_path[0])
        array_Pres[index] = temp[0]
        #rh
        rh_tif_path = glob.glob(use_doy_path + '*Relahmdyh_T23*')
        temp = get_pixel_value(lon, lat, rh_tif_path[0])
        array_rh[index] = temp[0]
        #windspeed
        windspeed_tif_path = glob.glob(use_doy_path + '*windspeedh_T23*')
        temp = get_pixel_value(lon, lat, windspeed_tif_path[0])
        array_windspeed[index] = temp[0]
        #Ta
        Ta_tif_path = glob.glob(use_doy_path + '*Tah_T23*')
        temp = get_pixel_value(lon, lat, Ta_tif_path[0])
        array_Ta[index] = temp[0]
        #agdd
        agdd_tif_path = glob.glob(record_path + year + doy + '*AGDD*')
        temp = get_pixel_value(lon, lat, agdd_tif_path[0])
        array_agdd[index] = temp[0]

        # if the date is before the crop planting date, continue
        if doy < doy_planting:
            continue
        #if LST equals to 0, continue
        elif array_LST[index] == 0:
            continue
        #exception of LST < air temperature
        elif array_LST[index] < array_Ta[index]:
            array_LST[index] = array_Ta[index] + 0.01

        #agdd
        agdd_planting_tif_path = glob.glob(record_path + year + doy_planting + '*AGDD*')
        temp = get_pixel_value(lon, lat, agdd_planting_tif_path[0])
        array_agdd_planting = temp[0]
        array_agdd[index] = array_agdd[index] - array_agdd_planting

        # calculate vegetation height
        array_veghgt[index] = calculator.vegetation_height(array_agdd[index], cdl)

            # mete parameter calculation
        array_swvp[index] = calculator.swvp(array_Ta[index])
        array_sswvp[index] = calculator.sswvp(array_Ta[index])
        array_wvp[index] = calculator.wvp(array_swvp[index], array_rh[index])
        array_vpd[index] = array_swvp[index] - array_wvp[index]
        array_emis_air[index] = calculator.emis_air(array_Ta[index], array_wvp[index])
        # array_Lsky[i, j] = calculator.Lsky(array_ta[i, j], array_emis_air[i, j])
        array_psy[index] = calculator.psy_cons(array_Ta[index])
        array_Lv[index] = calculator.Lv(array_Ta[index])

        # calculate albedo, NDVI fv and emis_soil
        array_albedo_soil[index] = calculator.albedo_soil(array_albedo[index], array_fv[index])
        array_emis_soil[index] = calculator.emis_soil(array_emis[index], array_fv[index])

        array_Ts_out[index] = calculator.TS_trans(array_LST[index], array_Ta[index], array_fv[index])
        # array_Ls[i, j] = calculator.Ls(array_emis_soil[i, j], array_Ts_out[i, j])
        array_Ls[index] = calculator.Ls(array_emis_soil[index], array_Ts_out[index])
        array_Rns[index] = calculator.Rns(array_albedo_soil[index], array_DSWrad[index], array_LAI[index],
                                      array_DLWrad[index], array_Lv[index], array_Ls[index])
        array_Rnv[index] = calculator.Rnv(array_DSWrad[index], array_LAI[index], array_DLWrad[index], array_Lv[index],
                                      array_Ls[index])
        array_Gs[index] = calculator.G_soil(array_Rns[index])

        # resistence
        r_vw = 100 / array_LAI[index]
        r_vd = 2000

        array_rvw[index] = r_vw
        array_rvd[index] = r_vd

        # initial status
        PSIm = 0
        PSIh = 0
        r_as0 = calculator.r_as(array_windspeed[index], PSIm, PSIh)
        r_av0 = calculator.r_av(array_veghgt[index], array_windspeed[index], PSIm, PSIh)

        Tsd0, Tsw0, Tvd0, Tvw0, PLEs0, PLEv0, LEs0, LEv0, LEall0 = calculator.LE_cal(array_fv[index], array_LST[index],
                                                                                     array_Rns[index], array_Rnv[index],
                                                                                     array_Gs[index], array_Ta[index],
                                                                                     array_vpd[index], array_psy[index],
                                                                                     array_sswvp[index], r_as0, r_av0,
                                                                                     r_vd, r_vw)

        # iterate for stable resistence
        while True:
            H = calculator.Sens_HE(array_LST[index], array_Ta[index], r_av0, array_LAI[index])
            ux = calculator.friction_velocity(array_windspeed[index], array_veghgt[index], PSIm)
            L = calculator.L_cons(array_Ta[index], ux, H)
            PSIm, PSIh = calculator.PSI(array_veghgt[index], L)
            r_as = calculator.r_as(array_windspeed[index], PSIm, PSIh)
            r_av = calculator.r_av(array_veghgt[index], array_windspeed[index], PSIm, PSIh)
            if abs(r_av / r_av0) > 3:
                r_av = r_av0
                r_as = r_as0
            if abs(r_av0 - r_av) >= 1:
                r_as0 = r_as
                r_av0 = r_av
            else:
                break

        Tsdx, Tswx, Tvdx, Tvwx, PLEsx, PLEvx, LEsx, LEvx, LEallx = calculator.LE_cal(array_fv[index], array_LST[index],
                                                                                     array_Rns[index], array_Rnv[index],
                                                                                     array_Gs[index], array_Ta[index],
                                                                                     array_vpd[index], array_psy[index],
                                                                                     array_sswvp[index], r_as, r_av,
                                                                                     r_vd, r_vw)

        if LEall0 <= LEallx:
            array_Tsd[index] = Tsd0
            array_Tsw[index] = Tsw0
            array_Tvd[index] = Tvd0
            array_Tvw[index] = Tvw0
            array_ras[index] = r_as0
            array_rav[index] = r_av0
            array_PLEs[index] = PLEs0
            array_PLEv[index] = PLEv0
            array_LEs[index] = LEs0
            array_LEv[index] = LEv0
            array_LEall[index] = LEall0
        else:
            array_Tsd[index] = Tsdx
            array_Tsw[index] = Tswx
            array_Tvd[index] = Tvdx
            array_Tvw[index] = Tvwx
            array_ras[index] = r_as
            array_rav[index] = r_av
            array_PLEs[index] = PLEsx
            array_PLEv[index] = PLEvx
            array_LEs[index] = LEsx
            array_LEv[index] = LEvx
            array_LEall[index] = LEallx

        array_Tsd0[index] = Tsd0
        array_Tsw0[index] = Tsw0
        array_Tvd0[index] = Tvd0
        array_Tvw0[index] = Tvw0
        array_ras0[index] = r_as0
        array_rav0[index] = r_av0
        array_PLEs0[index] = PLEs0
        array_PLEv0[index] = PLEv0
        array_LEs0[index] = LEs0
        array_LEv0[index] = LEv0
        array_LEall0[index] = LEall0

        array_Tsdx[index] = Tsdx
        array_Tswx[index] = Tswx
        array_Tvdx[index] = Tvdx
        array_Tvwx[index] = Tvwx
        array_rasx[index] = r_as
        array_ravx[index] = r_av
        array_PLEsx[index] = PLEsx
        array_PLEvx[index] = PLEvx
        array_LEsx[index] = LEsx
        array_LEvx[index] = LEvx
        array_LEallx[index] = LEallx

        #calculate temporal LE
        data_out = pd.DataFrame(
            {'NDVI': [array_NDVI[index]], 'fv': [array_fv[index]], 'albedo': [array_albedo[index]], 'LAI': [array_LAI[index]],
             'Ta': [array_Ta[index]], 'DSWrad': [array_DSWrad[index]], 'AGDD': [array_agdd[index]], 'veghgt': [array_veghgt[index]],
             'PLEvx': [array_PLEvx[index]], 'PLEv0': [array_PLEv0[index]], 'Rnv': [array_Rnv[index]], 'r_vw': [array_rvw[index]]})
        data_out = data_out.fillna(value=0)
        [array_LE_out[index]] = rf_clear_model.predict(data_out)
        #print(array_LE_out[index])
        #calculate hourly ET from temporal LE
        array_AETH[index] = 0.408 * array_LE_out[index] * 3600 / 1000000

        #DSWrad
        DSWradD_tif_path = glob.glob(use_doy_path + '*DSWradh_sumD*')
        temp = get_pixel_value(lon, lat, DSWradD_tif_path[0])
        array_DSWradD[index] = temp[0]
        #DSWrad
        DLWradD_tif_path = glob.glob(use_doy_path + '*DLWradh_sumD*')
        temp = get_pixel_value(lon, lat, DLWradD_tif_path[0])
        array_DLWradD[index] = temp[0]
        #ULWrad
        ULWradD_tif_path = glob.glob(use_doy_path + '*ULWradh_sumD*')
        temp = get_pixel_value(lon, lat, ULWradD_tif_path[0])
        array_ULWradD[index] = temp[0]
        #Ta
        TaD_tif_path = glob.glob(use_doy_path + '*Tah_meanD*')
        temp = get_pixel_value(lon, lat, TaD_tif_path[0])
        array_TaD[index] = temp[0]
        #psy
        psyD_tif_path = glob.glob(use_doy_path + '*psy_meanD*')
        temp = get_pixel_value(lon, lat, psyD_tif_path[0])
        array_psyD[index] = temp[0]
        #sswvp
        sswvpD_tif_path = glob.glob(use_doy_path + '*sswvp_meanD*')
        temp = get_pixel_value(lon, lat, sswvpD_tif_path[0])
        array_sswvpD[index] = temp[0]
        #WD
        WDD_tif_path = glob.glob(use_doy_path + '*windspeedh_meanD*')
        temp = get_pixel_value(lon, lat, WDD_tif_path[0])
        array_WDD[index] = temp[0]
        #vpd
        vpdD_tif_path = glob.glob(use_doy_path + '*vpd_meanD*')
        temp = get_pixel_value(lon, lat, vpdD_tif_path[0])
        array_vpdD[index] = temp[0]

        # calculate Rn (J)
        array_RnD[index] = (1 - array_albedo[index]) * array_DSWradD[index] + array_DLWradD[index] - array_ULWradD[index]
        # calculate Gs (J)
        array_GsD[index] = 0.296 * array_RnD[index]

        # calculate daily Potential ET
        array_PETD[index] = (0.408 * array_sswvpD[index] * (
                    array_RnD[index] - array_GsD[index]) / 1000000 + 900 * array_psyD[index] * array_WDD[index] * array_vpdD[index] / array_TaD[index]) / (
                                 array_sswvpD[index] + array_psyD[index] * (1 + 0.34 * array_WDD[index]))

        # hourly Rn and Gs at the observation time
        array_Rnh[index] = 3600 * ((1 - array_albedo[index]) * array_DSWrad[index] + array_DLWrad[index] - array_ULWrad[index])
        # calculate Gs (J)
        array_Gsh[index] = 0.296 * array_Rnh[index]

        # calculate daily Potential ET
        array_PETH[index] = (0.408 * array_sswvp[index] * (
                    array_Rnh[index] - array_Rnh[index]) / 1000000 + 37 * array_psy[index] * array_windspeed[index] * array_vpd[index] / array_Ta[index]) / (
                                 array_sswvp[index] + array_psy[index] * (1 + 0.34 * array_windspeed[index]))

        #calculate ET fraction and then actuall ET, also calculate the ratio based daily ET
        array_ETF[index] = array_AETH[index] / array_PETH[index]
        array_AETD[index] = array_PETD[index] * array_ETF[index]
        # calculated from the in-situ Fluxnet data between 2003 and 2012, R-square is 0.800
        array_AETDE[index] = array_AETH[index] * 8.413 + 0.4229

        if array_PETD[index] / array_PETH[index] > 12:
            array_AETD[index] = array_AETDE[index]
        elif array_PETD[index] / array_PETH[index] < 6:
            array_AETD[index] = array_AETDE[index]
        #print(array_AETD[index])
        #array_AETD_str.append(str(array_AETD[index]))
    doy_number = array_AETD.__len__()
    for doy_i in range(0, doy_number):
        array_AETD_str.append(str(array_AETD[doy_i]))
    #return DOY and daily ET
    #data_ET_out = pd.DataFrame({'DOY': doy_range, 'date': date_range, 'daily_ET(mm)': array_AETD})
    #print(doy_range, date_range, array_AETD, array_AETD_str)
    data_ET_out = pd.DataFrame({'DOY': doy_range, 'date': date_range, 'daily_ET(mm)': array_AETD_str})
    return data_ET_out

def generate_ESVEP_para(data):
    #cdl, crop type
    cdl = data.CDL.values
    # read array from data
    array_DSWrad = data.DSWrad.values
    array_DLWrad = data.DLWrad.values
    array_ULWrad = data.ULWrad.values
    array_Pres = data.Pres.values
    array_rh = data.rh.values
    array_windspeed = data.windspeed.values
    array_Ta = data.Ta.values
    array_Tamax = data.Ta_max.values
    array_Tamin = data.Ta_min.values
    array_LAI = data.LAI.values
    array_NDVI = data.NDVI.values
    array_albedo = data.albedo.values
    array_emis = data.emis.values
    array_fv = data.fv.values
    array_LST = data.LST.values
    array_agdd = data.AGDD.values
    # shape of the array
    profile_size = array_Ta.shape
    # output parameters using only remote sensing data
    array_veghgt = array_Ta - array_Ta
    array_albedo_soil = array_Ta - array_Ta
    array_emis_soil = array_Ta - array_Ta
    array_wvp = array_Ta - array_Ta
    array_swvp = array_Ta - array_Ta
    array_sswvp = array_Ta - array_Ta
    array_vpd = array_Ta - array_Ta
    array_emis_air = array_Ta - array_Ta
    # array_Lsky = array_ta - array_ta
    array_psy = array_Ta - array_Ta
    array_Lv = array_Ta - array_Ta
    array_Ts_out = array_Ta - array_Ta
    array_Ls = array_Ta - array_Ta
    array_Rns = array_Ta - array_Ta
    array_Rnv = array_Ta - array_Ta
    array_Gs = array_Ta - array_Ta
    array_rvw = array_Ta - array_Ta
    array_rvd = array_Ta - array_Ta
    array_ras = array_Ta - array_Ta
    array_rav = array_Ta - array_Ta
    array_Tsd = array_Ta - array_Ta
    array_Tvd = array_Ta - array_Ta
    array_Tsw = array_Ta - array_Ta
    array_Tvw = array_Ta - array_Ta
    array_PLEv = array_Ta - array_Ta
    array_PLEs = array_Ta - array_Ta
    array_LEv = array_Ta - array_Ta
    array_LEs = array_Ta - array_Ta
    array_LEall = array_Ta - array_Ta
    array_ras0 = array_Ta - array_Ta
    array_rav0 = array_Ta - array_Ta
    array_Tsd0 = array_Ta - array_Ta
    array_Tvd0 = array_Ta - array_Ta
    array_Tsw0 = array_Ta - array_Ta
    array_Tvw0 = array_Ta - array_Ta
    array_PLEv0 = array_Ta - array_Ta
    array_PLEs0 = array_Ta - array_Ta
    array_LEv0 = array_Ta - array_Ta
    array_LEs0 = array_Ta - array_Ta
    array_LEall0 = array_Ta - array_Ta
    array_rasx = array_Ta - array_Ta
    array_ravx = array_Ta - array_Ta
    array_Tsdx = array_Ta - array_Ta
    array_Tvdx = array_Ta - array_Ta
    array_Tswx = array_Ta - array_Ta
    array_Tvwx = array_Ta - array_Ta
    array_PLEvx = array_Ta - array_Ta
    array_PLEsx = array_Ta - array_Ta
    array_LEvx = array_Ta - array_Ta
    array_LEsx = array_Ta - array_Ta
    array_LEallx = array_Ta - array_Ta
    for i in range(profile_size[0]):
        # bad value of SR 0 or -1
        if array_Ta[i] == 0:
            continue
        elif array_LST[i] == 0 or cdl[i] == 0:
            continue
        elif array_LST[i] < array_Ta[i]:
                array_LST[i] = array_Ta[i] + 0.01
        # calculate vegetation height
        array_veghgt[i] = calculator.vegetation_height(array_agdd[i], cdl[i])
        # mete parameter calculation
        array_swvp[i] = calculator.swvp(array_Ta[i])
        array_sswvp[i] = calculator.sswvp(array_Ta[i])
        array_wvp[i] = calculator.wvp(array_swvp[i], array_rh[i])
        array_vpd[i] = array_swvp[i] - array_wvp[i]
        array_emis_air[i] = calculator.emis_air(array_Ta[i], array_wvp[i])
        # array_Lsky[i, j] = calculator.Lsky(array_ta[i, j], array_emis_air[i, j])
        array_psy[i] = calculator.psy_cons(array_Ta[i])
        array_Lv[i] = calculator.Lv(array_Ta[i])
        # calculate albedo, NDVI fv and emis_soil
        array_albedo_soil[i] = calculator.albedo_soil(array_albedo[i], array_fv[i])
        array_emis_soil[i] = calculator.emis_soil(array_emis[i], array_fv[i])
        array_Ts_out[i] = calculator.TS_trans(array_LST[i], array_Ta[i], array_fv[i])
        # array_Ls[i, j] = calculator.Ls(array_emis_soil[i, j], array_Ts_out[i, j])
        array_Ls[i] = calculator.Ls(array_emis_soil[i], array_Ts_out[i])
        array_Rns[i] = calculator.Rns(array_albedo_soil[i], array_DSWrad[i], array_LAI[i], array_DLWrad[i], array_Lv[i], array_Ls[i])
        array_Rnv[i] = calculator.Rnv(array_DSWrad[i], array_LAI[i], array_DLWrad[i], array_Lv[i], array_Ls[i])
        array_Gs[i] = calculator.G_soil(array_Rns[i])
        # resistence
        r_vw = 100 / array_LAI[i]
        r_vd = 2000
        array_rvw[i] = r_vw
        array_rvd[i] = r_vd
        # initial status
        PSIm = 0
        PSIh = 0
        r_as0 = calculator.r_as(array_windspeed[i], PSIm, PSIh)
        r_av0 = calculator.r_av(array_veghgt[i], array_windspeed[i], PSIm, PSIh)
        Tsd0, Tsw0, Tvd0, Tvw0, PLEs0, PLEv0, LEs0, LEv0, LEall0 = calculator.LE_cal(array_fv[i], array_LST[i], array_Rns[i], array_Rnv[i], array_Gs[i], array_Ta[i], array_vpd[i], array_psy[i], array_sswvp[i], r_as0, r_av0, r_vd, r_vw)
            # iterate for stable resistence
        while True:
            H = calculator.Sens_HE(array_LST[i], array_Ta[i], r_av0, array_LAI[i])
            ux = calculator.friction_velocity(array_windspeed[i], array_veghgt[i], PSIm)
            L = calculator.L_cons(array_Ta[i], ux, H)
            PSIm, PSIh = calculator.PSI(array_veghgt[i], L)
            r_as = calculator.r_as(array_windspeed[i], PSIm, PSIh)
            r_av = calculator.r_av(array_veghgt[i], array_windspeed[i], PSIm, PSIh)
            if abs(r_av / r_av0) > 3:
                r_av = r_av0
                r_as = r_as0
            if abs(r_av0 - r_av) >= 1:
                r_as0 = r_as
                r_av0 = r_av
            else:
                break
        Tsdx, Tswx, Tvdx, Tvwx, PLEsx, PLEvx, LEsx, LEvx, LEallx = calculator.LE_cal(array_fv[i], array_LST[i], array_Rns[i], array_Rnv[i],array_Gs[i], array_Ta[i],array_vpd[i], array_psy[i], array_sswvp[i], r_as, r_av, r_vd, r_vw)
        if LEall0 <= LEallx:
            array_Tsd[i] = Tsd0
            array_Tsw[i] = Tsw0
            array_Tvd[i] = Tvd0
            array_Tvw[i] = Tvw0
            array_ras[i] = r_as0
            array_rav[i] = r_av0
            array_PLEs[i] = PLEs0
            array_PLEv[i] = PLEv0
            array_LEs[i] = LEs0
            array_LEv[i] = LEv0
            array_LEall[i] = LEall0
        else:
            array_Tsd[i] = Tsdx
            array_Tsw[i] = Tswx
            array_Tvd[i] = Tvdx
            array_Tvw[i] = Tvwx
            array_ras[i] = r_as
            array_rav[i] = r_av
            array_PLEs[i] = PLEsx
            array_PLEv[i] = PLEvx
            array_LEs[i] = LEsx
            array_LEv[i] = LEvx
            array_LEall[i] = LEallx
        array_Tsd0[i] = Tsd0
        array_Tsw0[i] = Tsw0
        array_Tvd0[i] = Tvd0
        array_Tvw0[i] = Tvw0
        array_ras0[i] = r_as0
        array_rav0[i] = r_av0
        array_PLEs0[i] = PLEs0
        array_PLEv0[i] = PLEv0
        array_LEs0[i] = LEs0
        array_LEv0[i] = LEv0
        array_LEall0[i] = LEall0
        array_Tsdx[i] = Tsdx
        array_Tswx[i] = Tswx
        array_Tvdx[i] = Tvdx
        array_Tvwx[i] = Tvwx
        array_rasx[i] = r_as
        array_ravx[i] = r_av
        array_PLEsx[i] = PLEsx
        array_PLEvx[i] = PLEvx
        array_LEsx[i] = LEsx
        array_LEvx[i] = LEvx
        array_LEallx[i] = LEallx
    # merge the arrays to a dataframe
    data_out = pd.DataFrame({'veghgt': array_veghgt, 'albedo_soil': array_albedo_soil, 'emis_air': array_emis_air, 'emis_soil': array_emis_soil,'wvp': array_wvp, 'swvp': array_swvp, 'sswvp': array_sswvp, 'psy_cons': array_psy, 'Lv': array_Lv,'Ls': array_Ls, 'Gs': array_Gs, 'Rns': array_Rns, 'Rnv': array_Rnv, 'r_vw': array_rvw, 'r_vd': array_rvd, 'Ts_out': array_Ts_out, 'Tsd0': array_Tsd0, 'Tvd0': array_Tvd0, 'Tsw0': array_Tsw0, 'Tvw0':array_Tvw0, 'r_as0': array_ras0, 'r_av0': array_rav0, 'PLEs0': array_PLEs0, 'PLEv0': array_PLEv0, 'LEv0': array_LEv0, 'LEs0': array_LEs0, 'LEall0': array_LEall0,'Tsdx': array_Tsdx, 'Tvdx': array_Tvdx, 'Tswx': array_Tswx, 'Tvwx':array_Tvwx, 'r_asx': array_rasx, 'r_avx': array_ravx, 'PLEsx': array_PLEsx, 'PLEvx': array_PLEvx, 'LEvx': array_LEvx, 'LEsx': array_LEsx, 'LEallx': array_LEallx, 'Tsd': array_Tsd, 'Tvd': array_Tvd, 'Tsw': array_Tsw, 'Tvw':array_Tvw, 'LEv': array_LEv, 'LEs': array_LEs, 'LEall': array_LEall})
    return data_out

def generate_ESVEP_para_all(data):
    #cdl, crop type
    cdl = data.CDL.values
    # read array from data
    array_DSWrad = data.DSWrad.values
    array_DLWrad = data.DLWrad.values
    array_ULWrad = data.ULWrad.values
    array_Pres = data.Pres.values
    array_rh = data.rh.values
    array_windspeed = data.windspeed.values
    array_Ta = data.Ta.values
    array_Tamax = data.Ta_max.values
    array_Tamin = data.Ta_min.values
    array_LAI = data.LAI.values
    array_NDVI = data.NDVI.values
    array_albedo = data.albedo.values
    array_emis = data.emis.values
    array_fv = data.fv.values
    array_LST = data.LST.values
    array_agdd = data.AGDD.values
    # shape of the array
    profile_size = array_Ta.shape
    # output parameters using only remote sensing data
    array_veghgt = array_Ta - array_Ta
    array_albedo_soil = array_Ta - array_Ta
    array_emis_soil = array_Ta - array_Ta
    array_wvp = array_Ta - array_Ta
    array_swvp = array_Ta - array_Ta
    array_sswvp = array_Ta - array_Ta
    array_vpd = array_Ta - array_Ta
    array_emis_air = array_Ta - array_Ta
    # array_Lsky = array_ta - array_ta
    array_psy = array_Ta - array_Ta
    array_Lv = array_Ta - array_Ta
    array_Ts_out = array_Ta - array_Ta
    array_Ls = array_Ta - array_Ta
    array_Rns = array_Ta - array_Ta
    array_Rnv = array_Ta - array_Ta
    array_Gs = array_Ta - array_Ta
    array_rvw = array_Ta - array_Ta
    array_rvd = array_Ta - array_Ta
    array_ras = array_Ta - array_Ta
    array_rav = array_Ta - array_Ta
    array_Tsd = array_Ta - array_Ta
    array_Tvd = array_Ta - array_Ta
    array_Tsw = array_Ta - array_Ta
    array_Tvw = array_Ta - array_Ta
    array_PLEv = array_Ta - array_Ta
    array_PLEs = array_Ta - array_Ta
    array_LEv = array_Ta - array_Ta
    array_LEs = array_Ta - array_Ta
    array_LEall = array_Ta - array_Ta
    array_ras0 = array_Ta - array_Ta
    array_rav0 = array_Ta - array_Ta
    array_Tsd0 = array_Ta - array_Ta
    array_Tvd0 = array_Ta - array_Ta
    array_Tsw0 = array_Ta - array_Ta
    array_Tvw0 = array_Ta - array_Ta
    array_PLEv0 = array_Ta - array_Ta
    array_PLEs0 = array_Ta - array_Ta
    array_LEv0 = array_Ta - array_Ta
    array_LEs0 = array_Ta - array_Ta
    array_LEall0 = array_Ta - array_Ta
    array_rasx = array_Ta - array_Ta
    array_ravx = array_Ta - array_Ta
    array_Tsdx = array_Ta - array_Ta
    array_Tvdx = array_Ta - array_Ta
    array_Tswx = array_Ta - array_Ta
    array_Tvwx = array_Ta - array_Ta
    array_PLEvx = array_Ta - array_Ta
    array_PLEsx = array_Ta - array_Ta
    array_LEvx = array_Ta - array_Ta
    array_LEsx = array_Ta - array_Ta
    array_LEallx = array_Ta - array_Ta
    for i in range(profile_size[0]):
        # bad value of SR 0 or -1
        if array_Ta[i] == 0:
            continue
        elif array_LST[i] == 0:
            continue
        elif array_LST[i] < array_Ta[i]:
                array_LST[i] = array_Ta[i] + 0.01
        # calculate vegetation height
        array_veghgt[i] = calculator.vegetation_height(array_agdd[i], cdl[i])
        # mete parameter calculation
        array_swvp[i] = calculator.swvp(array_Ta[i])
        array_sswvp[i] = calculator.sswvp(array_Ta[i])
        array_wvp[i] = calculator.wvp(array_swvp[i], array_rh[i])
        array_vpd[i] = array_swvp[i] - array_wvp[i]
        array_emis_air[i] = calculator.emis_air(array_Ta[i], array_wvp[i])
        # array_Lsky[i, j] = calculator.Lsky(array_ta[i, j], array_emis_air[i, j])
        array_psy[i] = calculator.psy_cons(array_Ta[i])
        array_Lv[i] = calculator.Lv(array_Ta[i])
        # calculate albedo, NDVI fv and emis_soil
        array_albedo_soil[i] = calculator.albedo_soil(array_albedo[i], array_fv[i])
        array_emis_soil[i] = calculator.emis_soil(array_emis[i], array_fv[i])
        array_Ts_out[i] = calculator.TS_trans(array_LST[i], array_Ta[i], array_fv[i])
        # array_Ls[i, j] = calculator.Ls(array_emis_soil[i, j], array_Ts_out[i, j])
        array_Ls[i] = calculator.Ls(array_emis_soil[i], array_Ts_out[i])
        array_Rns[i] = calculator.Rns(array_albedo_soil[i], array_DSWrad[i], array_LAI[i], array_DLWrad[i], array_Lv[i], array_Ls[i])
        array_Rnv[i] = calculator.Rnv(array_DSWrad[i], array_LAI[i], array_DLWrad[i], array_Lv[i], array_Ls[i])
        array_Gs[i] = calculator.G_soil(array_Rns[i])
        # resistence
        r_vw = 100 / array_LAI[i]
        r_vd = 2000
        array_rvw[i] = r_vw
        array_rvd[i] = r_vd
        # initial status
        PSIm = 0
        PSIh = 0
        r_as0 = calculator.r_as(array_windspeed[i], PSIm, PSIh)
        r_av0 = calculator.r_av(array_veghgt[i], array_windspeed[i], PSIm, PSIh)
        Tsd0, Tsw0, Tvd0, Tvw0, PLEs0, PLEv0, LEs0, LEv0, LEall0 = calculator.LE_cal(array_fv[i], array_LST[i], array_Rns[i], array_Rnv[i], array_Gs[i], array_Ta[i], array_vpd[i], array_psy[i], array_sswvp[i], r_as0, r_av0, r_vd, r_vw)
            # iterate for stable resistence
        while True:
            H = calculator.Sens_HE(array_LST[i], array_Ta[i], r_av0, array_LAI[i])
            ux = calculator.friction_velocity(array_windspeed[i], array_veghgt[i], PSIm)
            L = calculator.L_cons(array_Ta[i], ux, H)
            PSIm, PSIh = calculator.PSI(array_veghgt[i], L)
            r_as = calculator.r_as(array_windspeed[i], PSIm, PSIh)
            r_av = calculator.r_av(array_veghgt[i], array_windspeed[i], PSIm, PSIh)
            if r_av0 == 0:
                break
            elif abs(r_av / r_av0) > 3:
                r_av = r_av0
                r_as = r_as0
            elif abs(r_av0 - r_av) >= 1:
                r_as0 = r_as
                r_av0 = r_av
            else:
                break
        Tsdx, Tswx, Tvdx, Tvwx, PLEsx, PLEvx, LEsx, LEvx, LEallx = calculator.LE_cal(array_fv[i], array_LST[i], array_Rns[i], array_Rnv[i],array_Gs[i], array_Ta[i],array_vpd[i], array_psy[i], array_sswvp[i], r_as, r_av, r_vd, r_vw)
        if LEall0 <= LEallx:
            array_Tsd[i] = Tsd0
            array_Tsw[i] = Tsw0
            array_Tvd[i] = Tvd0
            array_Tvw[i] = Tvw0
            array_ras[i] = r_as0
            array_rav[i] = r_av0
            array_PLEs[i] = PLEs0
            array_PLEv[i] = PLEv0
            array_LEs[i] = LEs0
            array_LEv[i] = LEv0
            array_LEall[i] = LEall0
        else:
            array_Tsd[i] = Tsdx
            array_Tsw[i] = Tswx
            array_Tvd[i] = Tvdx
            array_Tvw[i] = Tvwx
            array_ras[i] = r_as
            array_rav[i] = r_av
            array_PLEs[i] = PLEsx
            array_PLEv[i] = PLEvx
            array_LEs[i] = LEsx
            array_LEv[i] = LEvx
            array_LEall[i] = LEallx
        array_Tsd0[i] = Tsd0
        array_Tsw0[i] = Tsw0
        array_Tvd0[i] = Tvd0
        array_Tvw0[i] = Tvw0
        array_ras0[i] = r_as0
        array_rav0[i] = r_av0
        array_PLEs0[i] = PLEs0
        array_PLEv0[i] = PLEv0
        array_LEs0[i] = LEs0
        array_LEv0[i] = LEv0
        array_LEall0[i] = LEall0
        array_Tsdx[i] = Tsdx
        array_Tswx[i] = Tswx
        array_Tvdx[i] = Tvdx
        array_Tvwx[i] = Tvwx
        array_rasx[i] = r_as
        array_ravx[i] = r_av
        array_PLEsx[i] = PLEsx
        array_PLEvx[i] = PLEvx
        array_LEsx[i] = LEsx
        array_LEvx[i] = LEvx
        array_LEallx[i] = LEallx
    # merge the arrays to a dataframe
    data_out = pd.DataFrame({'veghgt': array_veghgt, 'albedo_soil': array_albedo_soil, 'emis_air': array_emis_air, 'emis_soil': array_emis_soil,'wvp': array_wvp, 'swvp': array_swvp, 'sswvp': array_sswvp, 'psy_cons': array_psy, 'Lv': array_Lv,'Ls': array_Ls, 'Gs': array_Gs, 'Rns': array_Rns, 'Rnv': array_Rnv, 'r_vw': array_rvw, 'r_vd': array_rvd, 'Ts_out': array_Ts_out, 'Tsd0': array_Tsd0, 'Tvd0': array_Tvd0, 'Tsw0': array_Tsw0, 'Tvw0':array_Tvw0, 'r_as0': array_ras0, 'r_av0': array_rav0, 'PLEs0': array_PLEs0, 'PLEv0': array_PLEv0, 'LEv0': array_LEv0, 'LEs0': array_LEs0, 'LEall0': array_LEall0,'Tsdx': array_Tsdx, 'Tvdx': array_Tvdx, 'Tswx': array_Tswx, 'Tvwx':array_Tvwx, 'r_asx': array_rasx, 'r_avx': array_ravx, 'PLEsx': array_PLEsx, 'PLEvx': array_PLEvx, 'LEvx': array_LEvx, 'LEsx': array_LEsx, 'LEallx': array_LEallx, 'Tsd': array_Tsd, 'Tvd': array_Tvd, 'Tsw': array_Tsw, 'Tvw':array_Tvw, 'LEv': array_LEv, 'LEs': array_LEs, 'LEall': array_LEall})
    return data_out

def generate_PM_para(data):
    #calculate the ET time series of a given series
    cdl = data.CDL.values
    # read array from data
    array_DSWrad = data.DSWrad.values
    array_DLWrad = data.DLWrad.values
    #array_ULWrad = data.ULWrad.values
    array_Pres = data.Pres.values
    array_rh = data.rh.values
    array_windspeed = data.windspeed.values
    array_Ta = data.Ta.values
    array_Tamax = data.Ta_max.values
    array_Tamin = data.Ta_min.values
    array_LAI = data.LAI.values
    array_NDVI = data.NDVI.values
    array_albedo = data.albedo.values
    #array_emis = data.emis.values
    array_fv = data.fv.values
    #array_LST = data.LST.values
    array_agdd = data.AGDD.values
    # shape of the array
    profile_size = array_Ta.shape
    # output parameters using only remote sensing data
    array_veghgt = array_Ta - array_Ta
    array_wvp = array_Ta - array_Ta
    array_swvp = array_Ta - array_Ta
    array_sswvp = array_Ta - array_Ta
    array_vpd = array_Ta - array_Ta
    array_psy = array_Ta - array_Ta
    array_Lv = array_Ta - array_Ta
    array_Rn_cloud = array_Ta - array_Ta
    array_Gs = array_Ta - array_Ta
    array_Rn_short = array_Ta - array_Ta
    array_Rn_long = array_Ta - array_Ta
    array_ra_cloud = array_Ta - array_Ta
    array_rs_cloud = array_Ta - array_Ta
    array_LE_cloud = array_Ta - array_Ta
    #read input parameters from the tif files
    for i in range(profile_size[0]):
        # calculate vegetation height
        array_veghgt[i] = calculator.vegetation_height(array_agdd[i], cdl[i])
        # mete parameter calculation
        array_swvp[i] = calculator.swvp(array_Ta[i])
        array_sswvp[i] = calculator.sswvp(array_Ta[i])
        array_wvp[i] = calculator.wvp(array_swvp[i], array_rh[i])
        array_vpd[i] = array_swvp[i] - array_wvp[i]
        array_psy[i] = calculator.psy_cons(array_Ta[i])
        array_Lv[i] = calculator.Lv(array_Ta[i])
        array_Rn_short[i], array_Rn_long[i], array_Rn_cloud[i], array_Gs[i] = calculator.R_net_radiation_cloud(array_albedo[i], array_DSWrad[i], array_fv[i])
        array_ra_cloud[i], array_rs_cloud[i] = calculator.resis_cloud(array_veghgt[i], array_windspeed[i])
        array_LE_cloud[i] = calculator.LE_cloud(array_Rn_cloud[i], array_Gs[i], array_sswvp[i], array_vpd[i], array_psy[i], array_rs_cloud[i], array_ra_cloud[i])
        data_out = pd.DataFrame({'veghgt': array_veghgt, 'wvp': array_wvp, 'swvp': array_swvp, 'sswvp': array_sswvp,'psy_cons': array_psy, 'Lv': array_Lv, 'Rn_cloud': array_Rn_cloud, 'Gs': array_Gs,'Rn_short': array_Rn_short, 'Rn_long': array_Rn_long, 'ra_cloud': array_ra_cloud,'rs_cloud': array_rs_cloud, 'LE_cloud': array_LE_cloud})
    return data_out

def ETtemp2daily(df_temp):
    list_DOY = df_temp['DOY']
    list_ET_temp = df_temp['AETH']
    length = len(list_DOY)
    list_ET_daily = []
    for doy_i in range(0,length):
        doy = list_DOY[doy_i]
        if doy > 200 and doy < 300:
            reduce_proxy = (doy-200)/25
            ET_daily_temp = (8.413 - reduce_proxy) * list_ET_temp[doy_i] + 0.4229
            list_ET_daily.append(ET_daily_temp)
        else:
            ET_daily_temp = list_ET_temp[doy_i] * 8.413 + 0.4229
            list_ET_daily.append(ET_daily_temp)
    return list_ET_daily

def ETtemp2daily_array(AETH, doy):
    if int(doy) > 200 and int(doy) < 300:
        reduce_proxy = (int(doy) - 200) / 25
        AETD = (8.413 - reduce_proxy) * AETH + 0.4229
    else:
        AETD = AETH * 8.413 + 0.4229
    return AETD

def calculate_ET_clear_profile(use_path, record_path, lon, lat, starttime, endtime, planttime, cdl):
    #calculate the ET time series of a given series
    year_start = starttime[0:4]
    year_end = endtime[0:4]
    year_plant = planttime[0:4]
    doy_start = date2doy(int(year_start), int(starttime[4:6]), int(starttime[6:]))
    doy_end = date2doy(int(year_end), int(endtime[4:6]), int(endtime[6:]))
    doy_plant = date2doy(int(year_plant), int(planttime[4:6]), int(planttime[6:]))

    # start year, end year or plant year not in the same year means they are not of the same growing season
    if year_start != year_end or year_start != year_plant:
        return -1

    folder_names = glob.glob(use_path + '*')
    folder_names.sort()
    RS_NDVI_names = glob.glob(record_path + '*NDVI*')
    RS_NDVI_names.sort()
    start_index_str = glob.glob(record_path + year_start + str(doy_start).zfill(3) + '_NDVI*')
    end_index_str = glob.glob(record_path + year_end + str(doy_end).zfill(3) + '_NDVI*')
    plant_index_str = glob.glob(record_path + year_plant + str(doy_plant).zfill(3) + '_NDVI*')

    # the start/plant date is not valid
    if start_index_str == [] or plant_index_str ==[]:
        return -2
    if end_index_str == []:
        RS_NDVI_names_cy = glob.glob(record_path + year_start + '*NDVI*')
        RS_NDVI_names_cy.sort()
        end_index_str = [RS_NDVI_names_cy[-1]]

    #get the index of start/plant/end in the datalist
    start_index = RS_NDVI_names.index(start_index_str[0])
    end_index = RS_NDVI_names.index(end_index_str[0])
    plant_index = RS_NDVI_names.index(plant_index_str[0])

    #generate the original data df
    data_DOY = []
    data_DSWrad = []
    data_DLWrad = []
    data_ULWrad = []
    data_Pres = []
    data_rh = []
    data_windspeed = []
    data_Ta = []
    data_Tamax = []
    data_Tamin = []
    data_LAI = []
    data_NDVI = []
    data_albedo = []
    data_emis = []
    data_fv = []
    data_LST = []
    data_agdd = []
    data_CDL = []
    # list to record the time
    time_list = []
    cycle_count = 0
    #agdd start
    temp_file_name = glob.glob(record_path + year_start + str(doy_plant).zfill(3) + '_AGDD*')
    start_AGDD = get_pixel_value([lon], [lat], temp_file_name[0])

    for i in range(start_index,end_index+1):
        # get the time from filename and add the time to time list
        temp_folder_name = folder_names[i]
        doy = temp_folder_name[-3:]
        mmdd = JulianDate_to_MMDD(year_start, doy)
        time_list.append(year_start + mmdd)
        #DOY
        data_DOY = np.r_[data_DOY, int(doy)]
        #CDL
        data_CDL = np.r_[data_CDL, cdl]
        # read the data and add data to data_read array
        #NDVI
        temp_file_name = glob.glob(temp_folder_name + '/*NDVI*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_NDVI = np.r_[data_NDVI, temp_value]
        #LAI
        temp_file_name = glob.glob(record_path + year_start + doy + '_LAI*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_LAI = np.r_[data_LAI, temp_value]
        #albedo
        temp_file_name = glob.glob(temp_folder_name + '/*albedo*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_albedo = np.r_[data_albedo, temp_value]
        #emis
        temp_file_name = glob.glob(temp_folder_name + '/*emis*')
        if len(temp_file_name):
            temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        else:
            temp_value = [0]
        data_emis = np.r_[data_emis, temp_value]
        #LST
        temp_file_name = glob.glob(temp_folder_name + '/*LST*')
        if len(temp_file_name):
            temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        else:
            temp_value = [0]
        data_LST = np.r_[data_LST, temp_value]
        #fv
        temp_file_name = glob.glob(temp_folder_name + '/*fv*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_fv = np.r_[data_fv, temp_value]
        #Ta
        temp_file_name = glob.glob(temp_folder_name + '/*Tah_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_Ta = np.r_[data_Ta, temp_value]
        #DSWrad
        temp_file_name = glob.glob(temp_folder_name + '/*DSWradh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_DSWrad = np.r_[data_DSWrad, temp_value]
        #DLWrad
        temp_file_name = glob.glob(temp_folder_name + '/*DLWradh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_DLWrad = np.r_[data_DLWrad, temp_value]
        #data_ULWrad
        temp_file_name = glob.glob(temp_folder_name + '/*ULWradh_T23*')
        if len(temp_file_name):
            temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        else:
            temp_value = [0]
        data_ULWrad = np.r_[data_ULWrad, temp_value]
        #data_Pres
        temp_file_name = glob.glob(temp_folder_name + '/*Presh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_Pres = np.r_[data_Pres, temp_value]
        #rh
        temp_file_name = glob.glob(temp_folder_name + '/*Relahmdyh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_rh = np.r_[data_rh, temp_value]
        #windspeed
        temp_file_name = glob.glob(temp_folder_name + '/*windspeedh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_windspeed = np.r_[data_windspeed, temp_value]
        #Tamax
        temp_file_name = glob.glob(temp_folder_name + '/*Tah_maxD*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_Tamax = np.r_[data_Tamax, temp_value]
        #Tamin
        temp_file_name = glob.glob(temp_folder_name + '/*Tah_minD*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_Tamin = np.r_[data_Tamin, temp_value]
        #AGDD
        temp_file_name = glob.glob(record_path + year_start + doy + '_AGDD*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_agdd = np.r_[data_agdd, [temp_value[0] - start_AGDD[0]]]
        cycle_count = cycle_count + 1
    # generate the df
    time_x = {'DOY': data_DOY}
    df = pd.DataFrame(time_x)
    df["DSWrad"] = data_DSWrad
    df["DLWrad"] = data_DLWrad
    df["ULWrad"] = data_ULWrad
    df["Pres"] = data_Pres
    df["rh"] = data_rh
    df["windspeed"] = data_windspeed
    df["Ta"] = data_Ta
    df["Ta_max"] = data_Tamax
    df["Ta_min"] = data_Tamin
    df["LAI"] = data_LAI
    df["NDVI"] = data_NDVI
    df["albedo"] = data_albedo
    df["emis"] = data_emis
    df["fv"] = data_fv
    df["LST"] = data_LST
    df["CDL"] = data_CDL
    df["AGDD"] = data_agdd

    #generate ESVEP parameters
    df_ESVEP = generate_ESVEP_para(df)
    #generate training records
    df_use = pd.concat([df, df_ESVEP], axis=1)
    df_use.fillna(0, inplace=True)
    x = uuid.uuid4()
    temp_path = '/home/phao/Watersmart_2020/ET&SM_training/'
    training_record_name = temp_path + str(x) + '_ET_calculation_clear.csv'
    df_use.to_csv(training_record_name, index=False, sep=',')

    #read training samples
    train_clear_file = record_path + 'ET_train_clear.csv'
    #training data for clear condition
    train_clear_data = pd.read_csv(train_clear_file)
    train_clear_features = train_clear_data.drop(['LE_CORR'], axis=1)
    train_clear_targets = train_clear_data['LE_CORR']
    #train rf model for clear-condition
    rf_clear_model = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_clear_model.fit(train_clear_features, train_clear_targets)
    array_LE_out = rf_clear_model.predict(df_use)
    array_AETH = 0.408 * array_LE_out * 3600 / 1000000
    df_temp = pd.DataFrame(time_x)
    df_temp["AETH"] = array_AETH
    #array_AETDE = array_AETH * 8.413 + 0.4229
    list_AETDE = ETtemp2daily(df_temp)
    index_NDVI_del = np.where(data_NDVI == 0)
    index_LST_del = np.where(data_LST == 0)
    index_del = np.union1d(index_NDVI_del, index_LST_del)
    del_i = 0
    for index in index_del:
        list_AETDE.remove(list_AETDE[index - del_i])
        time_list.remove(time_list[index - del_i])
        del_i = del_i + 1

    data_ET_out = pd.DataFrame({'Date': time_list, 'daily_ET(mm)': list_AETDE})
    ET_clear_record_name = temp_path + str(x) + '_ET_calculation_clear_result.csv'
    data_ET_out.to_csv(ET_clear_record_name, index=False, sep=',')
    return data_ET_out

def calculate_ET_clear_profile0(use_path, record_path, lon, lat, starttime, endtime, planttime, cdl):
    #calculate the ET time series of a given series
    year_start = starttime[0:4]
    year_end = endtime[0:4]
    year_plant = planttime[0:4]
    doy_start = date2doy(int(year_start), int(starttime[4:6]), int(starttime[6:]))
    doy_end = date2doy(int(year_end), int(endtime[4:6]), int(endtime[6:]))
    doy_plant = date2doy(int(year_plant), int(planttime[4:6]), int(planttime[6:]))

    # start year, end year or plant year not in the same year means they are not of the same growing season
    if year_start != year_end or year_start != year_plant:
        return -1

    folder_names = glob.glob(use_path + '*')
    folder_names.sort()
    RS_NDVI_names = glob.glob(record_path + '*NDVI*')
    RS_NDVI_names.sort()
    start_index_str = glob.glob(record_path + year_start + str(doy_start).zfill(3) + '_NDVI*')
    end_index_str = glob.glob(record_path + year_end + str(doy_end).zfill(3) + '_NDVI*')
    plant_index_str = glob.glob(record_path + year_plant + str(doy_plant).zfill(3) + '_NDVI*')

    # the start/plant date is not valid
    if start_index_str == [] or plant_index_str ==[]:
        return -2
    if end_index_str == []:
        RS_NDVI_names_cy = glob.glob(record_path + year_start + '*NDVI*')
        RS_NDVI_names_cy.sort()
        end_index_str = [RS_NDVI_names_cy[-1]]

    #get the index of start/plant/end in the datalist
    start_index = RS_NDVI_names.index(start_index_str[0])
    end_index = RS_NDVI_names.index(end_index_str[0])
    plant_index = RS_NDVI_names.index(plant_index_str[0])

    #generate the original data df
    data_DOY = []
    data_DSWrad = []
    data_DLWrad = []
    data_ULWrad = []
    data_Pres = []
    data_rh = []
    data_windspeed = []
    data_Ta = []
    data_Tamax = []
    data_Tamin = []
    data_LAI = []
    data_NDVI = []
    data_albedo = []
    data_emis = []
    data_fv = []
    data_LST = []
    data_agdd = []
    data_CDL = []
    # list to record the time
    time_list = []
    cycle_count = 0
    #agdd start
    temp_file_name = glob.glob(record_path + year_start + str(doy_plant).zfill(3) + '_AGDD*')
    start_AGDD = get_pixel_value([lon], [lat], temp_file_name[0])

    for i in range(start_index,end_index+1):
        # get the time from filename and add the time to time list
        temp_folder_name = folder_names[i]
        doy = temp_folder_name[-3:]
        mmdd = JulianDate_to_MMDD(year_start, doy)
        time_list.append(year_start + mmdd)
        #DOY
        data_DOY = np.r_[data_DOY, int(doy)]
        #CDL
        data_CDL = np.r_[data_CDL, cdl]
        # read the data and add data to data_read array
        #NDVI
        temp_file_name = glob.glob(temp_folder_name + '/*NDVI*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_NDVI = np.r_[data_NDVI, temp_value]
        #LAI
        temp_file_name = glob.glob(record_path + year_start + doy + '_LAI*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_LAI = np.r_[data_LAI, temp_value]
        #albedo
        temp_file_name = glob.glob(temp_folder_name + '/*albedo*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_albedo = np.r_[data_albedo, temp_value]
        #emis
        temp_file_name = glob.glob(temp_folder_name + '/*emis*')
        if len(temp_file_name):
            temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        else:
            temp_value = [0]
        data_emis = np.r_[data_emis, temp_value]
        #LST
        temp_file_name = glob.glob(temp_folder_name + '/*LST*')
        if len(temp_file_name):
            temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        else:
            temp_value = [0]
        data_LST = np.r_[data_LST, temp_value]
        #fv
        temp_file_name = glob.glob(temp_folder_name + '/*fv*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_fv = np.r_[data_fv, temp_value]
        #Ta
        temp_file_name = glob.glob(temp_folder_name + '/*Tah_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_Ta = np.r_[data_Ta, temp_value]
        #DSWrad
        temp_file_name = glob.glob(temp_folder_name + '/*DSWradh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_DSWrad = np.r_[data_DSWrad, temp_value]
        #DLWrad
        temp_file_name = glob.glob(temp_folder_name + '/*DLWradh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_DLWrad = np.r_[data_DLWrad, temp_value]
        #data_ULWrad
        temp_file_name = glob.glob(temp_folder_name + '/*ULWradh_T23*')
        if len(temp_file_name):
            temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        else:
            temp_value = [0]
        data_ULWrad = np.r_[data_ULWrad, temp_value]
        #data_Pres
        temp_file_name = glob.glob(temp_folder_name + '/*Presh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_Pres = np.r_[data_Pres, temp_value]
        #rh
        temp_file_name = glob.glob(temp_folder_name + '/*Relahmdyh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_rh = np.r_[data_rh, temp_value]
        #windspeed
        temp_file_name = glob.glob(temp_folder_name + '/*windspeedh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_windspeed = np.r_[data_windspeed, temp_value]
        #Tamax
        temp_file_name = glob.glob(temp_folder_name + '/*Tah_maxD*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_Tamax = np.r_[data_Tamax, temp_value]
        #Tamin
        temp_file_name = glob.glob(temp_folder_name + '/*Tah_minD*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_Tamin = np.r_[data_Tamin, temp_value]
        #AGDD
        temp_file_name = glob.glob(record_path + year_start + doy + '_AGDD*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_agdd = np.r_[data_agdd, [temp_value[0] - start_AGDD[0]]]
        cycle_count = cycle_count + 1
    # generate the df
    time_x = {'DOY': data_DOY}
    df = pd.DataFrame(time_x)
    df["DSWrad"] = data_DSWrad
    df["DLWrad"] = data_DLWrad
    df["ULWrad"] = data_ULWrad
    df["Pres"] = data_Pres
    df["rh"] = data_rh
    df["windspeed"] = data_windspeed
    df["Ta"] = data_Ta
    df["Ta_max"] = data_Tamax
    df["Ta_min"] = data_Tamin
    df["LAI"] = data_LAI
    df["NDVI"] = data_NDVI
    df["albedo"] = data_albedo
    df["emis"] = data_emis
    df["fv"] = data_fv
    df["LST"] = data_LST
    df["CDL"] = data_CDL
    df["AGDD"] = data_agdd

    #generate ESVEP parameters
    df_ESVEP = generate_ESVEP_para(df)
    #generate training records
    df_use = pd.concat([df, df_ESVEP], axis=1)
    df_use.fillna(0, inplace=True)
    x = uuid.uuid4()
    temp_path = '/home/phao/Watersmart_2020/ET&SM_training/'
    training_record_name = temp_path + str(x) + '_ET_calculation_clear.csv'
    df_use.to_csv(training_record_name, index=False, sep=',')

    #read training samples
    train_clear_file = record_path + 'ET_train_clear.csv'
    #training data for clear condition
    train_clear_data = pd.read_csv(train_clear_file)
    train_clear_features = train_clear_data.drop(['LE_CORR'], axis=1)
    train_clear_targets = train_clear_data['LE_CORR']
    #train rf model for clear-condition
    rf_clear_model = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_clear_model.fit(train_clear_features, train_clear_targets)
    array_LE_out = rf_clear_model.predict(df_use)
    array_AETH = 0.408 * array_LE_out * 3600 / 1000000
    df_temp = pd.DataFrame(time_x)
    df_temp["AETH"] = array_AETH
    #array_AETDE = array_AETH * 8.413 + 0.4229
    list_AETDE = ETtemp2daily(df_temp)
    index_NDVI_del = np.where(data_NDVI == 0)
    index_LST_del = np.where(data_LST == 0)
    index_del = np.union1d(index_NDVI_del, index_LST_del)
    del_i = 0
    #for index in index_del:
    #    list_AETDE.remove(list_AETDE[index - del_i])
    #    time_list.remove(time_list[index - del_i])
    #    del_i = del_i + 1

    data_ET_out = pd.DataFrame({'Date': time_list, 'daily_ET(mm)': list_AETDE})
    ET_clear_record_name = temp_path + str(x) + '_ET_calculation_clear_result.csv'
    data_ET_out.to_csv(ET_clear_record_name, index=False, sep=',')
    return data_ET_out

def calculate_ET_cloud_profile(use_path, record_path, lon, lat, starttime, endtime, planttime, cdl):
    #calculate the ET time series of a given series
    year_start = starttime[0:4]
    year_end = endtime[0:4]
    year_plant = planttime[0:4]
    doy_start = date2doy(int(year_start), int(starttime[4:6]), int(starttime[6:]))
    doy_plant = date2doy(int(year_plant), int(planttime[4:6]), int(planttime[6:]))
    doy_end = date2doy(int(year_end), int(endtime[4:6]), int(endtime[6:]))

    # start year, end year or plant year not in the same year means they are not of the same growing season
    if year_start != year_end or year_start != year_plant:
        return -1

    folder_names = glob.glob(use_path + '*')
    folder_names.sort()
    RS_NDVI_names = glob.glob(record_path + '*NDVI*')
    RS_NDVI_names.sort()
    start_index_str = glob.glob(record_path + year_start + str(doy_start).zfill(3) + '_NDVI*')
    plant_index_str = glob.glob(record_path + year_plant + str(doy_plant).zfill(3) + '_NDVI*')
    end_RS_index_str = glob.glob(record_path + year_end + str(doy_end).zfill(3) + '_NDVI*')
    end_MET_index_str = glob.glob(use_path + year_end + str(doy_end).zfill(3))

    # the start/plant date is not valid
    if start_index_str == [] or plant_index_str ==[]:
        return -2
    if end_MET_index_str == []:
        MET_names_cy = glob.glob(use_path + year_start + '*')
        MET_names_cy.sort()
        RS_NDVI_names_cy = glob.glob(record_path + year_start + '*NDVI*')
        RS_NDVI_names_cy.sort()
        end_MET_index_str = [MET_names_cy[-1]]
        end_RS_index_str = [RS_NDVI_names_cy[-1]]
    elif end_RS_index_str == []:
        RS_NDVI_names_cy = glob.glob(record_path + year_start + '*NDVI*')
        RS_NDVI_names_cy.sort()
        end_RS_index_str = [RS_NDVI_names_cy[-1]]

    #get the index of start/plant/end in the datalist
    start_index = RS_NDVI_names.index(start_index_str[0])
    plant_index = RS_NDVI_names.index(plant_index_str[0])
    end_index_RS = RS_NDVI_names.index(end_RS_index_str[0])
    end_index_MET = folder_names.index(end_MET_index_str[0])

    #generate the original data df
    data_DOY = []
    data_DSWrad = []
    data_DLWrad = []
    #data_ULWrad = []
    data_Pres = []
    data_rh = []
    data_windspeed = []
    data_Ta = []
    data_Tamax = []
    data_Tamin = []
    data_LAI = []
    data_NDVI = []
    data_albedo = []
    #data_emis = []
    data_fv = []
    #data_LST = []
    data_agdd = []
    data_CDL = []
    # list to record the time
    time_list = []
    cycle_count = 0
    #agdd start
    temp_file_name = glob.glob(record_path + year_start + str(doy_plant).zfill(3) + '_AGDD*')
    start_AGDD = get_pixel_value([lon], [lat], temp_file_name[0])

    for i in range(start_index,end_index_MET+1):
        if i > end_index_RS:
            RS_i = end_index_RS
        else:
            RS_i = i
        # get the time from filename and add the time to time list
        temp_folder_name = folder_names[i]
        doy = temp_folder_name[-3:]
        temp_NDVI_name = RS_NDVI_names[RS_i]
        loc_index = temp_NDVI_name.find('/' + year_start )
        doy_RS = temp_NDVI_name[loc_index + 5: loc_index + 8]
        mmdd = JulianDate_to_MMDD(year_start, doy)
        time_list.append(year_start + mmdd)
        #DOY
        data_DOY = np.r_[data_DOY, int(doy)]
        #CDL
        data_CDL = np.r_[data_CDL, cdl]
        # read the data and add data to data_read array
        #NDVI
        temp_file_name = glob.glob(record_path + year_start + doy_RS + '_NDVI*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_NDVI = np.r_[data_NDVI, temp_value]
        #LAI
        temp_file_name = glob.glob(record_path + year_start + doy_RS + '_LAI*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_LAI = np.r_[data_LAI, temp_value]
        #albedo
        temp_file_name = glob.glob(record_path + year_start + doy_RS + '_albedo*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_albedo = np.r_[data_albedo, temp_value]
        #fv
        temp_file_name = glob.glob(record_path + year_start + doy_RS + '_fv*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_fv = np.r_[data_fv, temp_value]
        #Ta
        temp_file_name = glob.glob(temp_folder_name + '/*Tah_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_Ta = np.r_[data_Ta, temp_value]
        #DSWrad
        temp_file_name = glob.glob(temp_folder_name + '/*DSWradh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_DSWrad = np.r_[data_DSWrad, temp_value]
        #DLWrad
        temp_file_name = glob.glob(temp_folder_name + '/*DLWradh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_DLWrad = np.r_[data_DLWrad, temp_value]
        #data_Pres
        temp_file_name = glob.glob(temp_folder_name + '/*Presh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_Pres = np.r_[data_Pres, temp_value]
        #rh
        temp_file_name = glob.glob(temp_folder_name + '/*Relahmdyh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_rh = np.r_[data_rh, temp_value]
        #windspeed
        temp_file_name = glob.glob(temp_folder_name + '/*windspeedh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_windspeed = np.r_[data_windspeed, temp_value]
        #Tamax
        temp_file_name = glob.glob(temp_folder_name + '/*Tah_maxD*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_Tamax = np.r_[data_Tamax, temp_value]
        #Tamin
        temp_file_name = glob.glob(temp_folder_name + '/*Tah_minD*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_Tamin = np.r_[data_Tamin, temp_value]
        #AGDD
        temp_file_name = glob.glob(record_path + year_start + doy + '_AGDD*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_agdd = np.r_[data_agdd, [temp_value[0] - start_AGDD[0]]]
        cycle_count = cycle_count + 1
    # generate the df
    time_x = {'DOY': data_DOY}
    df = pd.DataFrame(time_x)
    df["DSWrad"] = data_DSWrad
    df["DLWrad"] = data_DLWrad
    #df["ULWrad"] = data_ULWrad
    df["Pres"] = data_Pres
    df["rh"] = data_rh
    df["windspeed"] = data_windspeed
    df["Ta"] = data_Ta
    df["Ta_max"] = data_Tamax
    df["Ta_min"] = data_Tamin
    df["LAI"] = data_LAI
    df["NDVI"] = data_NDVI
    df["albedo"] = data_albedo
    #df["emis"] = data_emis
    df["fv"] = data_fv
    #df["LST"] = data_LST
    df["CDL"] = data_CDL
    df["AGDD"] = data_agdd

    #generate PM parameters
    df_PM = generate_PM_para(df)
    #generate training records
    df_use = pd.concat([df, df_PM], axis=1)
    df_use.fillna(0, inplace=True)
    x = uuid.uuid4()
    temp_path = '/home/phao/Watersmart_2020/ET&SM_training/'
    training_record_name = temp_path + str(x) + '_ET_calculation_cloud.csv'
    df_use.to_csv(training_record_name, index=False, sep=',')

    #read training samples
    train_cloud_file = record_path + 'ET_train_cloud.csv'
    #training data for clear condition
    train_cloud_data = pd.read_csv(train_cloud_file)
    train_cloud_features = train_cloud_data.drop(['LE_CORR'], axis=1)
    train_cloud_targets = train_cloud_data['LE_CORR']
    #train rf model for clear-condition
    rf_cloud_model = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_cloud_model.fit(train_cloud_features, train_cloud_targets)
    array_LE_out = rf_cloud_model.predict(df_use)
    array_AETH = 0.408 * array_LE_out * 3600 / 1000000
    df_temp = pd.DataFrame(time_x)
    df_temp["AETH"] = array_AETH
    #array_AETDE = array_AETH * 8.413 + 0.4229
    list_AETDE = ETtemp2daily(df_temp)
    array_AETDE = np.array(list_AETDE)
    array_AETDE[np.where(data_NDVI==0)]=0

    data_ET_out = pd.DataFrame({'Date': time_list, 'daily_ET(mm)': array_AETDE})
    ET_clear_record_name = temp_path + str(x) + '_ET_calculation_cloud_result.csv'
    data_ET_out.to_csv(ET_clear_record_name, index=False, sep=',')
    return data_ET_out

def calculate_ET_GFS_profile(GFS_use_path, GFS_record_path, record_path, lon, lat, starttime, endtime, planttime, cdl):
    #calculate the ET time series of a given series
    year_start = starttime[0:4]
    year_end = endtime[0:4]
    year_plant = planttime[0:4]
    doy_start = date2doy(int(year_start), int(starttime[4:6]), int(starttime[6:]))
    doy_plant = date2doy(int(year_plant), int(planttime[4:6]), int(planttime[6:]))
    doy_end = date2doy(int(year_end), int(endtime[4:6]), int(endtime[6:]))

    # start year, end year or plant year not in the same year means they are not of the same growing season
    if year_start != year_end or year_start != year_plant:
        return -1

    folder_names = glob.glob(GFS_use_path + '*')
    folder_names.sort()
    RS_NDVI_names = glob.glob(record_path + '*NDVI*')
    RS_NDVI_names.sort()
    start_RS_index_str = glob.glob(record_path + year_start + str(doy_start).zfill(3) + '_NDVI*')
    start_MET_index_str = glob.glob(GFS_use_path + year_start + str(doy_start).zfill(3))
    plant_index_str = glob.glob(GFS_use_path + year_plant + str(doy_plant).zfill(3))
    end_RS_index_str = glob.glob(record_path + year_end + str(doy_end).zfill(3) + '_NDVI*')
    end_MET_index_str = glob.glob(GFS_use_path + year_end + str(doy_end).zfill(3))

    # the start/plant date is not valid
    if start_MET_index_str == [] or plant_index_str ==[]:
        return -2
    elif start_RS_index_str == []:
        RS_NDVI_names_cy = glob.glob(record_path + year_start + '*NDVI*')
        RS_NDVI_names_cy.sort()
        start_RS_index_str=[RS_NDVI_names_cy[-1]]
    if end_MET_index_str == []:
        MET_names_cy = glob.glob(GFS_use_path + year_start + '*')
        MET_names_cy.sort()
        RS_NDVI_names_cy = glob.glob(record_path + year_start + '*NDVI*')
        RS_NDVI_names_cy.sort()
        end_MET_index_str = [MET_names_cy[-1]]
        end_RS_index_str = [RS_NDVI_names_cy[-1]]
    elif end_RS_index_str == []:
        RS_NDVI_names_cy = glob.glob(record_path + year_start + '*NDVI*')
        RS_NDVI_names_cy.sort()
        end_RS_index_str = [RS_NDVI_names_cy[-1]]

    #get the index of start/plant/end in the datalist
    start_index_RS = RS_NDVI_names.index(start_RS_index_str[0])
    start_index_MET = folder_names.index(start_MET_index_str[0])
    plant_index = folder_names.index(plant_index_str[0])
    end_index_RS = RS_NDVI_names.index(end_RS_index_str[0])
    end_index_MET = folder_names.index(end_MET_index_str[0])

    #generate the original data df
    data_DOY = []
    data_DSWrad = []
    data_DLWrad = []
    #data_ULWrad = []
    data_Pres = []
    data_rh = []
    data_windspeed = []
    data_Ta = []
    data_Tamax = []
    data_Tamin = []
    data_LAI = []
    data_NDVI = []
    data_albedo = []
    #data_emis = []
    data_fv = []
    #data_LST = []
    data_agdd = []
    data_CDL = []
    # list to record the time
    time_list = []
    cycle_count = 0
    #agdd start
    temp_file_name = glob.glob(GFS_record_path + year_start + str(doy_plant).zfill(3) + '_AGDD*')
    start_AGDD = get_pixel_value([lon], [lat], temp_file_name[0])

    RS_i = start_index_RS
    for MET_i in range(start_index_MET,end_index_MET+1):
        if RS_i > end_index_RS:
            RS_i = end_index_RS

        # get the time from filename and add the time to time list
        temp_folder_name = folder_names[MET_i]
        doy = temp_folder_name[-3:]
        temp_NDVI_name = RS_NDVI_names[RS_i]
        loc_index = temp_NDVI_name.find('/' + year_start )
        doy_RS = temp_NDVI_name[loc_index + 5: loc_index + 8]
        mmdd = JulianDate_to_MMDD(year_start, doy)
        time_list.append(year_start + mmdd)
        RS_i = RS_i + 1
        #DOY
        data_DOY = np.r_[data_DOY, int(doy)]
        #CDL
        data_CDL = np.r_[data_CDL, cdl]
        # read the data and add data to data_read array
        #NDVI
        temp_file_name = glob.glob(record_path + year_start + doy_RS + '_NDVI*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_NDVI = np.r_[data_NDVI, temp_value]
        #LAI
        temp_file_name = glob.glob(record_path + year_start + doy_RS + '_LAI*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_LAI = np.r_[data_LAI, temp_value]
        #albedo
        temp_file_name = glob.glob(record_path + year_start + doy_RS + '_albedo*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_albedo = np.r_[data_albedo, temp_value]
        #fv
        temp_file_name = glob.glob(record_path + year_start + doy_RS + '_fv*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_fv = np.r_[data_fv, temp_value]
        #Ta
        temp_file_name = glob.glob(temp_folder_name + '/*Tah_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_Ta = np.r_[data_Ta, temp_value]
        #DSWrad
        temp_file_name = glob.glob(temp_folder_name + '/*DSWradh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_DSWrad = np.r_[data_DSWrad, temp_value]
        #DLWrad
        temp_file_name = glob.glob(temp_folder_name + '/*DLWradh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_DLWrad = np.r_[data_DLWrad, temp_value]
        #data_Pres
        temp_file_name = glob.glob(temp_folder_name + '/*Presh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_Pres = np.r_[data_Pres, temp_value]
        #rh
        temp_file_name = glob.glob(temp_folder_name + '/*Relahmdyh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_rh = np.r_[data_rh, temp_value]
        #windspeed
        temp_file_name = glob.glob(temp_folder_name + '/*windspeedh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_windspeed = np.r_[data_windspeed, temp_value]
        #Tamax
        temp_file_name = glob.glob(temp_folder_name + '/*Tah_maxD*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_Tamax = np.r_[data_Tamax, temp_value]
        #Tamin
        temp_file_name = glob.glob(temp_folder_name + '/*Tah_minD*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_Tamin = np.r_[data_Tamin, temp_value]
        #AGDD
        temp_file_name = glob.glob(GFS_record_path + year_start + doy + '_AGDD*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_agdd = np.r_[data_agdd, [temp_value[0] - start_AGDD[0]]]
        cycle_count = cycle_count + 1
    # generate the df
    time_x = {'DOY': data_DOY}
    df = pd.DataFrame(time_x)
    df["DSWrad"] = data_DSWrad
    df["DLWrad"] = data_DLWrad
    #df["ULWrad"] = data_ULWrad
    df["Pres"] = data_Pres
    df["rh"] = data_rh
    df["windspeed"] = data_windspeed
    df["Ta"] = data_Ta
    df["Ta_max"] = data_Tamax
    df["Ta_min"] = data_Tamin
    df["LAI"] = data_LAI
    df["NDVI"] = data_NDVI
    df["albedo"] = data_albedo
    #df["emis"] = data_emis
    df["fv"] = data_fv
    #df["LST"] = data_LST
    df["CDL"] = data_CDL
    df["AGDD"] = data_agdd

    #generate PM parameters
    df_PM = generate_PM_para(df)
    #generate training records
    df_use = pd.concat([df, df_PM], axis=1)
    df_use.fillna(0, inplace=True)
    x = uuid.uuid4()
    temp_path = '/home/phao/Watersmart_2020/ET&SM_training/'
    training_record_name = temp_path + str(x) + '_ET_calculation_cloud.csv'
    df_use.to_csv(training_record_name, index=False, sep=',')

    #read training samples
    train_cloud_file = record_path + 'ET_train_cloud.csv'
    #training data for clear condition
    train_cloud_data = pd.read_csv(train_cloud_file)
    train_cloud_features = train_cloud_data.drop(['LE_CORR'], axis=1)
    train_cloud_targets = train_cloud_data['LE_CORR']
    #train rf model for clear-condition
    rf_cloud_model = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_cloud_model.fit(train_cloud_features, train_cloud_targets)
    array_LE_out = rf_cloud_model.predict(df_use)
    array_AETH = 0.408 * array_LE_out * 3600 / 1000000
    df_temp = pd.DataFrame(time_x)
    df_temp["AETH"] = array_AETH
    #array_AETDE = array_AETH * 8.413 + 0.4229
    list_AETDE = ETtemp2daily(df_temp)
    array_AETDE = np.array(list_AETDE)
    array_AETDE[np.where(data_NDVI==0)]=0

    data_ET_out = pd.DataFrame({'Date': time_list, 'daily_ET(mm)': array_AETDE})
    ET_clear_record_name = temp_path + str(x) + '_ET_calculation_cloud_result.csv'
    data_ET_out.to_csv(ET_clear_record_name, index=False, sep=',')
    return data_ET_out

def calculate_SM_clear_profile(use_path, record_path, lon, lat, starttime, endtime, planttime, cdl):
    #calculate the ET time series of a given series
    year_start = starttime[0:4]
    year_end = endtime[0:4]
    year_plant = planttime[0:4]
    doy_start = date2doy(int(year_start), int(starttime[4:6]), int(starttime[6:]))
    doy_end = date2doy(int(year_end), int(endtime[4:6]), int(endtime[6:]))
    doy_plant = date2doy(int(year_plant), int(planttime[4:6]), int(planttime[6:]))

    # start year, end year or plant year not in the same year means they are not of the same growing season
    if year_start != year_end or year_start != year_plant:
        return -1

    folder_names = glob.glob(use_path + '*')
    folder_names.sort()
    RS_NDVI_names = glob.glob(record_path + '*NDVI*')
    RS_NDVI_names.sort()
    start_index_str = glob.glob(record_path + year_start + str(doy_start).zfill(3) + '_NDVI*')
    end_index_str = glob.glob(record_path + year_end + str(doy_end).zfill(3) + '_NDVI*')
    plant_index_str = glob.glob(record_path + year_plant + str(doy_plant).zfill(3) + '_NDVI*')

    # the start/plant date is not valid
    if start_index_str == [] or plant_index_str ==[]:
        return -2
    if end_index_str == []:
        RS_NDVI_names_cy = glob.glob(record_path + year_start + '*NDVI*')
        RS_NDVI_names_cy.sort()
        end_index_str = [RS_NDVI_names_cy[-1]]

    #get the index of start/plant/end in the datalist
    start_index = RS_NDVI_names.index(start_index_str[0])
    end_index = RS_NDVI_names.index(end_index_str[0])
    plant_index = RS_NDVI_names.index(plant_index_str[0])

    #generate the original data df
    data_DOY = []
    data_DSWrad = []
    data_DLWrad = []
    data_ULWrad = []
    data_Pres = []
    data_rh = []
    data_windspeed = []
    data_Ta = []
    data_Tamax = []
    data_Tamin = []
    data_LAI = []
    data_NDVI = []
    data_albedo = []
    data_emis = []
    data_fv = []
    data_LST = []
    data_agdd = []
    data_CDL = []
    data_PREP = []
    data_SM1 = []
    data_SM2 = []
    data_SM3 = []
    # list to record the time
    time_list = []
    cycle_count = 0
    #agdd start
    temp_file_name = glob.glob(record_path + year_start + str(doy_plant).zfill(3) + '_AGDD*')
    start_AGDD = get_pixel_value([lon], [lat], temp_file_name[0])

    for i in range(start_index,end_index+1):
        # get the time from filename and add the time to time list
        temp_folder_name = folder_names[i]
        doy = temp_folder_name[-3:]
        mmdd = JulianDate_to_MMDD(year_start, doy)
        time_list.append(year_start + mmdd)
        #DOY
        data_DOY = np.r_[data_DOY, int(doy)]
        #CDL
        data_CDL = np.r_[data_CDL, cdl]
        # read the data and add data to data_read array
        #NDVI
        temp_file_name = glob.glob(temp_folder_name + '/*NDVI*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_NDVI = np.r_[data_NDVI, temp_value]
        #LAI
        temp_file_name = glob.glob(record_path + year_start + doy + '_LAI*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_LAI = np.r_[data_LAI, temp_value]
        #albedo
        temp_file_name = glob.glob(temp_folder_name + '/*albedo*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_albedo = np.r_[data_albedo, temp_value]
        #emis
        temp_file_name = glob.glob(temp_folder_name + '/*emis*')
        if len(temp_file_name):
            temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        else:
            temp_value = [0]
        data_emis = np.r_[data_emis, temp_value]
        #LST
        temp_file_name = glob.glob(temp_folder_name + '/*LST*')
        if len(temp_file_name):
            temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        else:
            temp_value = [0]
        data_LST = np.r_[data_LST, temp_value]
        #fv
        temp_file_name = glob.glob(temp_folder_name + '/*fv*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_fv = np.r_[data_fv, temp_value]
        #Ta
        temp_file_name = glob.glob(temp_folder_name + '/*Tah_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_Ta = np.r_[data_Ta, temp_value]
        #DSWrad
        temp_file_name = glob.glob(temp_folder_name + '/*DSWradh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_DSWrad = np.r_[data_DSWrad, temp_value]
        #DLWrad
        temp_file_name = glob.glob(temp_folder_name + '/*DLWradh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_DLWrad = np.r_[data_DLWrad, temp_value]
        #data_ULWrad
        temp_file_name = glob.glob(temp_folder_name + '/*ULWradh_T23*')
        if len(temp_file_name):
            temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        else:
            temp_value = [0]
        data_ULWrad = np.r_[data_ULWrad, temp_value]
        #data_Pres
        temp_file_name = glob.glob(temp_folder_name + '/*Presh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_Pres = np.r_[data_Pres, temp_value]
        #rh
        temp_file_name = glob.glob(temp_folder_name + '/*Relahmdyh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_rh = np.r_[data_rh, temp_value]
        #windspeed
        temp_file_name = glob.glob(temp_folder_name + '/*windspeedh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_windspeed = np.r_[data_windspeed, temp_value]
        #Tamax
        temp_file_name = glob.glob(temp_folder_name + '/*Tah_maxD*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_Tamax = np.r_[data_Tamax, temp_value]
        #Tamin
        temp_file_name = glob.glob(temp_folder_name + '/*Tah_minD*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_Tamin = np.r_[data_Tamin, temp_value]
        #AGDD
        temp_file_name = glob.glob(record_path + year_start + doy + '_AGDD*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_agdd = np.r_[data_agdd, [temp_value[0] - start_AGDD[0]]]
        # PREP
        PREP_path = '/home/hzhao/data/output/MCET/'
        temp_file_name = glob.glob(PREP_path + '*PREP_' + year_start + mmdd + '.tif')
        temp_value = get_pixel_value_tif([lon], [lat], temp_file_name[0])
        data_PREP = np.r_[data_PREP, [temp_value[0]]]
        # SM1
        temp_file_name = glob.glob(record_path + year_start + doy + '_SM1*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_SM1 = np.r_[data_SM1, [temp_value[0]*100]]
        # SM2
        temp_file_name = glob.glob(record_path + year_start + doy + '_SM2*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_SM2 = np.r_[data_SM2, [temp_value[0]*100]]
        # SM3
        temp_file_name = glob.glob(record_path + year_start + doy + '_SM3*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_SM3 = np.r_[data_SM3, [temp_value[0]*100]]
        cycle_count = cycle_count + 1
    # generate the df
    time_x = {'DOY': data_DOY}
    df = pd.DataFrame(time_x)
    df["DSWrad"] = data_DSWrad
    df["DLWrad"] = data_DLWrad
    df["ULWrad"] = data_ULWrad
    df["Pres"] = data_Pres
    df["rh"] = data_rh
    df["windspeed"] = data_windspeed
    df["Ta"] = data_Ta
    df["Ta_max"] = data_Tamax
    df["Ta_min"] = data_Tamin
    df["LAI"] = data_LAI
    df["NDVI"] = data_NDVI
    df["albedo"] = data_albedo
    df["emis"] = data_emis
    df["fv"] = data_fv
    df["LST"] = data_LST
    df["CDL"] = data_CDL
    df["AGDD"] = data_agdd
    df["PREP"] = data_PREP
    #df of soil moisture
    sm1_x = {'PSWC1': data_SM1}
    df_SM = pd.DataFrame(sm1_x)
    df_SM["PSWC2"] = data_SM2
    df_SM["PSWC3"] = data_SM3

    #generate ESVEP parameters
    df_ESVEP = generate_ESVEP_para(df)
    df_ESVEP.fillna(0, inplace=True)
    #generate training records
    df_use_SM1 = pd.concat([df, df_ESVEP, df_SM], axis=1)
    df_use_SM2 = pd.concat([df, df_ESVEP, df_SM], axis=1)
    df_use_SM3 = pd.concat([df, df_ESVEP], axis=1)
    x = uuid.uuid4()
    temp_path = '/home/phao/Watersmart_2020/ET&SM_training/'
    training_record_name_SM1 = temp_path + str(x) + '_SM1_calculation_clear.csv'
    training_record_name_SM2 = temp_path + str(x) + '_SM2_calculation_clear.csv'
    training_record_name_SM3 = temp_path + str(x) + '_SM3_calculation_clear.csv'
    df_use_SM1.to_csv(training_record_name_SM1, index=False, sep=',')
    df_use_SM2.to_csv(training_record_name_SM2, index=False, sep=',')
    df_use_SM3.to_csv(training_record_name_SM3, index=False, sep=',')

    #read training samples
    train_SM1_clear_file = record_path + 'SM1_train_clear.csv'
    train_SM2_clear_file = record_path + 'SM2_train_clear.csv'
    train_SM3_clear_file = record_path + 'SM3_train_clear.csv'
    #SM1 training data for clear condition
    train_SM1_clear_data = pd.read_csv(train_SM1_clear_file)
    train_SM1_clear_features = train_SM1_clear_data.drop(['SWC'], axis=1)
    train_SM1_clear_targets = train_SM1_clear_data['SWC']
    #train rf model for clear-condition
    rf_clear_model_SM1 = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_clear_model_SM1.fit(train_SM1_clear_features, train_SM1_clear_targets)
    #SM2 training data for clear condition
    train_SM2_clear_data = pd.read_csv(train_SM2_clear_file)
    train_SM2_clear_features = train_SM2_clear_data.drop(['SWC'], axis=1)
    train_SM2_clear_targets = train_SM2_clear_data['SWC']
    #train rf model for clear-condition
    rf_clear_model_SM2 = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_clear_model_SM2.fit(train_SM2_clear_features, train_SM2_clear_targets)
    #SM3 training data for clear condition
    train_SM3_clear_data = pd.read_csv(train_SM3_clear_file)
    train_SM3_clear_features = train_SM3_clear_data.drop(['SWC'], axis=1)
    train_SM3_clear_targets = train_SM3_clear_data['SWC']
    #train rf model for clear-condition
    rf_clear_model_SM3 = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_clear_model_SM3.fit(train_SM3_clear_features, train_SM3_clear_targets)
    #predict SM
    array_SM1_out = rf_clear_model_SM1.predict(df_use_SM1)
    array_SM2_out = rf_clear_model_SM2.predict(df_use_SM2)
    array_SM3_out = rf_clear_model_SM3.predict(df_use_SM3)
    array_SM1_out = array_SM1_out / 100
    array_SM2_out = array_SM2_out / 100
    array_SM3_out = array_SM3_out / 100
    index_NDVI_del = np.where(data_NDVI == 0)
    index_LST_del = np.where(data_LST == 0)
    index_del = np.union1d(index_NDVI_del, index_LST_del)
    array_SM1_out = np.delete(array_SM1_out, index_del)
    array_SM2_out = np.delete(array_SM2_out, index_del)
    array_SM3_out = np.delete(array_SM3_out, index_del)
    del_i = 0
    for index in index_del:
        time_list.remove(time_list[index - del_i])
        del_i = del_i + 1

    data_SM_out = pd.DataFrame({'Date': time_list, 'SM1(%)': array_SM1_out, 'SM2(%)': array_SM2_out, 'SM3(%)': array_SM3_out})
    SM_clear_record_name = temp_path + str(x) + '_SM_calculation_clear_result.csv'
    data_SM_out.to_csv(SM_clear_record_name, index=False, sep=',')
    return data_SM_out

def calculate_SM_clear_profile0(use_path, record_path, lon, lat, starttime, endtime, planttime, cdl):
    #calculate the ET time series of a given series
    year_start = starttime[0:4]
    year_end = endtime[0:4]
    year_plant = planttime[0:4]
    doy_start = date2doy(int(year_start), int(starttime[4:6]), int(starttime[6:]))
    doy_end = date2doy(int(year_end), int(endtime[4:6]), int(endtime[6:]))
    doy_plant = date2doy(int(year_plant), int(planttime[4:6]), int(planttime[6:]))

    # start year, end year or plant year not in the same year means they are not of the same growing season
    if year_start != year_end or year_start != year_plant:
        return -1

    folder_names = glob.glob(use_path + '*')
    folder_names.sort()
    RS_NDVI_names = glob.glob(record_path + '*NDVI*')
    RS_NDVI_names.sort()
    start_index_str = glob.glob(record_path + year_start + str(doy_start).zfill(3) + '_NDVI*')
    end_index_str = glob.glob(record_path + year_end + str(doy_end).zfill(3) + '_NDVI*')
    plant_index_str = glob.glob(record_path + year_plant + str(doy_plant).zfill(3) + '_NDVI*')

    # the start/plant date is not valid
    if start_index_str == [] or plant_index_str ==[]:
        return -2
    if end_index_str == []:
        RS_NDVI_names_cy = glob.glob(record_path + year_start + '*NDVI*')
        RS_NDVI_names_cy.sort()
        end_index_str = [RS_NDVI_names_cy[-1]]

    #get the index of start/plant/end in the datalist
    start_index = RS_NDVI_names.index(start_index_str[0])
    end_index = RS_NDVI_names.index(end_index_str[0])
    plant_index = RS_NDVI_names.index(plant_index_str[0])

    #generate the original data df
    data_DOY = []
    data_DSWrad = []
    data_DLWrad = []
    data_ULWrad = []
    data_Pres = []
    data_rh = []
    data_windspeed = []
    data_Ta = []
    data_Tamax = []
    data_Tamin = []
    data_LAI = []
    data_NDVI = []
    data_albedo = []
    data_emis = []
    data_fv = []
    data_LST = []
    data_agdd = []
    data_CDL = []
    data_PREP = []
    data_SM1 = []
    data_SM2 = []
    data_SM3 = []
    # list to record the time
    time_list = []
    cycle_count = 0
    #agdd start
    temp_file_name = glob.glob(record_path + year_start + str(doy_plant).zfill(3) + '_AGDD*')
    start_AGDD = get_pixel_value([lon], [lat], temp_file_name[0])

    for i in range(start_index,end_index+1):
        # get the time from filename and add the time to time list
        temp_folder_name = folder_names[i]
        doy = temp_folder_name[-3:]
        mmdd = JulianDate_to_MMDD(year_start, doy)
        time_list.append(year_start + mmdd)
        #DOY
        data_DOY = np.r_[data_DOY, int(doy)]
        #CDL
        data_CDL = np.r_[data_CDL, cdl]
        # read the data and add data to data_read array
        #NDVI
        temp_file_name = glob.glob(temp_folder_name + '/*NDVI*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_NDVI = np.r_[data_NDVI, temp_value]
        #LAI
        temp_file_name = glob.glob(record_path + year_start + doy + '_LAI*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_LAI = np.r_[data_LAI, temp_value]
        #albedo
        temp_file_name = glob.glob(temp_folder_name + '/*albedo*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_albedo = np.r_[data_albedo, temp_value]
        #emis
        temp_file_name = glob.glob(temp_folder_name + '/*emis*')
        if len(temp_file_name):
            temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        else:
            temp_value = [0]
        data_emis = np.r_[data_emis, temp_value]
        #LST
        temp_file_name = glob.glob(temp_folder_name + '/*LST*')
        if len(temp_file_name):
            temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        else:
            temp_value = [0]
        data_LST = np.r_[data_LST, temp_value]
        #fv
        temp_file_name = glob.glob(temp_folder_name + '/*fv*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_fv = np.r_[data_fv, temp_value]
        #Ta
        temp_file_name = glob.glob(temp_folder_name + '/*Tah_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_Ta = np.r_[data_Ta, temp_value]
        #DSWrad
        temp_file_name = glob.glob(temp_folder_name + '/*DSWradh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_DSWrad = np.r_[data_DSWrad, temp_value]
        #DLWrad
        temp_file_name = glob.glob(temp_folder_name + '/*DLWradh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_DLWrad = np.r_[data_DLWrad, temp_value]
        #data_ULWrad
        temp_file_name = glob.glob(temp_folder_name + '/*ULWradh_T23*')
        if len(temp_file_name):
            temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        else:
            temp_value = [0]
        data_ULWrad = np.r_[data_ULWrad, temp_value]
        #data_Pres
        temp_file_name = glob.glob(temp_folder_name + '/*Presh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_Pres = np.r_[data_Pres, temp_value]
        #rh
        temp_file_name = glob.glob(temp_folder_name + '/*Relahmdyh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_rh = np.r_[data_rh, temp_value]
        #windspeed
        temp_file_name = glob.glob(temp_folder_name + '/*windspeedh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_windspeed = np.r_[data_windspeed, temp_value]
        #Tamax
        temp_file_name = glob.glob(temp_folder_name + '/*Tah_maxD*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_Tamax = np.r_[data_Tamax, temp_value]
        #Tamin
        temp_file_name = glob.glob(temp_folder_name + '/*Tah_minD*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_Tamin = np.r_[data_Tamin, temp_value]
        #AGDD
        temp_file_name = glob.glob(record_path + year_start + doy + '_AGDD*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_agdd = np.r_[data_agdd, [temp_value[0] - start_AGDD[0]]]
        # PREP
        PREP_path = '/home/hzhao/data/output/MCET/'
        temp_file_name = glob.glob(PREP_path + '*PREP_' + year_start + mmdd + '.tif')
        temp_value = get_pixel_value_tif([lon], [lat], temp_file_name[0])
        data_PREP = np.r_[data_PREP, [temp_value[0]]]
        # SM1
        temp_file_name = glob.glob(record_path + year_start + doy + '_SM1*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_SM1 = np.r_[data_SM1, [temp_value[0]*100]]
        # SM2
        temp_file_name = glob.glob(record_path + year_start + doy + '_SM2*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_SM2 = np.r_[data_SM2, [temp_value[0]*100]]
        # SM3
        temp_file_name = glob.glob(record_path + year_start + doy + '_SM3*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_SM3 = np.r_[data_SM3, [temp_value[0]*100]]
        cycle_count = cycle_count + 1
    # generate the df
    time_x = {'DOY': data_DOY}
    df = pd.DataFrame(time_x)
    df["DSWrad"] = data_DSWrad
    df["DLWrad"] = data_DLWrad
    df["ULWrad"] = data_ULWrad
    df["Pres"] = data_Pres
    df["rh"] = data_rh
    df["windspeed"] = data_windspeed
    df["Ta"] = data_Ta
    df["Ta_max"] = data_Tamax
    df["Ta_min"] = data_Tamin
    df["LAI"] = data_LAI
    df["NDVI"] = data_NDVI
    df["albedo"] = data_albedo
    df["emis"] = data_emis
    df["fv"] = data_fv
    df["LST"] = data_LST
    df["CDL"] = data_CDL
    df["AGDD"] = data_agdd
    df["PREP"] = data_PREP
    #df of soil moisture
    sm1_x = {'PSWC1': data_SM1}
    df_SM = pd.DataFrame(sm1_x)
    df_SM["PSWC2"] = data_SM2
    df_SM["PSWC3"] = data_SM3

    #generate ESVEP parameters
    df_ESVEP = generate_ESVEP_para(df)
    df_ESVEP.fillna(0, inplace=True)
    #generate training records
    df_use_SM1 = pd.concat([df, df_ESVEP, df_SM], axis=1)
    df_use_SM2 = pd.concat([df, df_ESVEP, df_SM], axis=1)
    df_use_SM3 = pd.concat([df, df_ESVEP], axis=1)
    x = uuid.uuid4()
    temp_path = '/home/phao/Watersmart_2020/ET&SM_training/'
    training_record_name_SM1 = temp_path + str(x) + '_SM1_calculation_clear.csv'
    training_record_name_SM2 = temp_path + str(x) + '_SM2_calculation_clear.csv'
    training_record_name_SM3 = temp_path + str(x) + '_SM3_calculation_clear.csv'
    df_use_SM1.to_csv(training_record_name_SM1, index=False, sep=',')
    df_use_SM2.to_csv(training_record_name_SM2, index=False, sep=',')
    df_use_SM3.to_csv(training_record_name_SM3, index=False, sep=',')

    #read training samples
    train_SM1_clear_file = record_path + 'SM1_train_clear.csv'
    train_SM2_clear_file = record_path + 'SM2_train_clear.csv'
    train_SM3_clear_file = record_path + 'SM3_train_clear.csv'
    #SM1 training data for clear condition
    train_SM1_clear_data = pd.read_csv(train_SM1_clear_file)
    train_SM1_clear_features = train_SM1_clear_data.drop(['SWC'], axis=1)
    train_SM1_clear_targets = train_SM1_clear_data['SWC']
    #train rf model for clear-condition
    rf_clear_model_SM1 = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_clear_model_SM1.fit(train_SM1_clear_features, train_SM1_clear_targets)
    #SM2 training data for clear condition
    train_SM2_clear_data = pd.read_csv(train_SM2_clear_file)
    train_SM2_clear_features = train_SM2_clear_data.drop(['SWC'], axis=1)
    train_SM2_clear_targets = train_SM2_clear_data['SWC']
    #train rf model for clear-condition
    rf_clear_model_SM2 = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_clear_model_SM2.fit(train_SM2_clear_features, train_SM2_clear_targets)
    #SM3 training data for clear condition
    train_SM3_clear_data = pd.read_csv(train_SM3_clear_file)
    train_SM3_clear_features = train_SM3_clear_data.drop(['SWC'], axis=1)
    train_SM3_clear_targets = train_SM3_clear_data['SWC']
    #train rf model for clear-condition
    rf_clear_model_SM3 = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_clear_model_SM3.fit(train_SM3_clear_features, train_SM3_clear_targets)
    #predict SM
    array_SM1_out = rf_clear_model_SM1.predict(df_use_SM1)
    array_SM2_out = rf_clear_model_SM2.predict(df_use_SM2)
    array_SM3_out = rf_clear_model_SM3.predict(df_use_SM3)
    array_SM1_out = array_SM1_out / 100
    array_SM2_out = array_SM2_out / 100
    array_SM3_out = array_SM3_out / 100
    index_NDVI_del = np.where(data_NDVI == 0)
    index_LST_del = np.where(data_LST == 0)
    index_del = np.union1d(index_NDVI_del, index_LST_del)
    #array_SM1_out = np.delete(array_SM1_out, index_del)
    #array_SM2_out = np.delete(array_SM2_out, index_del)
    #array_SM3_out = np.delete(array_SM3_out, index_del)
    del_i = 0
    #for index in index_del:
    #    time_list.remove(time_list[index - del_i])
    #    del_i = del_i + 1

    data_SM_out = pd.DataFrame({'Date': time_list, 'SM1(%)': array_SM1_out, 'SM2(%)': array_SM2_out, 'SM3(%)': array_SM3_out})
    SM_clear_record_name = temp_path + str(x) + '_SM_calculation_clear_result.csv'
    data_SM_out.to_csv(SM_clear_record_name, index=False, sep=',')
    return data_SM_out

def calculate_SM_cloud_profile(use_path, record_path, lon, lat, starttime, endtime, planttime, cdl):
    #calculate the ET time series of a given series
    year_start = starttime[0:4]
    year_end = endtime[0:4]
    year_plant = planttime[0:4]
    doy_start = date2doy(int(year_start), int(starttime[4:6]), int(starttime[6:]))
    doy_end = date2doy(int(year_end), int(endtime[4:6]), int(endtime[6:]))
    doy_plant = date2doy(int(year_plant), int(planttime[4:6]), int(planttime[6:]))

    # start year, end year or plant year not in the same year means they are not of the same growing season
    if year_start != year_end or year_start != year_plant:
        return -1

    folder_names = glob.glob(use_path + '*')
    folder_names.sort()
    RS_NDVI_names = glob.glob(record_path + '*NDVI*')
    RS_NDVI_names.sort()
    start_index_str = glob.glob(record_path + year_start + str(doy_start).zfill(3) + '_NDVI*')
    plant_index_str = glob.glob(record_path + year_plant + str(doy_plant).zfill(3) + '_NDVI*')
    end_RS_index_str = glob.glob(record_path + year_end + str(doy_end).zfill(3) + '_NDVI*')
    end_MET_index_str = glob.glob(use_path + year_end + str(doy_end).zfill(3))

    # the start/plant date is not valid
    if start_index_str == [] or plant_index_str == []:
        return -2
    if end_MET_index_str == []:
        MET_names_cy = glob.glob(use_path + year_start + '*')
        MET_names_cy.sort()
        RS_NDVI_names_cy = glob.glob(record_path + year_start + '*NDVI*')
        RS_NDVI_names_cy.sort()
        end_MET_index_str = [MET_names_cy[-1]]
        end_RS_index_str = [RS_NDVI_names_cy[-1]]
    elif end_RS_index_str == []:
        RS_NDVI_names_cy = glob.glob(record_path + year_start + '*NDVI*')
        RS_NDVI_names_cy.sort()
        end_RS_index_str = [RS_NDVI_names_cy[-1]]

    #get the index of start/plant/end in the datalist
    start_index = RS_NDVI_names.index(start_index_str[0])
    plant_index = RS_NDVI_names.index(plant_index_str[0])
    end_index_RS = RS_NDVI_names.index(end_RS_index_str[0])
    end_index_MET = folder_names.index(end_MET_index_str[0])

    #generate the original data df
    data_DOY = []
    data_DSWrad = []
    data_DLWrad = []
    data_ULWrad = []
    data_Pres = []
    data_rh = []
    data_windspeed = []
    data_Ta = []
    data_Tamax = []
    data_Tamin = []
    data_LAI = []
    data_NDVI = []
    data_albedo = []
    data_emis = []
    data_fv = []
    data_LST = []
    data_agdd = []
    data_CDL = []
    data_PREP = []
    data_SM1 = []
    data_SM2 = []
    data_SM3 = []
    # list to record the time
    time_list = []
    cycle_count = 0
    #agdd start
    temp_file_name = glob.glob(record_path + year_start + str(doy_plant).zfill(3) + '_AGDD*')
    start_AGDD = get_pixel_value([lon], [lat], temp_file_name[0])

    for i in range(start_index,end_index_MET+1):
        # get the time from filename and add the time to time list
        if i > end_index_RS:
            RS_i = end_index_RS
        else:
            RS_i = i
        temp_folder_name = folder_names[i]
        doy = temp_folder_name[-3:]
        temp_NDVI_name = RS_NDVI_names[RS_i]
        loc_index = temp_NDVI_name.find('/' + year_start)
        doy_RS = temp_NDVI_name[loc_index + 5: loc_index + 8]
        mmdd = JulianDate_to_MMDD(year_start, doy)
        time_list.append(year_start + mmdd)
        #DOY
        data_DOY = np.r_[data_DOY, int(doy)]
        #CDL
        data_CDL = np.r_[data_CDL, cdl]
        # read the data and add data to data_read array
        # NDVI
        temp_file_name = glob.glob(record_path + year_start + doy_RS + '_NDVI*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_NDVI = np.r_[data_NDVI, temp_value]
        # LAI
        temp_file_name = glob.glob(record_path + year_start + doy_RS + '_LAI*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_LAI = np.r_[data_LAI, temp_value]
        # albedo
        temp_file_name = glob.glob(record_path + year_start + doy_RS + '_albedo*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_albedo = np.r_[data_albedo, temp_value]
        # fv
        temp_file_name = glob.glob(record_path + year_start + doy_RS + '_fv*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_fv = np.r_[data_fv, temp_value]
        #Ta
        temp_file_name = glob.glob(temp_folder_name + '/*Tah_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_Ta = np.r_[data_Ta, temp_value]
        #DSWrad
        temp_file_name = glob.glob(temp_folder_name + '/*DSWradh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_DSWrad = np.r_[data_DSWrad, temp_value]
        #DLWrad
        temp_file_name = glob.glob(temp_folder_name + '/*DLWradh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_DLWrad = np.r_[data_DLWrad, temp_value]
        #data_Pres
        temp_file_name = glob.glob(temp_folder_name + '/*Presh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_Pres = np.r_[data_Pres, temp_value]
        #rh
        temp_file_name = glob.glob(temp_folder_name + '/*Relahmdyh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_rh = np.r_[data_rh, temp_value]
        #windspeed
        temp_file_name = glob.glob(temp_folder_name + '/*windspeedh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_windspeed = np.r_[data_windspeed, temp_value]
        #Tamax
        temp_file_name = glob.glob(temp_folder_name + '/*Tah_maxD*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_Tamax = np.r_[data_Tamax, temp_value]
        #Tamin
        temp_file_name = glob.glob(temp_folder_name + '/*Tah_minD*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_Tamin = np.r_[data_Tamin, temp_value]
        #AGDD
        temp_file_name = glob.glob(record_path + year_start + doy + '_AGDD*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_agdd = np.r_[data_agdd, [temp_value[0] - start_AGDD[0]]]
        # PREP
        PREP_path = '/home/hzhao/data/output/MCET/'
        temp_file_name = glob.glob(PREP_path + '*PREP_' + year_start + mmdd + '.tif')
        temp_value = get_pixel_value_tif([lon], [lat], temp_file_name[0])
        data_PREP = np.r_[data_PREP, [temp_value[0]]]
        # SM1
        temp_file_name = glob.glob(record_path + year_start + doy + '_SM1*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_SM1 = np.r_[data_SM1, [temp_value[0]*100]]
        # SM2
        temp_file_name = glob.glob(record_path + year_start + doy + '_SM2*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_SM2 = np.r_[data_SM2, [temp_value[0]*100]]
        # SM3
        temp_file_name = glob.glob(record_path + year_start + doy + '_SM3*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_SM3 = np.r_[data_SM3, [temp_value[0]*100]]
        cycle_count = cycle_count + 1
    # generate the df
    time_x = {'DOY': data_DOY}
    df = pd.DataFrame(time_x)
    df["DSWrad"] = data_DSWrad
    df["DLWrad"] = data_DLWrad
    df["Pres"] = data_Pres
    df["rh"] = data_rh
    df["windspeed"] = data_windspeed
    df["Ta"] = data_Ta
    df["Ta_max"] = data_Tamax
    df["Ta_min"] = data_Tamin
    df["LAI"] = data_LAI
    df["NDVI"] = data_NDVI
    df["albedo"] = data_albedo
    df["fv"] = data_fv
    df["CDL"] = data_CDL
    df["AGDD"] = data_agdd
    df["PREP"] = data_PREP
    #df of soil moisture
    sm1_x = {'PSWC1': data_SM1}
    df_SM = pd.DataFrame(sm1_x)
    df_SM["PSWC2"] = data_SM2
    df_SM["PSWC3"] = data_SM3

    #generate PM parameters
    df_PM = generate_PM_para(df)
    df_PM.fillna(0, inplace=True)
    #generate training records
    df_use_SM1 = pd.concat([df, df_PM, df_SM], axis=1)
    df_use_SM2 = pd.concat([df, df_PM, df_SM], axis=1)
    df_use_SM3 = pd.concat([df, df_PM], axis=1)
    x = uuid.uuid4()
    temp_path = '/home/phao/Watersmart_2020/ET&SM_training/'
    training_record_name_SM1 = temp_path + str(x) + '_SM1_calculation_cloud.csv'
    training_record_name_SM2 = temp_path + str(x) + '_SM2_calculation_cloud.csv'
    training_record_name_SM3 = temp_path + str(x) + '_SM3_calculation_cloud.csv'
    df_use_SM1.to_csv(training_record_name_SM1, index=False, sep=',')
    df_use_SM2.to_csv(training_record_name_SM2, index=False, sep=',')
    df_use_SM3.to_csv(training_record_name_SM3, index=False, sep=',')

    #read training samples
    train_SM1_clear_file = record_path + 'SM1_train_cloud.csv'
    train_SM2_clear_file = record_path + 'SM2_train_cloud.csv'
    train_SM3_clear_file = record_path + 'SM3_train_cloud.csv'
    #SM1 training data for clear condition
    train_SM1_clear_data = pd.read_csv(train_SM1_clear_file)
    train_SM1_clear_features = train_SM1_clear_data.drop(['SWC'], axis=1)
    train_SM1_clear_targets = train_SM1_clear_data['SWC']
    #train rf model for clear-condition
    rf_clear_model_SM1 = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_clear_model_SM1.fit(train_SM1_clear_features, train_SM1_clear_targets)
    #SM2 training data for clear condition
    train_SM2_clear_data = pd.read_csv(train_SM2_clear_file)
    train_SM2_clear_features = train_SM2_clear_data.drop(['SWC'], axis=1)
    train_SM2_clear_targets = train_SM2_clear_data['SWC']
    #train rf model for clear-condition
    rf_clear_model_SM2 = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_clear_model_SM2.fit(train_SM2_clear_features, train_SM2_clear_targets)
    #SM3 training data for clear condition
    train_SM3_clear_data = pd.read_csv(train_SM3_clear_file)
    train_SM3_clear_features = train_SM3_clear_data.drop(['SWC'], axis=1)
    train_SM3_clear_targets = train_SM3_clear_data['SWC']
    #train rf model for clear-condition
    rf_clear_model_SM3 = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_clear_model_SM3.fit(train_SM3_clear_features, train_SM3_clear_targets)
    #predict SM
    array_SM1_out = rf_clear_model_SM1.predict(df_use_SM1)
    array_SM2_out = rf_clear_model_SM2.predict(df_use_SM2)
    array_SM3_out = rf_clear_model_SM3.predict(df_use_SM3)
    array_SM1_out = array_SM1_out / 100
    array_SM2_out = array_SM2_out / 100
    array_SM3_out = array_SM3_out / 100
    data_SM_out = pd.DataFrame({'Date': time_list, 'SM1(%)': array_SM1_out, 'SM2(%)': array_SM2_out, 'SM3(%)': array_SM3_out})
    SM_clear_record_name = temp_path + str(x) + '_SM_calculation_cloud_result.csv'
    data_SM_out.to_csv(SM_clear_record_name, index=False, sep=',')
    return data_SM_out

def calculate_SM_GFS_profile(GFS_use_path, GFS_record_path, record_path, lon, lat, starttime, endtime, planttime, cdl):
    #calculate the ET time series of a given series
    year_start = starttime[0:4]
    year_end = endtime[0:4]
    year_plant = planttime[0:4]
    doy_start = date2doy(int(year_start), int(starttime[4:6]), int(starttime[6:]))
    doy_plant = date2doy(int(year_plant), int(planttime[4:6]), int(planttime[6:]))
    doy_end = date2doy(int(year_end), int(endtime[4:6]), int(endtime[6:]))

    # start year, end year or plant year not in the same year means they are not of the same growing season
    if year_start != year_end or year_start != year_plant:
        return -1

    folder_names = glob.glob(GFS_use_path + '*')
    folder_names.sort()
    RS_NDVI_names = glob.glob(record_path + '*NDVI*')
    RS_NDVI_names.sort()
    start_RS_index_str = glob.glob(record_path + year_start + str(doy_start).zfill(3) + '_NDVI*')
    start_MET_index_str = glob.glob(GFS_use_path + year_start + str(doy_start).zfill(3))
    plant_index_str = glob.glob(GFS_use_path + year_plant + str(doy_plant).zfill(3))
    end_RS_index_str = glob.glob(record_path + year_end + str(doy_end).zfill(3) + '_NDVI*')
    end_MET_index_str = glob.glob(GFS_use_path + year_end + str(doy_end).zfill(3))

    # the start/plant date is not valid
    if start_MET_index_str == [] or plant_index_str ==[]:
        return -2
    elif start_RS_index_str == []:
        RS_NDVI_names_cy = glob.glob(record_path + year_start + '*NDVI*')
        RS_NDVI_names_cy.sort()
        start_RS_index_str=[RS_NDVI_names_cy[-1]]
    if end_MET_index_str == []:
        MET_names_cy = glob.glob(GFS_use_path + year_start + '*')
        MET_names_cy.sort()
        RS_NDVI_names_cy = glob.glob(record_path + year_start + '*NDVI*')
        RS_NDVI_names_cy.sort()
        end_MET_index_str = [MET_names_cy[-1]]
        end_RS_index_str = [RS_NDVI_names_cy[-1]]
    elif end_RS_index_str == []:
        RS_NDVI_names_cy = glob.glob(record_path + year_start + '*NDVI*')
        RS_NDVI_names_cy.sort()
        end_RS_index_str = [RS_NDVI_names_cy[-1]]

    #get the index of start/plant/end in the datalist
    start_index_RS = RS_NDVI_names.index(start_RS_index_str[0])
    start_index_MET = folder_names.index(start_MET_index_str[0])
    plant_index = folder_names.index(plant_index_str[0])
    end_index_RS = RS_NDVI_names.index(end_RS_index_str[0])
    end_index_MET = folder_names.index(end_MET_index_str[0])

    #generate the original data df
    data_DOY = []
    data_DSWrad = []
    data_DLWrad = []
    data_ULWrad = []
    data_Pres = []
    data_rh = []
    data_windspeed = []
    data_Ta = []
    data_Tamax = []
    data_Tamin = []
    data_LAI = []
    data_NDVI = []
    data_albedo = []
    data_emis = []
    data_fv = []
    data_LST = []
    data_agdd = []
    data_CDL = []
    data_PREP = []
    data_SM1 = []
    data_SM2 = []
    data_SM3 = []
    # list to record the time
    time_list = []
    cycle_count = 0
    #agdd start
    temp_file_name = glob.glob(GFS_record_path + year_start + str(doy_plant).zfill(3) + '_AGDD*')
    start_AGDD = get_pixel_value([lon], [lat], temp_file_name[0])

    RS_i = start_index_RS
    for MET_i in range(start_index_MET,end_index_MET+1):
        if RS_i > end_index_RS:
            RS_i = end_index_RS

        # get the time from filename and add the time to time list
        temp_folder_name = folder_names[MET_i]
        doy = temp_folder_name[-3:]
        temp_NDVI_name = RS_NDVI_names[RS_i]
        loc_index = temp_NDVI_name.find('/' + year_start )
        doy_RS = temp_NDVI_name[loc_index + 5: loc_index + 8]
        mmdd = JulianDate_to_MMDD(year_start, doy)
        time_list.append(year_start + mmdd)
        RS_i = RS_i + 1
        #DOY
        data_DOY = np.r_[data_DOY, int(doy)]
        #CDL
        data_CDL = np.r_[data_CDL, cdl]
        # read the data and add data to data_read array
        #NDVI
        temp_file_name = glob.glob(record_path + year_start + doy_RS + '_NDVI*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_NDVI = np.r_[data_NDVI, temp_value]
        #LAI
        temp_file_name = glob.glob(record_path + year_start + doy_RS + '_LAI*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_LAI = np.r_[data_LAI, temp_value]
        #albedo
        temp_file_name = glob.glob(record_path + year_start + doy_RS + '_albedo*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_albedo = np.r_[data_albedo, temp_value]
        #fv
        temp_file_name = glob.glob(record_path + year_start + doy_RS + '_fv*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_fv = np.r_[data_fv, temp_value]
        #Ta
        temp_file_name = glob.glob(temp_folder_name + '/*Tah_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_Ta = np.r_[data_Ta, temp_value]
        #DSWrad
        temp_file_name = glob.glob(temp_folder_name + '/*DSWradh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_DSWrad = np.r_[data_DSWrad, temp_value]
        #DLWrad
        temp_file_name = glob.glob(temp_folder_name + '/*DLWradh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_DLWrad = np.r_[data_DLWrad, temp_value]
        #data_Pres
        temp_file_name = glob.glob(temp_folder_name + '/*Presh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_Pres = np.r_[data_Pres, temp_value]
        #rh
        temp_file_name = glob.glob(temp_folder_name + '/*Relahmdyh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_rh = np.r_[data_rh, temp_value]
        #windspeed
        temp_file_name = glob.glob(temp_folder_name + '/*windspeedh_T23*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_windspeed = np.r_[data_windspeed, temp_value]
        #Tamax
        temp_file_name = glob.glob(temp_folder_name + '/*Tah_maxD*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_Tamax = np.r_[data_Tamax, temp_value]
        #Tamin
        temp_file_name = glob.glob(temp_folder_name + '/*Tah_minD*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_Tamin = np.r_[data_Tamin, temp_value]
        #AGDD
        temp_file_name = glob.glob(GFS_record_path + year_start + doy + '_AGDD*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_agdd = np.r_[data_agdd, [temp_value[0] - start_AGDD[0]]]
        # SM1
        temp_file_name = glob.glob(GFS_record_path + year_start + doy + '_SM1*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_SM1 = np.r_[data_SM1, [temp_value[0]*100]]
        # SM2
        temp_file_name = glob.glob(GFS_record_path + year_start + doy + '_SM2*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_SM2 = np.r_[data_SM2, [temp_value[0]*100]]
        # SM3
        temp_file_name = glob.glob(GFS_record_path + year_start + doy + '_SM3*')
        temp_value = get_pixel_value([lon], [lat], temp_file_name[0])
        data_SM3 = np.r_[data_SM3, [temp_value[0]*100]]
        cycle_count = cycle_count + 1
    # generate the df
    time_x = {'DOY': data_DOY}
    df = pd.DataFrame(time_x)
    df["DSWrad"] = data_DSWrad
    df["DLWrad"] = data_DLWrad
    df["Pres"] = data_Pres
    df["rh"] = data_rh
    df["windspeed"] = data_windspeed
    df["Ta"] = data_Ta
    df["Ta_max"] = data_Tamax
    df["Ta_min"] = data_Tamin
    df["LAI"] = data_LAI
    df["NDVI"] = data_NDVI
    df["albedo"] = data_albedo
    df["fv"] = data_fv
    df["CDL"] = data_CDL
    df["AGDD"] = data_agdd
    #df["PREP"] = data_PREP
    #df of soil moisture
    sm1_x = {'PSWC1': data_SM1}
    df_SM = pd.DataFrame(sm1_x)
    df_SM["PSWC2"] = data_SM2
    df_SM["PSWC3"] = data_SM3

    #generate PM parameters
    df_PM = generate_PM_para(df)
    df_PM.fillna(0, inplace=True)
    #generate training records
    df_use_SM1 = pd.concat([df, df_PM, df_SM], axis=1)
    df_use_SM2 = pd.concat([df, df_PM, df_SM], axis=1)
    df_use_SM3 = pd.concat([df, df_PM], axis=1)
    x = uuid.uuid4()
    temp_path = '/home/phao/Watersmart_2020/ET&SM_training/'
    training_record_name_SM1 = temp_path + str(x) + '_SM1_calculation_cloud.csv'
    training_record_name_SM2 = temp_path + str(x) + '_SM2_calculation_cloud.csv'
    training_record_name_SM3 = temp_path + str(x) + '_SM3_calculation_cloud.csv'
    df_use_SM1.to_csv(training_record_name_SM1, index=False, sep=',')
    df_use_SM2.to_csv(training_record_name_SM2, index=False, sep=',')
    df_use_SM3.to_csv(training_record_name_SM3, index=False, sep=',')

    #read training samples
    train_SM1_clear_file = record_path + 'SM1_train_fcst.csv'
    train_SM2_clear_file = record_path + 'SM2_train_fcst.csv'
    train_SM3_clear_file = record_path + 'SM3_train_fcst.csv'
    #SM1 training data for clear condition
    train_SM1_clear_data = pd.read_csv(train_SM1_clear_file)
    train_SM1_clear_features = train_SM1_clear_data.drop(['SWC'], axis=1)
    train_SM1_clear_targets = train_SM1_clear_data['SWC']
    #train rf model for clear-condition
    rf_clear_model_SM1 = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_clear_model_SM1.fit(train_SM1_clear_features, train_SM1_clear_targets)
    #SM2 training data for clear condition
    train_SM2_clear_data = pd.read_csv(train_SM2_clear_file)
    train_SM2_clear_features = train_SM2_clear_data.drop(['SWC'], axis=1)
    train_SM2_clear_targets = train_SM2_clear_data['SWC']
    #train rf model for clear-condition
    rf_clear_model_SM2 = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_clear_model_SM2.fit(train_SM2_clear_features, train_SM2_clear_targets)
    #SM3 training data for clear condition
    train_SM3_clear_data = pd.read_csv(train_SM3_clear_file)
    train_SM3_clear_features = train_SM3_clear_data.drop(['SWC'], axis=1)
    train_SM3_clear_targets = train_SM3_clear_data['SWC']
    #train rf model for clear-condition
    rf_clear_model_SM3 = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_clear_model_SM3.fit(train_SM3_clear_features, train_SM3_clear_targets)
    #predict SM
    array_SM1_out = rf_clear_model_SM1.predict(df_use_SM1)
    array_SM2_out = rf_clear_model_SM2.predict(df_use_SM2)
    array_SM3_out = rf_clear_model_SM3.predict(df_use_SM3)
    array_SM1_out = array_SM1_out / 100
    array_SM2_out = array_SM2_out / 100
    array_SM3_out = array_SM3_out / 100
    data_SM_out = pd.DataFrame({'Date': time_list, 'SM1(%)': array_SM1_out, 'SM2(%)': array_SM2_out, 'SM3(%)': array_SM3_out})
    SM_clear_record_name = temp_path + str(x) + '_SM_calculation_cloud_result.csv'
    data_SM_out.to_csv(SM_clear_record_name, index=False, sep=',')
    return data_SM_out

def calculate_ETSM_ANA_IMG(time):
    #time: doy of the date that needs to be calculated
    use_path = '/home/phao/Watersmart_2020/use/'
    product_path = '/home/phao/Watersmart_2020/product/'
    year = time[0:4]
    doy = time[4:7]
    mmdd = JulianDate_to_MMDD(year, doy)
    PREP_path = '/home/hzhao/data/output/MCET/'
    record_path = use_path + 'record/'
    cdl_path = '/home/phao/Watersmart_2020/CDL/'
    doy_path = use_path + time + '/'
    ET_clear_path = product_path + 'ET_clear/'
    ET_cloud_path = product_path + 'ET_cloud/'
    ET_IMG_path = product_path + 'final/ET/'
    SM_clear_path = product_path + 'SM_clear/'
    SM_cloud_path = product_path + 'SM_cloud/'
    SM_IMG_path = product_path + 'final/SM/'
    #from CDL path
    file_PREP = glob.glob(PREP_path + '*PREP_' + year + mmdd + '.tif' )
    file_CDL = glob.glob(cdl_path + '*' + year + '*.tif')
    file_cropmask = glob.glob(cdl_path + 'cropmask_ok.tif')
    #from record path
    file_AGDD = glob.glob(record_path + time + '*AGDD.tif')
    file_AGDD_corn0 = glob.glob(record_path + year + '130' + '*AGDD.tif')
    file_AGDD_soybean0 = glob.glob(record_path + year + '148' + '*AGDD.tif')
    file_AGDD_other0 = glob.glob(record_path + year + '140' + '*AGDD.tif')
    file_albedo_cloud = glob.glob(record_path + time + '*albedo*.tif')
    file_fv_cloud = glob.glob(record_path + time + '*fv*.tif')
    file_LAI_cloud = glob.glob(record_path + time + '*LAI*.tif')
    file_NDVI_cloud = glob.glob(record_path + time + '*NDVI*.tif')
    file_preSM1 = glob.glob(record_path +  time + '*SM1.tif')
    file_preSM2 = glob.glob(record_path + time + '*SM2.tif')
    file_preSM3 = glob.glob(record_path + time + '*SM3.tif')
    #from doy path
    file_albedo_clear = glob.glob(doy_path + time + '*albedo.tif')
    file_emis_clear = glob.glob(doy_path + time + '*emis.tif')
    file_fv_clear = glob.glob(doy_path + time + '*fv.tif')
    file_LAI_clear = glob.glob(doy_path + time + '*LAI.tif')
    file_LSTday_clear = glob.glob(doy_path + time + '*LSTday.tif')
    file_NDVI_clear = glob.glob(doy_path + time + '*NDVI.tif')
    file_DLWrad = glob.glob(doy_path + '*' + time + '*DLWradh*tif')
    file_DSWrad = glob.glob(doy_path + '*' + time + '*DSWradh*tif')
    file_ULWrad = glob.glob(doy_path + '*' + time + '*ULWradh*tif')
    file_Pres = glob.glob(doy_path + '*' + time + '*Presh*tif')
    file_psy = glob.glob(doy_path + '*' + time + '*psy*tif')
    file_Relahmdy = glob.glob(doy_path + '*' + time + '*Relahmdyh*tif')
    file_sswvp = glob.glob(doy_path + '*' + time + '*sswvp*tif')
    file_swvp = glob.glob(doy_path + '*' + time + '*swvp*tif')
    file_Tah = glob.glob(doy_path + '*' + time + '*Tah_T23*tif')
    file_Tamax = glob.glob(doy_path + '*' + time + '*Tah_maxD*tif')
    file_Tamin = glob.glob(doy_path + '*' + time + '*Tah_minD*tif')
    file_vpd = glob.glob(doy_path + '*' + time + '*vpd*tif')
    file_windspeed = glob.glob(doy_path + '*' + time + '*windspeedh*tif')
    file_wvp = glob.glob(doy_path + '*' + time + '*wvp*tif')
    #read files as array
    geofile = gdal.Open(file_CDL[0], gdal.GA_ReadOnly)
    array_CDL = readtiff(file_CDL[0])
    array_cropmask = readtiff(file_cropmask[0])
    array_AGDD = readtiff(file_AGDD[0])
    array_AGDD_corn0 = readtiff(file_AGDD_corn0[0])
    array_AGDD_soybean0 = readtiff(file_AGDD_soybean0[0])
    array_AGDD_other0 = readtiff(file_AGDD_other0[0])
    array_NDVI_cloud = readtiff(file_NDVI_cloud[0])
    array_fv_cloud = readtiff(file_fv_cloud[0])
    array_LAI_cloud = readtiff(file_LAI_cloud[0])
    array_albedo_cloud = readtiff(file_albedo_cloud[0])
    array_PREP = readtiff(file_PREP[0])
    array_preSM1 = readtiff(file_preSM1[0])
    array_preSM2 = readtiff(file_preSM2[0])
    array_preSM3 = readtiff(file_preSM3[0])
    array_NDVI_clear = readtiff(file_NDVI_clear[0])
    array_fv_clear = readtiff(file_fv_clear[0])
    array_LAI_clear = readtiff(file_LAI_clear[0])
    array_albedo_clear = readtiff(file_albedo_clear[0])
    array_LSTday_clear = readtiff(file_LSTday_clear[0])
    array_emis_clear = readtiff(file_emis_clear[0])
    array_DLWrad = readtiff(file_DLWrad[0])
    array_DSWrad = readtiff(file_DSWrad[0])
    array_ULWrad = readtiff(file_ULWrad[0])
    array_Pres = readtiff(file_Pres[0])
    array_psy = readtiff(file_psy[0])
    array_Relahmdy = readtiff(file_Relahmdy[0])
    array_sswvp = readtiff(file_sswvp[0])
    array_swvp = readtiff(file_swvp[0])
    array_Tah = readtiff(file_Tah[0])
    array_Tamax = readtiff(file_Tamax[0])
    array_Tamin = readtiff(file_Tamin[0])
    array_vpd = readtiff(file_vpd[0])
    array_windspeed = readtiff(file_windspeed[0])
    array_wvp = readtiff(file_wvp[0])
    #image size
    RS_size = array_NDVI_clear.shape
    MET_size = array_Tah.shape
    out_x = min(RS_size[0], MET_size[0])
    out_y = min(RS_size[1], MET_size[1])
    #output file names
    file_ET_clear = ET_clear_path + 'ET_clear_' + year + mmdd + '.tif'
    file_SM1_clear = SM_clear_path + 'SM1_clear_' + year + mmdd + '.tif'
    file_SM2_clear = SM_clear_path + 'SM2_clear_' + year + mmdd + '.tif'
    file_SM3_clear = SM_clear_path + 'SM3_clear_' + year + mmdd + '.tif'
    file_ET_cloud = ET_cloud_path + 'ET_cloud_' + year + mmdd + '.tif'
    file_SM1_cloud = SM_cloud_path + 'SM1_cloud_' + year + mmdd + '.tif'
    file_SM2_cloud = SM_cloud_path + 'SM2_cloud_' + year + mmdd + '.tif'
    file_SM3_cloud = SM_cloud_path + 'SM3_cloud_' + year + mmdd + '.tif'
    file_ET_combine = ET_IMG_path + 'ET_IMG_' + year + mmdd + '.tif'
    file_SM1_combine = SM_IMG_path + 'SM1_IMG_' + year + mmdd + '.tif'
    file_SM2_combine = SM_IMG_path + 'SM2_IMG_' + year + mmdd + '.tif'
    file_SM3_combine = SM_IMG_path + 'SM3_IMG_' + year + mmdd + '.tif'
    #define output arrays
    array_ET_clear = np.zeros([out_x, out_y])
    array_SM1_clear = np.zeros([out_x, out_y])
    array_SM2_clear = np.zeros([out_x, out_y])
    array_SM3_clear = np.zeros([out_x, out_y])
    array_ET_cloud = np.zeros([out_x, out_y])
    array_SM1_cloud = np.zeros([out_x, out_y])
    array_SM2_cloud = np.zeros([out_x, out_y])
    array_SM3_cloud = np.zeros([out_x, out_y])
    #read training samples and train models for ET and SM
    # read training samples
    train_ET_clear_file = record_path + 'ET_train_clear.csv'
    train_SM1_clear_file = record_path + 'SM1_train_clear.csv'
    train_SM2_clear_file = record_path + 'SM2_train_clear.csv'
    train_SM3_clear_file = record_path + 'SM3_train_clear.csv'
    train_ET_cloud_file = record_path + 'ET_train_cloud.csv'
    train_SM1_cloud_file = record_path + 'SM1_train_cloud.csv'
    train_SM2_cloud_file = record_path + 'SM2_train_cloud.csv'
    train_SM3_cloud_file = record_path + 'SM3_train_cloud.csv'
    # ET training data for clear condition
    train_ET_clear_data = pd.read_csv(train_ET_clear_file)
    train_ET_clear_features = train_ET_clear_data.drop(['LE_CORR'], axis=1)
    train_ET_clear_targets = train_ET_clear_data['LE_CORR']
    rf_clear_model_ET = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_clear_model_ET.fit(train_ET_clear_features, train_ET_clear_targets)
    # SM1 training data for clear condition
    train_SM1_clear_data = pd.read_csv(train_SM1_clear_file)
    train_SM1_clear_features = train_SM1_clear_data.drop(['SWC'], axis=1)
    train_SM1_clear_targets = train_SM1_clear_data['SWC']
    rf_clear_model_SM1 = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_clear_model_SM1.fit(train_SM1_clear_features, train_SM1_clear_targets)
    # SM2 training data for clear condition
    train_SM2_clear_data = pd.read_csv(train_SM2_clear_file)
    train_SM2_clear_features = train_SM2_clear_data.drop(['SWC'], axis=1)
    train_SM2_clear_targets = train_SM2_clear_data['SWC']
    rf_clear_model_SM2 = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_clear_model_SM2.fit(train_SM2_clear_features, train_SM2_clear_targets)
    # SM3 training data for clear condition
    train_SM3_clear_data = pd.read_csv(train_SM3_clear_file)
    train_SM3_clear_features = train_SM3_clear_data.drop(['SWC'], axis=1)
    train_SM3_clear_targets = train_SM3_clear_data['SWC']
    rf_clear_model_SM3 = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_clear_model_SM3.fit(train_SM3_clear_features, train_SM3_clear_targets)
    # ET training data for cloud prediction
    train_ET_cloud_data = pd.read_csv(train_ET_cloud_file)
    train_ET_cloud_features = train_ET_cloud_data.drop(['LE_CORR'], axis=1)
    train_ET_cloud_targets = train_ET_cloud_data['LE_CORR']
    rf_cloud_model_ET = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_cloud_model_ET.fit(train_ET_cloud_features, train_ET_cloud_targets)
    # SM1 training data for clear condition
    train_SM1_cloud_data = pd.read_csv(train_SM1_cloud_file)
    train_SM1_cloud_features = train_SM1_cloud_data.drop(['SWC'], axis=1)
    train_SM1_cloud_targets = train_SM1_cloud_data['SWC']
    rf_cloud_model_SM1 = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_cloud_model_SM1.fit(train_SM1_cloud_features, train_SM1_cloud_targets)
    # SM2 training data for clear condition
    train_SM2_cloud_data = pd.read_csv(train_SM2_cloud_file)
    train_SM2_cloud_features = train_SM2_cloud_data.drop(['SWC'], axis=1)
    train_SM2_cloud_targets = train_SM2_cloud_data['SWC']
    rf_cloud_model_SM2 = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_cloud_model_SM2.fit(train_SM2_cloud_features, train_SM2_cloud_targets)
    # SM3 training data for clear condition
    train_SM3_cloud_data = pd.read_csv(train_SM3_cloud_file)
    train_SM3_cloud_features = train_SM3_cloud_data.drop(['SWC'], axis=1)
    train_SM3_cloud_targets = train_SM3_cloud_data['SWC']
    rf_cloud_model_SM3 = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_cloud_model_SM3.fit(train_SM3_cloud_features, train_SM3_cloud_targets)
    #calculate ET and SM
    for i in range(0,out_x):
        doy_array = np.zeros(out_y) + int(doy)
        listx = {'DOY': doy_array}
        df_clear_temp = pd.DataFrame(listx)
        df_clear_temp["DSWrad"] = array_DSWrad[i, 0:out_y]
        df_clear_temp["DLWrad"] = array_DLWrad[i,0:out_y]
        df_clear_temp["ULWrad"] = array_ULWrad[i, 0:out_y]
        df_clear_temp["Pres"] = array_Pres[i,0:out_y]
        df_clear_temp["rh"] = array_Relahmdy[i,0:out_y]
        df_clear_temp["windspeed"] = array_windspeed[i,0:out_y]
        df_clear_temp["Ta"] = array_Tah[i,0:out_y]
        df_clear_temp["Ta_max"] = array_Tamax[i,0:out_y]
        df_clear_temp["Ta_min"] = array_Tamax[i,0:out_y]
        df_clear_temp["LAI"] = array_LAI_clear[i,0:out_y]
        df_clear_temp["NDVI"] = array_NDVI_clear[i,0:out_y]
        df_clear_temp["albedo"] = array_albedo_clear[i,0:out_y]
        df_clear_temp["emis"] = array_emis_clear[i, 0:out_y]
        df_clear_temp["fv"] = array_fv_clear[i,0:out_y]
        df_clear_temp["LST"] = array_LSTday_clear[i, 0:out_y]
        df_clear_temp["CDL"] = array_CDL[i,0:out_y]
        #AGDD
        AGDD_temp = array_AGDD[i, 0:out_y]
        AGDD_start = AGDD_temp - AGDD_temp
        AGDD_corn0 = array_AGDD_corn0[i, 0:out_y]
        AGDD_soybean0 = array_AGDD_soybean0[i, 0:out_y]
        AGDD_other0 = array_AGDD_other0[i, 0:out_y]
        AGDD_start[np.where(array_CDL[i, 0:out_y] == 1)] = AGDD_corn0[np.where(array_CDL[i, 0:out_y] == 1)]
        AGDD_start[np.where(array_CDL[i, 0:out_y] == 5)] = AGDD_soybean0[np.where(array_CDL[i, 0:out_y] == 5)]
        AGDD_start[np.where(array_CDL[i, 0:out_y] == 0)] = AGDD_other0[np.where(array_CDL[i, 0:out_y] == 0)]
        df_clear_temp["AGDD"] = AGDD_temp - AGDD_start
        #cropmask
        crop_mask = array_cropmask[i, 0:out_y]
        #PREP and SM
        sm1_x = {'PREP': array_PREP[i, 0:out_y]}
        df_SM = pd.DataFrame(sm1_x)
        df_SM["PSWC1"] = array_preSM1[i, 0:out_y] * 100
        df_SM["PSWC2"] = array_preSM2[i, 0:out_y] * 100
        df_SM["PSWC3"] = array_preSM3[i, 0:out_y] * 100
        #model variables
        df_ESVEP = generate_ESVEP_para(df_clear_temp)
        df_ESVEP.fillna(0, inplace=True)
        df_ESVEP = df_ESVEP.replace([np.inf, -np.inf], 0)
        #prediction variables for clear sky ET and SM, used for ET and SM calculation
        df_clear_ET = pd.concat([df_clear_temp, df_ESVEP], axis=1)
        df_clear_SM1 = pd.concat([df_clear_temp, df_ESVEP, df_SM], axis=1)
        df_clear_SM2 = pd.concat([df_clear_temp, df_ESVEP, df_SM], axis=1)
        df_clear_SM3 = pd.concat([df_clear_temp, df_ESVEP], axis=1)
        df_clear_SM3["PREP"] = array_PREP[i, 0:out_y]
        doy_array = np.zeros(out_y) + int(doy)
        df_cloud_temp = pd.DataFrame(listx)
        df_cloud_temp["DSWrad"] = array_DSWrad[i, 0:out_y]
        df_cloud_temp["DLWrad"] = array_DLWrad[i,0:out_y]
        df_cloud_temp["Pres"] = array_Pres[i,0:out_y]
        df_cloud_temp["rh"] = array_Relahmdy[i,0:out_y]
        df_cloud_temp["windspeed"] = array_windspeed[i,0:out_y]
        df_cloud_temp["Ta"] = array_Tah[i,0:out_y]
        df_cloud_temp["Ta_max"] = array_Tamax[i,0:out_y]
        df_cloud_temp["Ta_min"] = array_Tamax[i,0:out_y]
        df_cloud_temp["LAI"] = array_LAI_cloud[i,0:out_y]
        df_cloud_temp["NDVI"] = array_NDVI_cloud[i,0:out_y]
        df_cloud_temp["albedo"] = array_albedo_cloud[i,0:out_y]
        #df_cloud_temp["emis"] = array_emis_clear[i, 0:out_y]
        df_cloud_temp["fv"] = array_fv_cloud[i,0:out_y]
        #df_cloud_temp["LST"] = array_LSTday_clear[i, 0:out_y]
        df_cloud_temp["CDL"] = array_CDL[i,0:out_y]
        #AGDD
        AGDD_temp = array_AGDD[i, 0:out_y]
        AGDD_start = AGDD_temp - AGDD_temp
        AGDD_corn0 = array_AGDD_corn0[i, 0:out_y]
        AGDD_soybean0 = array_AGDD_soybean0[i, 0:out_y]
        AGDD_other0 = array_AGDD_other0[i, 0:out_y]
        AGDD_start[np.where(array_CDL[i, 0:out_y] == 1)] = AGDD_corn0[np.where(array_CDL[i, 0:out_y] == 1)]
        AGDD_start[np.where(array_CDL[i, 0:out_y] == 5)] = AGDD_soybean0[np.where(array_CDL[i, 0:out_y] == 5)]
        AGDD_start[np.where(array_CDL[i, 0:out_y] == 0)] = AGDD_other0[np.where(array_CDL[i, 0:out_y] == 0)]
        df_cloud_temp["AGDD"] = AGDD_temp - AGDD_start
        #cropmask
        crop_mask = array_cropmask[i, 0:out_y]
        #PREP and SM
        sm1_x = {'PREP': array_PREP[i, 0:out_y]}
        df_SM = pd.DataFrame(sm1_x)
        df_SM["PSWC1"] = array_preSM1[i, 0:out_y] * 100
        df_SM["PSWC2"] = array_preSM2[i, 0:out_y] * 100
        df_SM["PSWC3"] = array_preSM3[i, 0:out_y] * 100
        #df_SM["PREP"] = array_PREP[i, 0:out_y]
        #model variables
        df_PM = generate_PM_para(df_cloud_temp)
        df_PM.fillna(0, inplace=True)
        df_PM = df_PM.replace([np.inf, -np.inf], 0)
        #prediction variables for clear sky ET and SM, used for ET and SM calculation
        df_cloud_ET = pd.concat([df_cloud_temp, df_PM], axis=1)
        df_cloud_SM1 = pd.concat([df_cloud_temp, df_PM, df_SM], axis=1)
        df_cloud_SM2 = pd.concat([df_cloud_temp, df_PM, df_SM], axis=1)
        df_cloud_SM3 = pd.concat([df_cloud_temp, df_PM], axis=1)
        df_cloud_SM3["PREP"] = array_PREP[i, 0:out_y]
        # predict ET and SM
        #ET clear
        array_LE_clear_temp = rf_clear_model_ET.predict(df_clear_ET)
        array_AETH_temp = 0.408 * array_LE_clear_temp * 3600 / 1000000
        array_AETD_temp = ETtemp2daily_array(array_AETH_temp, doy)
        array_LST_temp = array_LSTday_clear[i, 0:out_y]
        array_cropmask_temp = array_cropmask[i, 0:out_y]
        array_AETD_temp[np.where(array_LST_temp==0)] = 0
        #array_AETD_temp[np.where(array_cropmask_temp == 0)] = 0
        array_ET_clear[i,0:out_y]=array_AETD_temp
        #SM1 clear
        array_SM1_clear_temp = rf_clear_model_SM1.predict(df_clear_SM1)
        array_SM1_clear_temp[np.where(array_LST_temp==0)] = 0
        #array_SM1_clear_temp[np.where(array_cropmask_temp == 0)] = 0
        array_SM1_clear[i,0:out_y]=array_SM1_clear_temp
        #SM2 clear
        array_SM2_clear_temp = rf_clear_model_SM2.predict(df_clear_SM2)
        array_SM2_clear_temp[np.where(array_LST_temp==0)] = 0
        #array_SM2_clear_temp[np.where(array_cropmask_temp == 0)] = 0
        array_SM2_clear[i,0:out_y]=array_SM2_clear_temp
        #SM3 clear
        array_SM3_clear_temp = rf_clear_model_SM3.predict(df_clear_SM3)
        array_SM3_clear_temp[np.where(array_LST_temp==0)] = 0
        #array_SM3_clear_temp[np.where(array_cropmask_temp == 0)] = 0
        array_SM3_clear[i,0:out_y]=array_SM3_clear_temp
        #ET cloud
        array_LE_cloud_temp = rf_cloud_model_ET.predict(df_cloud_ET)
        array_AETH_temp = 0.408 * array_LE_cloud_temp * 3600 / 1000000
        array_AETD_temp = ETtemp2daily_array(array_AETH_temp, doy)
        array_cropmask_temp = array_cropmask[i, 0:out_y]
        #array_AETD_temp[np.where(array_cropmask_temp == 0)] = 0
        array_ET_cloud[i,0:out_y]=array_AETD_temp
        #SM1 cloud
        array_SM1_cloud_temp = rf_cloud_model_SM1.predict(df_cloud_SM1)
        #array_SM1_cloud_temp[np.where(array_cropmask_temp == 0)] = 0
        array_SM1_cloud[i,0:out_y]=array_SM1_cloud_temp
        #SM2 cloud
        array_SM2_cloud_temp = rf_cloud_model_SM2.predict(df_cloud_SM2)
        #array_SM2_cloud_temp[np.where(array_cropmask_temp == 0)] = 0
        array_SM2_cloud[i,0:out_y]=array_SM2_cloud_temp
        #SM3 cloud
        array_SM3_cloud_temp = rf_cloud_model_SM3.predict(df_cloud_SM3)
        #array_SM3_cloud_temp[np.where(array_cropmask_temp == 0)] = 0
        array_SM3_cloud[i,0:out_y]=array_SM3_cloud_temp
    #output files
    array_SM1_clear = array_SM1_clear / 100
    array_SM2_clear = array_SM2_clear / 100
    array_SM3_clear = array_SM3_clear / 100
    array_SM1_cloud = array_SM1_cloud / 100
    array_SM2_cloud = array_SM2_cloud / 100
    array_SM3_cloud = array_SM3_cloud / 100
    #combine image
    array_ET_combine = array_ET_clear.copy()
    array_ET_combine[np.where(array_ET_clear==0)] = array_ET_cloud[np.where(array_ET_clear==0)]
    array_SM1_combine = array_SM1_clear.copy()
    array_SM1_combine[np.where(array_SM1_clear == 0)] = array_SM1_cloud[np.where(array_SM1_clear == 0)]
    array_SM2_combine = array_SM2_clear.copy()
    array_SM2_combine[np.where(array_SM2_clear == 0)] = array_SM2_cloud[np.where(array_SM2_clear == 0)]
    array_SM3_combine = array_SM3_clear.copy()
    array_SM3_combine[np.where(array_SM3_clear == 0)] = array_SM3_cloud[np.where(array_SM3_clear == 0)]
    #ET clear
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(file_ET_clear, out_y, out_x, 1, gdal.GDT_Float32)
    outRaster.SetGeoTransform(geofile.GetGeoTransform())
    outRaster.SetProjection(geofile.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_ET_clear)
    outRaster = None
    #SM1 clear
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(file_SM1_clear, out_y, out_x, 1, gdal.GDT_Float32)
    outRaster.SetGeoTransform(geofile.GetGeoTransform())
    outRaster.SetProjection(geofile.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_SM1_clear)
    outRaster = None
    #SM2 clear
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(file_SM2_clear, out_y, out_x, 1, gdal.GDT_Float32)
    outRaster.SetGeoTransform(geofile.GetGeoTransform())
    outRaster.SetProjection(geofile.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_SM2_clear)
    outRaster = None
    #SM3 clear
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(file_SM3_clear, out_y, out_x, 1, gdal.GDT_Float32)
    outRaster.SetGeoTransform(geofile.GetGeoTransform())
    outRaster.SetProjection(geofile.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_SM3_clear)
    outRaster = None
    #ET clear
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(file_ET_cloud, out_y, out_x, 1, gdal.GDT_Float32)
    outRaster.SetGeoTransform(geofile.GetGeoTransform())
    outRaster.SetProjection(geofile.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_ET_cloud)
    outRaster = None
    #SM1 clear
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(file_SM1_cloud, out_y, out_x, 1, gdal.GDT_Float32)
    outRaster.SetGeoTransform(geofile.GetGeoTransform())
    outRaster.SetProjection(geofile.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_SM1_cloud)
    outRaster = None
    #SM2 clear
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(file_SM2_cloud, out_y, out_x, 1, gdal.GDT_Float32)
    outRaster.SetGeoTransform(geofile.GetGeoTransform())
    outRaster.SetProjection(geofile.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_SM2_cloud)
    outRaster = None
    #SM3 clear
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(file_SM3_cloud, out_y, out_x, 1, gdal.GDT_Float32)
    outRaster.SetGeoTransform(geofile.GetGeoTransform())
    outRaster.SetProjection(geofile.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_SM3_cloud)
    outRaster = None
    #ET combine
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(file_ET_combine, out_y, out_x, 1, gdal.GDT_Float32)
    outRaster.SetGeoTransform(geofile.GetGeoTransform())
    outRaster.SetProjection(geofile.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_ET_combine)
    outRaster = None
    #SM1 combine
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(file_SM1_combine, out_y, out_x, 1, gdal.GDT_Float32)
    outRaster.SetGeoTransform(geofile.GetGeoTransform())
    outRaster.SetProjection(geofile.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_SM1_combine)
    outRaster = None
    #SM2 combine
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(file_SM2_combine, out_y, out_x, 1, gdal.GDT_Float32)
    outRaster.SetGeoTransform(geofile.GetGeoTransform())
    outRaster.SetProjection(geofile.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_SM2_combine)
    outRaster = None
    #SM3 combine
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(file_SM3_combine, out_y, out_x, 1, gdal.GDT_Float32)
    outRaster.SetGeoTransform(geofile.GetGeoTransform())
    outRaster.SetProjection(geofile.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_SM3_combine)
    outRaster = None
    return 0

def ndvi_profile(b4, b3):
    ndvi = (b4-b3 + 0.0001)/(b4+b3 + 0.0001)
    ndvi[np.where(b4==0)] = 0
    return ndvi

def ndvi_fv_profile(ndvi):
    # @ ndvi: NDVI used to calculate fv
    #fv = ndvi
    fv = pow(( ndvi - 0.2 ) / ( 0.86 -0.2 ), 2)
    fv[np.where(ndvi < 0.2)]=0
    fv[np.where(ndvi > 0.86)]=1
    return fv

def ndvi_emis_profile(ndvi):
    # @ ndvi: NDVI used to calculate fv
    #emis = ndvi
    emis = 1.0094 + 0.047 * np.log(ndvi)
    emis[np.where(ndvi <= 0)]=0.95
    emis[np.where(ndvi > 0) and np.where(ndvi < 0.157)] = 0.97
    emis[np.where(ndvi > 0.727)]=0.986
    return emis

def ULWrad_profile(emis, Ta):
    # @ ndvi: NDVI used to calculate fv
    #emis = ndvi
    ULW = emis * 5.67 * pow(10, -8) * pow(Ta, 4)
    #ULW[np.where(emis == 0)]=0
    #ULW[np.where(ndvi > 0.86)]=0
    return ULW

def LT_albedo_profile(B1, B2):
    # @ ndvi: NDVI used to calculate fv
    #emis = ndvi
    albedo = 0.0029 + 0.6601 * B1 + 0.3391 * B2
    #ULW[np.where(emis == 0)]=0
    #ULW[np.where(ndvi > 0.86)]=0
    return albedo

def calculate_ETSM_ANA_IMG_30(time):
    #time: doy of the date that needs to be calculated
    LT_path = '/home/phao/Watersmart_2020/30m/Repro/P030R031/'
    tmp_path = '/home/phao/Watersmart_2020/30m/Repro/tmp/'
    product_path = '/home/phao/Watersmart_2020/30m/Repro/product/P030R031/'
    training_path = '/home/phao/Watersmart_2020/30m/Repro/training/'
    year = time[0:4]
    doy = time[4:7]
    mmdd = JulianDate_to_MMDD(year, doy)
    #PREP_path = '/home/hzhao/data/output/MCET/'
    #record_path = use_path + 'record/'
    cdl_path = '/home/phao/Watersmart_2020/30m/Repro/'
    #doy_path = use_path + time + '/'
    ET_clear_path = product_path + 'ET/'
    #ET_cloud_path = product_path + 'ET_cloud/'
    SM_clear_path = product_path + 'SM/'
    #SM_cloud_path = product_path + 'SM_cloud/'
    #from CDL path
    #file_PREP = glob.glob(PREP_path + '*PREP_' + year + mmdd + '.tif' )
    file_CDL = glob.glob(cdl_path + '*' + year + '_use*.tif')
    #file_cropmask = glob.glob(cdl_path + 'cropmask_ok.tif')
    #from record path
    file_AGDD = glob.glob(tmp_path + time + '_AGDD_recordfile.tif')
    file_AGDD_corn0 = glob.glob(tmp_path + year + '130' + '_AGDD_recordfile.tif')
    file_AGDD_soybean0 = glob.glob(tmp_path + year + '148' + '_AGDD_recordfile.tif')
    file_AGDD_other0 = glob.glob(tmp_path + year + '140' + '_AGDD_recordfile.tif')
    file_albedo_cloud = glob.glob(tmp_path + time + '_albedo*recordfile.tif')
    file_fv_cloud = glob.glob(tmp_path + time + '_fv*recordfile.tif')
    file_LAI_cloud = glob.glob(tmp_path + time + '_LAI*recordfile.tif')
    file_NDVI_cloud = glob.glob(tmp_path + time + '_NDVI*recordfile.tif')
    file_preSM1 = glob.glob(tmp_path +  time + '_SM1_recordfile.tif')
    file_preSM2 = glob.glob(tmp_path + time + '_SM2_recordfile.tif')
    file_preSM3 = glob.glob(tmp_path + time + '_SM3_recordfile.tif')
    #from doy path
    file_albedo_clear = glob.glob(tmp_path + time + '_albedo_doypath.tif')
    file_emis_clear = glob.glob(tmp_path + time + '_emis_doypath.tif')
    file_fv_clear = glob.glob(tmp_path + time + '_fv_doypath.tif')
    file_LAI_clear = glob.glob(tmp_path + time + '_LAI_doypath.tif')
    file_LSTday_clear = glob.glob(tmp_path + time + '_LSTday_doypath.tif')
    file_LSTNoah_clear = glob.glob(tmp_path + time + '_LST_Noah_doypath.tif')
    file_NDVI_clear = glob.glob(tmp_path + time + '_NDVI_doypath.tif')
    file_DLWrad = glob.glob(tmp_path + '*' + time + '*DLWradh*doypath.tif')
    file_DSWrad = glob.glob(tmp_path + '*' + time + '*DSWradh*doypath.tif')
    file_ULWrad = glob.glob(tmp_path + '*' + time + '*ULWradh*doypath.tif')
    file_Pres = glob.glob(tmp_path + '*' + time + '*Presh*doypath.tif')
    file_psy = glob.glob(tmp_path + '*' + time + '*psy*doypath.tif')
    file_Relahmdy = glob.glob(tmp_path + '*' + time + '*Relahmdyh*doypath.tif')
    file_sswvp = glob.glob(tmp_path + '*' + time + '*sswvp*doypath.tif')
    file_swvp = glob.glob(tmp_path + '*' + time + '*swvp*doypath.tif')
    file_Tah = glob.glob(tmp_path + '*' + time + '*Tah_T23*doypath.tif')
    file_Tamax = glob.glob(tmp_path + '*' + time + '*Tah_maxD*doypath.tif')
    file_Tamin = glob.glob(tmp_path + '*' + time + '*Tah_minD*doypath.tif')
    file_vpd = glob.glob(tmp_path + '*' + time + '*vpd*doypath.tif')
    file_windspeed = glob.glob(tmp_path + '*' + time + '*windspeedh*doypath.tif')
    file_wvp = glob.glob(tmp_path + '*' + time + '*wvp*doypath.tif')
    file_LT = glob.glob(LT_path + time + '*.tif')
    #read files as array
    geofile = gdal.Open(file_CDL[0], gdal.GA_ReadOnly)
    array_CDL = readtiff(file_CDL[0])
    #array_cropmask = readtiff(file_cropmask[0])
    array_AGDD = readtiff(file_AGDD[0])
    array_AGDD_corn0 = readtiff(file_AGDD_corn0[0])
    array_AGDD_soybean0 = readtiff(file_AGDD_soybean0[0])
    array_AGDD_other0 = readtiff(file_AGDD_other0[0])
    array_NDVI_cloud = readtiff(file_NDVI_cloud[0])
    array_fv_cloud = readtiff(file_fv_cloud[0])
    array_LAI_cloud = readtiff(file_LAI_cloud[0])
    array_albedo_cloud = readtiff(file_albedo_cloud[0])
    #array_PREP = readtiff(file_PREP[0])
    array_preSM1 = readtiff(file_preSM1[0])
    array_preSM2 = readtiff(file_preSM2[0])
    array_preSM3 = readtiff(file_preSM3[0])
    array_NDVI_clear = readtiff(file_NDVI_clear[0])
    array_fv_clear = readtiff(file_fv_clear[0])
    array_LAI_clear = readtiff(file_LAI_clear[0])
    array_albedo_clear = readtiff(file_albedo_clear[0])
    array_LSTday_clear = readtiff(file_LSTday_clear[0])
    array_LSTNoah_clear = readtiff(file_LSTNoah_clear[0])
    array_emis_clear = readtiff(file_emis_clear[0])
    array_DLWrad = readtiff(file_DLWrad[0])
    array_DSWrad = readtiff(file_DSWrad[0])
    array_ULWrad = readtiff(file_ULWrad[0])
    array_Pres = readtiff(file_Pres[0])
    array_psy = readtiff(file_psy[0])
    array_Relahmdy = readtiff(file_Relahmdy[0])
    array_sswvp = readtiff(file_sswvp[0])
    array_swvp = readtiff(file_swvp[0])
    array_Tah = readtiff(file_Tah[0])
    array_Tamax = readtiff(file_Tamax[0])
    array_Tamin = readtiff(file_Tamin[0])
    array_vpd = readtiff(file_vpd[0])
    array_windspeed = readtiff(file_windspeed[0])
    array_wvp = readtiff(file_wvp[0])
    #read LT images
    array_LTB1, array_LTB2,array_LTB3,array_LTB4,  = readtiff4(file_LT[0])
    #image size
    RS_size = array_NDVI_clear.shape
    MET_size = array_Tah.shape
    LT_size = array_LTB1.shape
    out_x = min(RS_size[0], MET_size[0], LT_size[0])
    out_y = min(RS_size[1], MET_size[1], LT_size[1])
    #output file names
    file_ET = ET_clear_path + 'ET_' + year + mmdd + '.tif'
    file_SM1 = SM_clear_path + 'SM1_' + year + mmdd + '.tif'
    file_SM2 = SM_clear_path + 'SM2_' + year + mmdd + '.tif'
    file_SM3 = SM_clear_path + 'SM3_' + year + mmdd + '.tif'
    #define output arrays
    array_ET_clear = np.zeros([out_x, out_y])
    array_SM1_clear = np.zeros([out_x, out_y])
    array_SM2_clear = np.zeros([out_x, out_y])
    array_SM3_clear = np.zeros([out_x, out_y])
    #read training samples and train models for ET and SM
    # read training samples
    train_ET_clear_file = training_path + 'ET_train_clear.csv'
    train_SM1_clear_file = training_path + 'SM1_train_clear.csv'
    train_SM2_clear_file = training_path + 'SM2_train_clear.csv'
    train_SM3_clear_file = training_path + 'SM3_train_clear.csv'
    # ET training data for clear condition
    train_ET_clear_data = pd.read_csv(train_ET_clear_file)
    train_ET_clear_features = train_ET_clear_data.drop(['LE_CORR'], axis=1)
    train_ET_clear_targets = train_ET_clear_data['LE_CORR']
    rf_clear_model_ET = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_clear_model_ET.fit(train_ET_clear_features, train_ET_clear_targets)
    # SM1 training data for clear condition
    train_SM1_clear_data = pd.read_csv(train_SM1_clear_file)
    train_SM1_clear_features = train_SM1_clear_data.drop(['SWC'], axis=1)
    train_SM1_clear_targets = train_SM1_clear_data['SWC']
    rf_clear_model_SM1 = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_clear_model_SM1.fit(train_SM1_clear_features, train_SM1_clear_targets)
    # SM2 training data for clear condition
    train_SM2_clear_data = pd.read_csv(train_SM2_clear_file)
    train_SM2_clear_features = train_SM2_clear_data.drop(['SWC'], axis=1)
    train_SM2_clear_targets = train_SM2_clear_data['SWC']
    rf_clear_model_SM2 = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_clear_model_SM2.fit(train_SM2_clear_features, train_SM2_clear_targets)
    # SM3 training data for clear condition
    train_SM3_clear_data = pd.read_csv(train_SM3_clear_file)
    train_SM3_clear_features = train_SM3_clear_data.drop(['SWC'], axis=1)
    train_SM3_clear_targets = train_SM3_clear_data['SWC']
    rf_clear_model_SM3 = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_clear_model_SM3.fit(train_SM3_clear_features, train_SM3_clear_targets)
    #calculate ET and SM
    for i in range(0,out_x):
        doy_array = np.zeros(out_y) + int(doy)
        listx = {'DOY': doy_array}
        df_clear_temp = pd.DataFrame(listx)
        df_clear_temp["DSWrad"] = array_DSWrad[i, 0:out_y]
        df_clear_temp["DLWrad"] = array_DLWrad[i, 0:out_y]
        df_clear_temp["Pres"] = array_Pres[i, 0:out_y]
        df_clear_temp["rh"] = array_Relahmdy[i, 0:out_y]
        df_clear_temp["windspeed"] = array_windspeed[i, 0:out_y]
        df_clear_temp["Ta"] = array_Tah[i, 0:out_y]
        df_clear_temp["Ta_max"] = array_Tamax[i, 0:out_y]
        df_clear_temp["Ta_min"] = array_Tamax[i, 0:out_y]
        df_clear_temp["CDL"] = array_CDL[i, 0:out_y]
        # AGDD
        AGDD_temp = array_AGDD[i, 0:out_y]
        AGDD_start = AGDD_temp - AGDD_temp
        AGDD_corn0 = array_AGDD_corn0[i, 0:out_y]
        AGDD_soybean0 = array_AGDD_soybean0[i, 0:out_y]
        AGDD_other0 = array_AGDD_other0[i, 0:out_y]
        AGDD_start[np.where(array_CDL[i, 0:out_y] == 1)] = AGDD_corn0[np.where(array_CDL[i, 0:out_y] == 1)]
        AGDD_start[np.where(array_CDL[i, 0:out_y] == 5)] = AGDD_soybean0[np.where(array_CDL[i, 0:out_y] == 5)]
        AGDD_start[np.where(array_CDL[i, 0:out_y] == 0)] = AGDD_other0[np.where(array_CDL[i, 0:out_y] == 0)]
        df_clear_temp["AGDD"] = AGDD_temp - AGDD_start
        # LAI
        df_clear_temp["LAI"] = array_LAI_cloud[i, 0:out_y]
        # df_clear_temp["albedo"] = array_albedo_cloud[i, 0:out_y]
        # LT NDVI
        array_LTB1[np.where(array_LTB1 == -9999)] = 0
        array_LTB1[np.where(array_LTB1 > 10000)] = 10000
        array_LTB2[np.where(array_LTB2 == -9999)] = 0
        array_LTB2[np.where(array_LTB2 > 10000)] = 10000
        array_LTB3[np.where(array_LTB3 == -9999)] = 0
        array_LTB3[np.where(array_LTB3 > 10000)] = 10000
        array_LTB4[np.where(array_LTB4 == -9999)] = 0
        array_LTB4[np.where(array_LTB4 > 10000)] = 10000
        LT_NDVI = ndvi_profile(array_LTB4[i, 0:out_y], array_LTB3[i, 0:out_y])
        LT_fv = ndvi_fv_profile(LT_NDVI)
        LT_fv[np.where(LT_NDVI == 0)] = 0
        LT_emis = ndvi_emis_profile(LT_NDVI)
        LT_emis[np.where(LT_NDVI == 0)] = 0
        LT_emis[np.where(LT_emis > 1)] = 0.9999
        LT_ULWrad = ULWrad_profile(LT_emis, array_Tah[i, 0:out_y])
        LT_ULWrad[np.where(LT_NDVI == 0)] = 0
        LT_albedo = LT_albedo_profile(array_LTB1[i, 0:out_y].astype(np.float32) / 10000,
                                      array_LTB3[i, 0:out_y].astype(np.float32) / 10000)
        LT_albedo[np.where(LT_NDVI == 0)] = 0
        df_clear_temp["NDVI"] = LT_NDVI
        df_clear_temp["emis"] = LT_emis
        df_clear_temp["fv"] = array_fv_clear[i, 0:out_y]
        df_clear_temp["ULWrad"] = LT_ULWrad
        df_clear_temp["albedo"] = LT_albedo
        # LST
        MODIS_LST = array_LSTday_clear[i, 0:out_y]
        Noah_LST = array_LSTNoah_clear[i, 0:out_y]
        LST_use = MODIS_LST
        LST_use[np.where(MODIS_LST == 0)] = Noah_LST[np.where(MODIS_LST == 0)]
        df_clear_temp["LST"] = array_LSTday_clear[i, 0:out_y]
        sm1_x = {'PSWC1': array_preSM1[i, 0:out_y] * 100}
        df_SM = pd.DataFrame(sm1_x)
        # df_SM["PSWC1"] = array_preSM1[i, 0:out_y] * 100
        df_SM["PSWC2"] = array_preSM2[i, 0:out_y] * 100
        df_SM["PSWC3"] = array_preSM3[i, 0:out_y] * 100
        # model variables
        df_ESVEP = generate_ESVEP_para(df_clear_temp)
        df_ESVEP.fillna(0, inplace=True)
        df_ESVEP = df_ESVEP.replace([np.inf, -np.inf], 0)
        # prediction variables for clear sky ET and SM, used for ET and SM calculation
        df_clear_ET = pd.concat([df_clear_temp, df_ESVEP], axis=1)
        df_clear_SM1 = pd.concat([df_clear_temp, df_ESVEP, df_SM], axis=1)
        df_clear_SM2 = pd.concat([df_clear_temp, df_ESVEP, df_SM], axis=1)
        df_clear_SM3 = pd.concat([df_clear_temp, df_ESVEP], axis=1)
        # df_clear_SM3["PREP"] = array_PREP[i, 0:out_y]
        # predict ET and SM
        # ET clear
        array_LE_clear_temp = rf_clear_model_ET.predict(df_clear_ET)
        array_AETH_temp = 0.408 * array_LE_clear_temp * 3600 / 1000000
        array_AETD_temp = ETtemp2daily_array(array_AETH_temp, doy)
        # array_LST_temp = array_LSTday_clear[i, 0:out_y]
        # array_cropmask_temp = array_cropmask[i, 0:out_y]
        # array_AETD_temp[np.where(array_LST_temp==0)] = 0
        array_AETD_temp[np.where(LT_NDVI == 0)] = 0
        array_AETD_temp[np.where(array_CDL[i, 0:out_y] == 0)] = 0
        array_ET_clear[i, 0:out_y] = array_AETD_temp
        # SM1 clear
        array_SM1_clear_temp = rf_clear_model_SM1.predict(df_clear_SM1)
        # array_SM1_clear_temp[np.where(array_LST_temp==0)] = 0
        array_SM1_clear_temp[np.where(LT_NDVI == 0)] = 0
        array_SM1_clear_temp[np.where(array_CDL[i, 0:out_y] == 0)] = 0
        array_SM1_clear[i, 0:out_y] = array_SM1_clear_temp
        # SM2 clear
        array_SM2_clear_temp = rf_clear_model_SM2.predict(df_clear_SM2)
        # array_SM2_clear_temp[np.where(array_LST_temp==0)] = 0
        array_SM2_clear_temp[np.where(LT_NDVI == 0)] = 0
        array_SM2_clear_temp[np.where(array_CDL[i, 0:out_y] == 0)] = 0
        array_SM2_clear[i, 0:out_y] = array_SM2_clear_temp
        # SM3 clear
        array_SM3_clear_temp = rf_clear_model_SM3.predict(df_clear_SM3)
        # array_SM3_clear_temp[np.where(array_LST_temp==0)] = 0
        array_SM3_clear_temp[np.where(LT_NDVI == 0)] = 0
        array_SM3_clear_temp[np.where(array_CDL[i, 0:out_y] == 0)] = 0
        array_SM3_clear[i, 0:out_y] = array_SM3_clear_temp
    #output files
    array_SM1_clear = array_SM1_clear / 100
    array_SM2_clear = array_SM2_clear / 100
    array_SM3_clear = array_SM3_clear / 100
    #ET clear
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(file_ET, out_y, out_x, 1, gdal.GDT_Float32)
    outRaster.SetGeoTransform(geofile.GetGeoTransform())
    outRaster.SetProjection(geofile.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_ET_clear)
    outRaster = None
    #SM1 clear
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(file_SM1, out_y, out_x, 1, gdal.GDT_Float32)
    outRaster.SetGeoTransform(geofile.GetGeoTransform())
    outRaster.SetProjection(geofile.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_SM1_clear)
    outRaster = None
    #SM2 clear
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(file_SM2, out_y, out_x, 1, gdal.GDT_Float32)
    outRaster.SetGeoTransform(geofile.GetGeoTransform())
    outRaster.SetProjection(geofile.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_SM2_clear)
    outRaster = None
    #SM3 clear
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(file_SM3, out_y, out_x, 1, gdal.GDT_Float32)
    outRaster.SetGeoTransform(geofile.GetGeoTransform())
    outRaster.SetProjection(geofile.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_SM3_clear)
    outRaster = None
    return 0

def calculate_ETSM_ANA_IMG_250(time):
    #time: doy of the date that needs to be calculated
    use_path = '/home/phao/Watersmart_2020/use/'
    record_path = use_path + 'record/'
    product_path = '/home/phao/Watersmart_2020/product/'
    training_path = record_path
    year = time[0:4]
    doy = time[4:7]
    mmdd = JulianDate_to_MMDD(year, doy)
    PREP_path = '/home/hzhao/data/output/MCET/'
    cdl_path = '/home/phao/Watersmart_2020/CDL/'
    doy_path = use_path + time + '/'
    ET_clear_path = product_path + 'ET_new/'
    #ET_cloud_path = product_path + 'ET_cloud/'
    SM_clear_path = product_path + 'SM_new/'
    #SM_cloud_path = product_path + 'SM_cloud/'
    #from CDL path
    file_PREP = glob.glob(PREP_path + '*PREP_' + year + mmdd + '.tif' )
    file_CDL = glob.glob(cdl_path + '*' + year + '_ok*.tif')
    #file_cropmask = glob.glob(cdl_path + 'cropmask_ok.tif')
    #from record path
    file_AGDD = glob.glob(record_path + time + '*AGDD.tif')
    file_AGDD_corn0 = glob.glob(record_path + year + '130' + '*AGDD.tif')
    file_AGDD_soybean0 = glob.glob(record_path + year + '148' + '*AGDD.tif')
    file_AGDD_other0 = glob.glob(record_path + year + '140' + '*AGDD.tif')
    file_albedo_cloud = glob.glob(record_path + time + '*albedo*.tif')
    file_fv_cloud = glob.glob(record_path + time + '*fv*.tif')
    file_LAI_cloud = glob.glob(record_path + time + '*LAI*.tif')
    file_NDVI_cloud = glob.glob(record_path + time + '*NDVI*.tif')
    file_preSM1 = glob.glob(record_path + time + '*SM1.tif')
    file_preSM2 = glob.glob(record_path + time + '*SM2.tif')
    file_preSM3 = glob.glob(record_path + time + '*SM3.tif')
    #from doy path
    file_albedo_clear = glob.glob(doy_path + time + '*albedo.tif')
    file_emis_clear = glob.glob(doy_path + time + '*emis.tif')
    file_fv_clear = glob.glob(doy_path + time + '*fv.tif')
    file_LAI_clear = glob.glob(doy_path + time + '*LAI.tif')
    file_LSTday_clear = glob.glob(doy_path + time + '*LSTday.tif')
    file_LSTNoah_clear = glob.glob(doy_path + time + '*LST_Noah.tif')
    file_NDVI_clear = glob.glob(doy_path + time + '*NDVI.tif')
    file_DLWrad = glob.glob(doy_path + '*' + time + '*DLWradh*tif')
    file_DSWrad = glob.glob(doy_path + '*' + time + '*DSWradh*tif')
    file_ULWrad = glob.glob(doy_path + '*' + time + '*ULWradh*tif')
    file_Pres = glob.glob(doy_path + '*' + time + '*Presh*tif')
    file_psy = glob.glob(doy_path + '*' + time + '*psy*tif')
    file_Relahmdy = glob.glob(doy_path + '*' + time + '*Relahmdyh*tif')
    file_sswvp = glob.glob(doy_path + '*' + time + '*sswvp*tif')
    file_swvp = glob.glob(doy_path + '*' + time + '*swvp*tif')
    file_Tah = glob.glob(doy_path + '*' + time + '*Tah_T23*tif')
    file_Tamax = glob.glob(doy_path + '*' + time + '*Tah_maxD*tif')
    file_Tamin = glob.glob(doy_path + '*' + time + '*Tah_minD*tif')
    file_vpd = glob.glob(doy_path + '*' + time + '*vpd*tif')
    file_windspeed = glob.glob(doy_path + '*' + time + '*windspeedh*tif')
    file_wvp = glob.glob(doy_path + '*' + time + '*wvp*tif')
    #file_LT = glob.glob(LT_path + time + '*.tif')
    #read files as array
    geofile = gdal.Open(file_CDL[0], gdal.GA_ReadOnly)
    array_geo = readtiff(file_CDL[0])
    array_CDL = readtiff(file_CDL[0])
    #array_cropmask = readtiff(file_cropmask[0])
    array_AGDD = readtiff(file_AGDD[0])
    array_AGDD_corn0 = readtiff(file_AGDD_corn0[0])
    array_AGDD_soybean0 = readtiff(file_AGDD_soybean0[0])
    array_AGDD_other0 = readtiff(file_AGDD_other0[0])
    array_PREP = readtiff(file_PREP[0])
    array_preSM1 = readtiff(file_preSM1[0])
    array_preSM2 = readtiff(file_preSM2[0])
    array_preSM3 = readtiff(file_preSM3[0])
    array_LSTNoah_clear = readtiff(file_LSTNoah_clear[0])
    array_DLWrad = readtiff(file_DLWrad[0])
    array_DSWrad = readtiff(file_DSWrad[0])
    array_Pres = readtiff(file_Pres[0])
    array_psy = readtiff(file_psy[0])
    array_Relahmdy = readtiff(file_Relahmdy[0])
    array_sswvp = readtiff(file_sswvp[0])
    array_swvp = readtiff(file_swvp[0])
    array_Tah = readtiff(file_Tah[0])
    array_Tamax = readtiff(file_Tamax[0])
    array_Tamin = readtiff(file_Tamin[0])
    array_vpd = readtiff(file_vpd[0])
    array_windspeed = readtiff(file_windspeed[0])
    array_wvp = readtiff(file_wvp[0])
    #image size
    RS_size = array_geo.shape
    MET_size = array_Tah.shape
    #LT_size = array_LTB1.shape
    out_x = min(RS_size[0], MET_size[0])
    out_y = min(RS_size[1], MET_size[1])
    #NDVI record
    if len(file_NDVI_cloud):
        array_NDVI_cloud = readtiff(file_NDVI_cloud[0])
    else:
        NDVI_record_files = glob.glob(record_path + '*NDVI_fill.tif')
        NDVI_record_files.sort()
        array_NDVI_cloud = readtiff(NDVI_record_files[-1])
    #fv record
    if len(file_fv_cloud):
        array_fv_cloud = readtiff(file_fv_cloud[0])
    else:
        fv_record_files = glob.glob(record_path + '*fv_fill.tif')
        fv_record_files.sort()
        array_fv_cloud = readtiff(fv_record_files[-1])
    #LAI record
    if len(file_LAI_cloud):
        array_LAI_cloud = readtiff(file_LAI_cloud[0])
    else:
        LAI_record_files = glob.glob(record_path + '*fv_fill.tif')
        LAI_record_files.sort()
        array_LAI_cloud = readtiff(LAI_record_files[-1])
    #albedo record
    if len(file_albedo_cloud):
        array_albedo_cloud = readtiff(file_albedo_cloud[0])
    else:
        albedo_record_files = glob.glob(record_path + '*fv_fill.tif')
        albedo_record_files.sort()
        array_albedo_cloud = readtiff(albedo_record_files[-1])
    #NDVI doy non
    if len(file_NDVI_clear):
        array_NDVI_clear = readtiff(file_NDVI_clear[0])
    else:
        array_NDVI_clear = np.zeros([out_x, out_y], dtype=float)
    # fv doy non
    if len(file_fv_clear):
        array_fv_clear = readtiff(file_fv_clear[0])
    else:
        array_fv_clear = np.zeros([out_x, out_y], dtype=float)
    # LAI doy non
    if len(file_LAI_clear):
        array_LAI_clear = readtiff(file_LAI_clear[0])
    else:
        array_LAI_clear = np.zeros([out_x, out_y], dtype=float)
    #albedo doy non
    if len(file_albedo_clear):
        array_albedo_clear = readtiff(file_albedo_clear[0])
    else:
        array_albedo_clear = np.zeros([out_x, out_y], dtype=float)
    #LST doy non
    if len(file_LSTday_clear):
        array_LSTday_clear = readtiff(file_LSTday_clear[0])
    else:
        array_LSTday_clear = np.zeros([out_x, out_y], dtype=float)
    #emis doy non
    if len(file_emis_clear):
        array_emis_clear = readtiff(file_emis_clear[0])
    else:
        array_emis_clear = np.zeros([out_x, out_y], dtype=float)
    #ULWrad
    if len(file_ULWrad):
        array_ULWrad = readtiff(file_ULWrad[0])
    else:
        array_ULWrad = np.zeros([out_x, out_y], dtype=float)
    #output file names
    file_ET = ET_clear_path + 'ET_' + year + mmdd + '.tif'
    file_SM1 = SM_clear_path + 'SM1_' + year + mmdd + '.tif'
    file_SM2 = SM_clear_path + 'SM2_' + year + mmdd + '.tif'
    file_SM3 = SM_clear_path + 'SM3_' + year + mmdd + '.tif'
    #define output arrays
    array_ET_clear = np.zeros([out_x, out_y])
    array_SM1_clear = np.zeros([out_x, out_y])
    array_SM2_clear = np.zeros([out_x, out_y])
    array_SM3_clear = np.zeros([out_x, out_y])
    #read training samples and train models for ET and SM
    # read training samples
    train_ET_clear_file = training_path + 'ET_train_clear.csv'
    train_SM1_clear_file = training_path + 'SM1_train_clear.csv'
    train_SM2_clear_file = training_path + 'SM2_train_clear.csv'
    train_SM3_clear_file = training_path + 'SM3_train_clear.csv'
    # ET training data for clear condition
    train_ET_clear_data = pd.read_csv(train_ET_clear_file)
    train_ET_clear_features = train_ET_clear_data.drop(['LE_CORR'], axis=1)
    train_ET_clear_targets = train_ET_clear_data['LE_CORR']
    rf_clear_model_ET = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_clear_model_ET.fit(train_ET_clear_features, train_ET_clear_targets)
    # SM1 training data for clear condition
    train_SM1_clear_data = pd.read_csv(train_SM1_clear_file)
    train_SM1_clear_features = train_SM1_clear_data.drop(['SWC'], axis=1)
    train_SM1_clear_targets = train_SM1_clear_data['SWC']
    rf_clear_model_SM1 = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_clear_model_SM1.fit(train_SM1_clear_features, train_SM1_clear_targets)
    # SM2 training data for clear condition
    train_SM2_clear_data = pd.read_csv(train_SM2_clear_file)
    train_SM2_clear_features = train_SM2_clear_data.drop(['SWC'], axis=1)
    train_SM2_clear_targets = train_SM2_clear_data['SWC']
    rf_clear_model_SM2 = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_clear_model_SM2.fit(train_SM2_clear_features, train_SM2_clear_targets)
    # SM3 training data for clear condition
    train_SM3_clear_data = pd.read_csv(train_SM3_clear_file)
    train_SM3_clear_features = train_SM3_clear_data.drop(['SWC'], axis=1)
    train_SM3_clear_targets = train_SM3_clear_data['SWC']
    rf_clear_model_SM3 = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_clear_model_SM3.fit(train_SM3_clear_features, train_SM3_clear_targets)
    #calculate ET and SM
    for i in range(0,out_x):
        doy_array = np.zeros(out_y) + int(doy)
        listx = {'DOY': doy_array}
        df_clear_temp = pd.DataFrame(listx)
        df_clear_temp["DSWrad"] = array_DSWrad[i, 0:out_y]
        df_clear_temp["DLWrad"] = array_DLWrad[i, 0:out_y]
        df_clear_temp["Pres"] = array_Pres[i, 0:out_y]
        df_clear_temp["rh"] = array_Relahmdy[i, 0:out_y]
        df_clear_temp["windspeed"] = array_windspeed[i, 0:out_y]
        df_clear_temp["Ta"] = array_Tah[i, 0:out_y]
        df_clear_temp["Ta_max"] = array_Tamax[i, 0:out_y]
        df_clear_temp["Ta_min"] = array_Tamax[i, 0:out_y]
        df_clear_temp["CDL"] = array_CDL[i, 0:out_y]
        # AGDD
        AGDD_temp = array_AGDD[i, 0:out_y]
        AGDD_start = AGDD_temp - AGDD_temp
        AGDD_corn0 = array_AGDD_corn0[i, 0:out_y]
        AGDD_soybean0 = array_AGDD_soybean0[i, 0:out_y]
        AGDD_other0 = array_AGDD_other0[i, 0:out_y]
        AGDD_start[np.where(array_CDL[i, 0:out_y] == 1)] = AGDD_corn0[np.where(array_CDL[i, 0:out_y] == 1)]
        AGDD_start[np.where(array_CDL[i, 0:out_y] == 5)] = AGDD_soybean0[np.where(array_CDL[i, 0:out_y] == 5)]
        AGDD_start[np.where(array_CDL[i, 0:out_y] == 0)] = AGDD_other0[np.where(array_CDL[i, 0:out_y] == 0)]
        df_clear_temp["AGDD"] = AGDD_temp - AGDD_start
        # LAI
        profile_LAI_cloud = array_LAI_cloud[i, 0:out_y]
        profile_LAI_clear = array_LAI_clear[i, 0:out_y]
        profile_LAI_clear[np.where(profile_LAI_clear==0)] = profile_LAI_cloud[np.where(profile_LAI_clear==0)]
        df_clear_temp["LAI"] = profile_LAI_clear[0:out_y]
        # NDVI
        profile_NDVI_cloud = array_NDVI_cloud[i, 0:out_y]
        profile_NDVI_clear = array_NDVI_clear[i, 0:out_y]
        profile_NDVI_clear[np.where(profile_NDVI_clear == 0)] = profile_NDVI_cloud[np.where(profile_NDVI_clear == 0)]
        df_clear_temp["NDVI"] = profile_NDVI_clear[0:out_y]
        # fv
        profile_fv_cloud = array_fv_cloud[i, 0:out_y]
        profile_fv_clear = array_fv_clear[i, 0:out_y]
        profile_fv_clear[np.where(profile_fv_clear == 0)] = profile_fv_cloud[np.where(profile_fv_clear == 0)]
        df_clear_temp["fv"] = profile_fv_clear[0:out_y]
        # albedo
        profile_albedo_cloud = array_albedo_cloud[i, 0:out_y]
        profile_albedo_clear = array_albedo_clear[i, 0:out_y]
        profile_albedo_clear[np.where(profile_albedo_clear == 0)] = profile_albedo_cloud[np.where(profile_albedo_clear == 0)]
        df_clear_temp["albedo"] = profile_albedo_clear[0:out_y]
        # LST
        MODIS_LST = array_LSTday_clear[i, 0:out_y]
        Noah_LST = array_LSTNoah_clear[i, 0:out_y]
        LST_use = MODIS_LST
        LST_use[np.where(MODIS_LST == 0)] = Noah_LST[np.where(MODIS_LST == 0)]
        df_clear_temp["LST"] = array_LSTday_clear[i, 0:out_y]
        #emis
        profile_emis_clear = array_emis_clear[i, 0:out_y]
        profile_emis_cloud = ndvi_emis_profile(profile_NDVI_clear)
        profile_emis_cloud[np.where(profile_emis_cloud > 1)] = 0.9999
        profile_emis_clear[np.where(profile_emis_clear == 0)] = profile_emis_cloud[np.where(profile_emis_clear == 0)]
        df_clear_temp["emis"] = profile_emis_clear[0:out_y]
        #ULWrad
        profile_ULWrad_clear = array_ULWrad[i, 0:out_y]
        profile_ULWrad_cloud = ULWrad_profile(profile_emis_clear, array_Tah[i, 0:out_y])
        profile_ULWrad_clear[np.where(profile_ULWrad_clear == 0)] = profile_ULWrad_cloud[np.where(profile_ULWrad_clear == 0)]
        df_clear_temp["ULWrad"] = profile_ULWrad_clear[0:out_y]
        #data of HRLDAS SM
        sm1_x = {'PSWC1': array_preSM1[i, 0:out_y] * 100}
        df_SM = pd.DataFrame(sm1_x)
        # df_SM["PSWC1"] = array_preSM1[i, 0:out_y] * 100
        df_SM["PSWC2"] = array_preSM2[i, 0:out_y] * 100
        df_SM["PSWC3"] = array_preSM3[i, 0:out_y] * 100
        # model variables
        df_ESVEP = generate_ESVEP_para_all(df_clear_temp)
        df_ESVEP.fillna(0, inplace=True)
        df_ESVEP = df_ESVEP.replace([np.inf, -np.inf], 0)
        # prediction variables for clear sky ET and SM, used for ET and SM calculation
        #prediction variables for clear sky ET and SM, used for ET and SM calculation
        df_clear_ET = pd.concat([df_clear_temp, df_ESVEP], axis=1)
        df_clear_SM1 = pd.concat([df_clear_temp, df_ESVEP, df_SM], axis=1)
        df_clear_SM2 = pd.concat([df_clear_temp, df_ESVEP, df_SM], axis=1)
        df_clear_SM3 = pd.concat([df_clear_temp, df_ESVEP], axis=1)
        df_clear_SM1["PREP"] = array_PREP[i, 0:out_y]
        df_clear_SM2["PREP"] = array_PREP[i, 0:out_y]
        df_clear_SM3["PREP"] = array_PREP[i, 0:out_y]
        # predict ET and SM
        # ET clear
        array_LE_clear_temp = rf_clear_model_ET.predict(df_clear_ET)
        array_AETH_temp = 0.408 * array_LE_clear_temp * 3600 / 1000000
        array_AETD_temp = ETtemp2daily_array(array_AETH_temp, doy)
        array_ET_clear[i, 0:out_y] = array_AETD_temp
        # SM1 clear
        array_SM1_clear_temp = rf_clear_model_SM1.predict(df_clear_SM1)
        array_SM1_clear[i, 0:out_y] = array_SM1_clear_temp
        # SM2 clear
        array_SM2_clear_temp = rf_clear_model_SM2.predict(df_clear_SM2)
        array_SM2_clear[i, 0:out_y] = array_SM2_clear_temp
        # SM3 clear
        array_SM3_clear_temp = rf_clear_model_SM3.predict(df_clear_SM3)
        array_SM3_clear[i, 0:out_y] = array_SM3_clear_temp
    #output files
    array_SM1_clear = array_SM1_clear / 100
    array_SM2_clear = array_SM2_clear / 100
    array_SM3_clear = array_SM3_clear / 100
    #ET clear
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(file_ET, out_y, out_x, 1, gdal.GDT_Float32)
    outRaster.SetGeoTransform(geofile.GetGeoTransform())
    outRaster.SetProjection(geofile.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_ET_clear)
    outRaster = None
    #SM1 clear
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(file_SM1, out_y, out_x, 1, gdal.GDT_Float32)
    outRaster.SetGeoTransform(geofile.GetGeoTransform())
    outRaster.SetProjection(geofile.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_SM1_clear)
    outRaster = None
    #SM2 clear
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(file_SM2, out_y, out_x, 1, gdal.GDT_Float32)
    outRaster.SetGeoTransform(geofile.GetGeoTransform())
    outRaster.SetProjection(geofile.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_SM2_clear)
    outRaster = None
    #SM3 clear
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(file_SM3, out_y, out_x, 1, gdal.GDT_Float32)
    outRaster.SetGeoTransform(geofile.GetGeoTransform())
    outRaster.SetProjection(geofile.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_SM3_clear)
    outRaster = None
    return 0

def calculate_ETSM_SP_IMG_30(time):
    #time: doy of the date that needs to be calculated
    LT_path = '/home/phao/Watersmart_2020/30m/Repro/P030R031/'
    tmp_path = '/home/phao/Watersmart_2020/30m/Repro/tmp/'
    product_path = '/home/phao/Watersmart_2020/30m/Repro/productSP/'
    training_path = '/home/phao/Watersmart_2020/30m/Repro/trainingSP/'
    year = time[0:4]
    doy = time[4:7]
    mmdd = JulianDate_to_MMDD(year, doy)
    PREP_path = '/home/hzhao/data/output/MCET/'
    #record_path = use_path + 'record/'
    cdl_path = '/home/phao/Watersmart_2020/30m/Repro/'
    #doy_path = use_path + time + '/'
    ET_clear_path = product_path + 'ET_new/'
    #ET_cloud_path = product_path + 'ET_cloud/'
    SM_clear_path = product_path + 'SM_new/'
    #SM_cloud_path = product_path + 'SM_cloud/'
    #from CDL path
    file_PREP = glob.glob(PREP_path + '*PREP_' + year + mmdd + '.tif' )
    file_CDL = glob.glob(cdl_path + '*' + year + '_use*.tif')
    #file_cropmask = glob.glob(cdl_path + 'cropmask_ok.tif')
    #from record path
    file_AGDD = glob.glob(tmp_path + time + '_AGDD_recordfile.tif')
    file_AGDD_corn0 = glob.glob(tmp_path + year + '130' + '_AGDD_recordfile.tif')
    file_AGDD_soybean0 = glob.glob(tmp_path + year + '148' + '_AGDD_recordfile.tif')
    file_AGDD_other0 = glob.glob(tmp_path + year + '140' + '_AGDD_recordfile.tif')
    file_albedo_cloud = glob.glob(tmp_path + time + '_albedo*recordfile.tif')
    file_fv_cloud = glob.glob(tmp_path + time + '_fv*recordfile.tif')
    file_LAI_cloud = glob.glob(tmp_path + time + '_LAI*recordfile.tif')
    file_NDVI_cloud = glob.glob(tmp_path + time + '_NDVI*recordfile.tif')
    file_preSM1 = glob.glob(tmp_path +  time + '_SM1_recordfile.tif')
    file_preSM2 = glob.glob(tmp_path + time + '_SM2_recordfile.tif')
    file_preSM3 = glob.glob(tmp_path + time + '_SM3_recordfile.tif')
    #from doy path
    file_albedo_clear = glob.glob(tmp_path + time + '_albedo_doypath.tif')
    file_emis_clear = glob.glob(tmp_path + time + '_emis_doypath.tif')
    file_fv_clear = glob.glob(tmp_path + time + '_fv_doypath.tif')
    file_LAI_clear = glob.glob(tmp_path + time + '_LAI_doypath.tif')
    file_LSTday_clear = glob.glob(tmp_path + time + '_LSTday_doypath.tif')
    file_LSTNoah_clear = glob.glob(tmp_path + time + '_LST_Noah_doypath.tif')
    file_NDVI_clear = glob.glob(tmp_path + time + '_NDVI_doypath.tif')
    file_DLWrad = glob.glob(tmp_path + '*' + time + '*DLWradh*doypath.tif')
    file_DSWrad = glob.glob(tmp_path + '*' + time + '*DSWradh*doypath.tif')
    file_ULWrad = glob.glob(tmp_path + '*' + time + '*ULWradh*doypath.tif')
    file_Pres = glob.glob(tmp_path + '*' + time + '*Presh*doypath.tif')
    file_psy = glob.glob(tmp_path + '*' + time + '*psy*doypath.tif')
    file_Relahmdy = glob.glob(tmp_path + '*' + time + '*Relahmdyh*doypath.tif')
    file_sswvp = glob.glob(tmp_path + '*' + time + '*sswvp*doypath.tif')
    file_swvp = glob.glob(tmp_path + '*' + time + '*swvp*doypath.tif')
    file_Tah = glob.glob(tmp_path + '*' + time + '*Tah_T23*doypath.tif')
    file_Tamax = glob.glob(tmp_path + '*' + time + '*Tah_maxD*doypath.tif')
    file_Tamin = glob.glob(tmp_path + '*' + time + '*Tah_minD*doypath.tif')
    file_vpd = glob.glob(tmp_path + '*' + time + '*vpd*doypath.tif')
    file_windspeed = glob.glob(tmp_path + '*' + time + '*windspeedh*doypath.tif')
    file_wvp = glob.glob(tmp_path + '*' + time + '*wvp*doypath.tif')
    file_LT = glob.glob(LT_path + time + '*.tif')
    #read files as array
    geofile = gdal.Open(file_CDL[0], gdal.GA_ReadOnly)
    array_CDL = readtiff(file_CDL[0])
    #array_cropmask = readtiff(file_cropmask[0])
    array_AGDD = readtiff(file_AGDD[0])
    array_AGDD_corn0 = readtiff(file_AGDD_corn0[0])
    array_AGDD_soybean0 = readtiff(file_AGDD_soybean0[0])
    array_AGDD_other0 = readtiff(file_AGDD_other0[0])
    array_NDVI_cloud = readtiff(file_NDVI_cloud[0])
    array_fv_cloud = readtiff(file_fv_cloud[0])
    array_LAI_cloud = readtiff(file_LAI_cloud[0])
    array_albedo_cloud = readtiff(file_albedo_cloud[0])
    #array_PREP = readtiff(file_PREP[0])
    array_preSM1 = readtiff(file_preSM1[0])
    array_preSM2 = readtiff(file_preSM2[0])
    array_preSM3 = readtiff(file_preSM3[0])
    array_NDVI_clear = readtiff(file_NDVI_clear[0])
    array_fv_clear = readtiff(file_fv_clear[0])
    array_LAI_clear = readtiff(file_LAI_clear[0])
    array_albedo_clear = readtiff(file_albedo_clear[0])
    array_LSTday_clear = readtiff(file_LSTday_clear[0])
    array_LSTNoah_clear = readtiff(file_LSTNoah_clear[0])
    array_emis_clear = readtiff(file_emis_clear[0])
    array_DLWrad = readtiff(file_DLWrad[0])
    array_DSWrad = readtiff(file_DSWrad[0])
    array_ULWrad = readtiff(file_ULWrad[0])
    array_Pres = readtiff(file_Pres[0])
    array_psy = readtiff(file_psy[0])
    array_Relahmdy = readtiff(file_Relahmdy[0])
    array_sswvp = readtiff(file_sswvp[0])
    array_swvp = readtiff(file_swvp[0])
    array_Tah = readtiff(file_Tah[0])
    array_Tamax = readtiff(file_Tamax[0])
    array_Tamin = readtiff(file_Tamin[0])
    array_vpd = readtiff(file_vpd[0])
    array_windspeed = readtiff(file_windspeed[0])
    array_wvp = readtiff(file_wvp[0])
    #read LT images
    array_LTB1, array_LTB2,array_LTB3,array_LTB4,  = readtiff4(file_LT[0])
    #image size
    RS_size = array_NDVI_clear.shape
    MET_size = array_Tah.shape
    LT_size = array_LTB1.shape
    out_x = min(RS_size[0], MET_size[0], LT_size[0])
    out_y = min(RS_size[1], MET_size[1], LT_size[1])
    #output file names
    file_ET = ET_clear_path + 'ET_' + year + mmdd + '.tif'
    file_SM1 = SM_clear_path + 'SM1_' + year + mmdd + '.tif'
    file_SM2 = SM_clear_path + 'SM2_' + year + mmdd + '.tif'
    file_SM3 = SM_clear_path + 'SM3_' + year + mmdd + '.tif'
    #define output arrays
    array_ET_clear = np.zeros([out_x, out_y])
    array_SM1_clear = np.zeros([out_x, out_y])
    array_SM2_clear = np.zeros([out_x, out_y])
    array_SM3_clear = np.zeros([out_x, out_y])
    #read training samples and train models for ET and SM
    # read training samples
    train_ET_clear_file = training_path + 'ET_train_clear.csv'
    train_SM1_clear_file = training_path + 'SM1_train_clear.csv'
    train_SM2_clear_file = training_path + 'SM2_train_clear.csv'
    train_SM3_clear_file = training_path + 'SM3_train_clear.csv'
    # ET training data for clear condition
    train_ET_clear_data = pd.read_csv(train_ET_clear_file)
    train_ET_clear_features = train_ET_clear_data.drop(['LE_CORR'], axis=1)
    train_ET_clear_targets = train_ET_clear_data['LE_CORR']
    rf_clear_model_ET = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_clear_model_ET.fit(train_ET_clear_features, train_ET_clear_targets)
    # SM1 training data for clear condition
    train_SM1_clear_data = pd.read_csv(train_SM1_clear_file)
    train_SM1_clear_features = train_SM1_clear_data.drop(['SWC'], axis=1)
    train_SM1_clear_targets = train_SM1_clear_data['SWC']
    rf_clear_model_SM1 = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_clear_model_SM1.fit(train_SM1_clear_features, train_SM1_clear_targets)
    # SM2 training data for clear condition
    train_SM2_clear_data = pd.read_csv(train_SM2_clear_file)
    train_SM2_clear_features = train_SM2_clear_data.drop(['SWC'], axis=1)
    train_SM2_clear_targets = train_SM2_clear_data['SWC']
    rf_clear_model_SM2 = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_clear_model_SM2.fit(train_SM2_clear_features, train_SM2_clear_targets)
    # SM3 training data for clear condition
    train_SM3_clear_data = pd.read_csv(train_SM3_clear_file)
    train_SM3_clear_features = train_SM3_clear_data.drop(['SWC'], axis=1)
    train_SM3_clear_targets = train_SM3_clear_data['SWC']
    rf_clear_model_SM3 = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_clear_model_SM3.fit(train_SM3_clear_features, train_SM3_clear_targets)
    #calculate ET and SM
    for i in range(0,out_x):
        print(i)
        doy_array = np.zeros(out_y) + int(doy)
        listx = {'DOY': doy_array}
        df_clear_temp = pd.DataFrame(listx)
        df_clear_temp["DSWrad"] = array_DSWrad[i, 0:out_y]
        df_clear_temp["DLWrad"] = array_DLWrad[i, 0:out_y]
        df_clear_temp["Pres"] = array_Pres[i, 0:out_y]
        df_clear_temp["rh"] = array_Relahmdy[i, 0:out_y]
        df_clear_temp["windspeed"] = array_windspeed[i, 0:out_y]
        df_clear_temp["Ta"] = array_Tah[i, 0:out_y]
        df_clear_temp["Ta_max"] = array_Tamax[i, 0:out_y]
        df_clear_temp["Ta_min"] = array_Tamax[i, 0:out_y]
        df_clear_temp["CDL"] = array_CDL[i, 0:out_y]
        # AGDD
        AGDD_temp = array_AGDD[i, 0:out_y]
        AGDD_start = AGDD_temp - AGDD_temp
        AGDD_corn0 = array_AGDD_corn0[i, 0:out_y]
        AGDD_soybean0 = array_AGDD_soybean0[i, 0:out_y]
        AGDD_other0 = array_AGDD_other0[i, 0:out_y]
        AGDD_start[np.where(array_CDL[i, 0:out_y] == 1)] = AGDD_corn0[np.where(array_CDL[i, 0:out_y] == 1)]
        AGDD_start[np.where(array_CDL[i, 0:out_y] == 5)] = AGDD_soybean0[np.where(array_CDL[i, 0:out_y] == 5)]
        AGDD_start[np.where(array_CDL[i, 0:out_y] == 0)] = AGDD_other0[np.where(array_CDL[i, 0:out_y] == 0)]
        df_clear_temp["AGDD"] = AGDD_temp - AGDD_start
        # LAI
        df_clear_temp["LAI"] = array_LAI_cloud[i, 0:out_y]
        # df_clear_temp["albedo"] = array_albedo_cloud[i, 0:out_y]
        # LT NDVI
        array_LTB1[np.where(array_LTB1 == -9999)] = 0
        array_LTB1[np.where(array_LTB1 > 10000)] = 10000
        array_LTB2[np.where(array_LTB2 == -9999)] = 0
        array_LTB2[np.where(array_LTB2 > 10000)] = 10000
        array_LTB3[np.where(array_LTB3 == -9999)] = 0
        array_LTB3[np.where(array_LTB3 > 10000)] = 10000
        array_LTB4[np.where(array_LTB4 == -9999)] = 0
        array_LTB4[np.where(array_LTB4 > 10000)] = 10000
        LT_NDVI = (array_LTB4[i, 0:out_y].astype(np.float32) - array_LTB3[i, 0:out_y].astype(np.float32)) / (array_LTB4[i, 0:out_y].astype(np.float32) + array_LTB3[i, 0:out_y].astype(np.float32))
        #LT_NDVI[np.isnan(LT_NDVI)] = 0
        LT_fv = ndvi_fv_profile(LT_NDVI)
        LT_fv[np.where(LT_NDVI == 0)] = 0
        LT_emis = ndvi_emis_profile(LT_NDVI)
        LT_emis[np.where(LT_NDVI == 0)] = 0
        LT_emis[np.where(LT_emis > 1)] = 0.9999
        LT_ULWrad = ULWrad_profile(LT_emis, array_Tah[i, 0:out_y])
        LT_ULWrad[np.where(LT_NDVI == 0)] = 0
        LT_albedo = LT_albedo_profile(array_LTB1[i, 0:out_y].astype(np.float32) / 10000, array_LTB3[i, 0:out_y].astype(np.float32) / 10000)
        LT_albedo[np.where(LT_NDVI == 0)] = 0
        df_clear_temp["NDVI"] = LT_NDVI
        df_clear_temp["emis"] = LT_emis
        df_clear_temp["fv"] = array_fv_clear[i, 0:out_y]
        df_clear_temp["ULWrad"] = LT_ULWrad
        #df_clear_temp["albedo"] = LT_albedo
        # LST
        MODIS_LST = array_LSTday_clear[i, 0:out_y]
        Noah_LST = array_LSTNoah_clear[i, 0:out_y]
        LST_use = MODIS_LST
        LST_use[np.where(MODIS_LST == 0)] = Noah_LST[np.where(MODIS_LST == 0)]
        df_clear_temp["LST"] = array_LSTday_clear[i, 0:out_y]
        #sm1_x = {'PSWC1': array_preSM1[i, 0:out_y] * 100}
        #df_SM = pd.DataFrame(sm1_x)
        # df_SM["PSWC1"] = array_preSM1[i, 0:out_y] * 100
        #df_SM["PSWC2"] = array_preSM2[i, 0:out_y] * 100
        #df_SM["PSWC3"] = array_preSM3[i, 0:out_y] * 100
        # model variables
        #df_ESVEP = generate_ESVEP_para(df_clear_temp)
        #df_ESVEP.fillna(0, inplace=True)
        #df_ESVEP = df_ESVEP.replace([np.inf, -np.inf], 0)
        # prediction variables for clear sky ET and SM, used for ET and SM calculation
        #df_clear_ET = pd.concat([df_clear_temp, df_ESVEP], axis=1)
        #df_clear_SM1 = pd.concat([df_clear_temp, df_ESVEP, df_SM], axis=1)
        #df_clear_SM2 = pd.concat([df_clear_temp, df_ESVEP, df_SM], axis=1)
        #df_clear_SM3 = pd.concat([df_clear_temp, df_ESVEP], axis=1)
        df_clear_ET = df_clear_temp
        df_clear_SM1 = df_clear_temp
        df_clear_SM2 = df_clear_temp
        df_clear_SM3 = df_clear_temp
        # df_clear_SM3["PREP"] = array_PREP[i, 0:out_y]
        # predict ET and SM
        # ET clear
        array_LE_clear_temp = rf_clear_model_ET.predict(df_clear_ET)
        array_AETH_temp = 0.408 * array_LE_clear_temp * 3600 / 1000000
        array_AETD_temp = ETtemp2daily_array(array_AETH_temp, doy)
        # array_LST_temp = array_LSTday_clear[i, 0:out_y]
        # array_cropmask_temp = array_cropmask[i, 0:out_y]
        # array_AETD_temp[np.where(array_LST_temp==0)] = 0
        array_AETD_temp[np.where(LT_NDVI == 0)] = 0
        array_ET_clear[i, 0:out_y] = array_AETD_temp
        # SM1 clear
        array_SM1_clear_temp = rf_clear_model_SM1.predict(df_clear_SM1)
        # array_SM1_clear_temp[np.where(array_LST_temp==0)] = 0
        array_SM1_clear_temp[np.where(LT_NDVI == 0)] = 0
        array_SM1_clear[i, 0:out_y] = array_SM1_clear_temp
        # SM2 clear
        array_SM2_clear_temp = rf_clear_model_SM2.predict(df_clear_SM2)
        # array_SM2_clear_temp[np.where(array_LST_temp==0)] = 0
        array_SM2_clear_temp[np.where(LT_NDVI == 0)] = 0
        array_SM2_clear[i, 0:out_y] = array_SM2_clear_temp
        # SM3 clear
        array_SM3_clear_temp = rf_clear_model_SM3.predict(df_clear_SM3)
        # array_SM3_clear_temp[np.where(array_LST_temp==0)] = 0
        array_SM3_clear_temp[np.where(LT_NDVI == 0)] = 0
        array_SM3_clear[i, 0:out_y] = array_SM3_clear_temp
    #output files
    array_SM1_clear = array_SM1_clear / 100
    array_SM2_clear = array_SM2_clear / 100
    array_SM3_clear = array_SM3_clear / 100
    #ET clear
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(file_ET, out_y, out_x, 1, gdal.GDT_Float32)
    outRaster.SetGeoTransform(geofile.GetGeoTransform())
    outRaster.SetProjection(geofile.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_ET_clear)
    outRaster = None
    #SM1 clear
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(file_SM1, out_y, out_x, 1, gdal.GDT_Float32)
    outRaster.SetGeoTransform(geofile.GetGeoTransform())
    outRaster.SetProjection(geofile.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_SM1_clear)
    outRaster = None
    #SM2 clear
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(file_SM2, out_y, out_x, 1, gdal.GDT_Float32)
    outRaster.SetGeoTransform(geofile.GetGeoTransform())
    outRaster.SetProjection(geofile.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_SM2_clear)
    outRaster = None
    #SM3 clear
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(file_SM3, out_y, out_x, 1, gdal.GDT_Float32)
    outRaster.SetGeoTransform(geofile.GetGeoTransform())
    outRaster.SetProjection(geofile.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_SM3_clear)
    outRaster = None
    return 0

def calculate_ETSM_FORE_IMG(time):
    #time: doy of the date that needs to be calculated
    use_path = '/home/phao/Watersmart_2020/use/'
    product_path = '/home/phao/Watersmart_2020/product/'
    year = time[0:4]
    doy = time[4:7]
    mmdd = JulianDate_to_MMDD(year, doy)
    PREP_path = '/home/hzhao/data/output/MCET/'
    record_path = use_path + 'record/'
    GFS_record_path = use_path + 'GFS/' + 'record/'
    doy_path = use_path + 'GFS/' + time + '/'
    cdl_path = '/home/phao/Watersmart_2020/CDL/'
    ET_forecast_path = product_path + 'ET_forecast/'
    SM_forecast_path = product_path + 'SM_forecast/'
    #from CDL path
    file_PREP = glob.glob(PREP_path + '*PREP_' + year + mmdd + '.tif' )
    file_CDL = glob.glob(cdl_path + '*' + year + '*.tif')
    file_cropmask = glob.glob(cdl_path + 'cropmask_ok.tif')
    #from record path
    file_AGDD = glob.glob(record_path + time + '*AGDD.tif')
    file_AGDD_corn0 = glob.glob(record_path + year + '130' + '*AGDD.tif')
    file_AGDD_soybean0 = glob.glob(record_path + year + '148' + '*AGDD.tif')
    file_AGDD_other0 = glob.glob(record_path + year + '140' + '*AGDD.tif')
    file_albedo_cloud = glob.glob(record_path + time + '*albedo*.tif')
    file_fv_cloud = glob.glob(record_path + time + '*fv*.tif')
    file_LAI_cloud = glob.glob(record_path + time + '*LAI*.tif')
    file_NDVI_cloud = glob.glob(record_path + time + '*NDVI*.tif')
    file_preSM1 = glob.glob(GFS_record_path +  time + '*SM1.tif')
    file_preSM2 = glob.glob(GFS_record_path + time + '*SM2.tif')
    file_preSM3 = glob.glob(GFS_record_path + time + '*SM3.tif')
    #from doy path
    file_DLWrad = glob.glob(doy_path + '*' + time + '*DLWradh*tif')
    file_DSWrad = glob.glob(doy_path + '*' + time + '*DSWradh*tif')
    file_Pres = glob.glob(doy_path + '*' + time + '*Presh*tif')
    file_psy = glob.glob(doy_path + '*' + time + '*psy*tif')
    file_Relahmdy = glob.glob(doy_path + '*' + time + '*Relahmdyh*tif')
    file_sswvp = glob.glob(doy_path + '*' + time + '*sswvp*tif')
    file_swvp = glob.glob(doy_path + '*' + time + '*swvp*tif')
    file_Tah = glob.glob(doy_path + '*' + time + '*Tah_T23*tif')
    file_Tamax = glob.glob(doy_path + '*' + time + '*Tah_maxD*tif')
    file_Tamin = glob.glob(doy_path + '*' + time + '*Tah_minD*tif')
    file_vpd = glob.glob(doy_path + '*' + time + '*vpd*tif')
    file_windspeed = glob.glob(doy_path + '*' + time + '*windspeedh*tif')
    file_wvp = glob.glob(doy_path + '*' + time + '*wvp*tif')
    #read files as array
    geofile = gdal.Open(file_CDL[0], gdal.GA_ReadOnly)
    array_CDL = readtiff(file_CDL[0])
    array_cropmask = readtiff(file_cropmask[0])
    array_AGDD = readtiff(file_AGDD[0])
    array_AGDD_corn0 = readtiff(file_AGDD_corn0[0])
    array_AGDD_soybean0 = readtiff(file_AGDD_soybean0[0])
    array_AGDD_other0 = readtiff(file_AGDD_other0[0])
    array_NDVI_cloud = readtiff(file_NDVI_cloud[0])
    array_fv_cloud = readtiff(file_fv_cloud[0])
    array_LAI_cloud = readtiff(file_LAI_cloud[0])
    array_albedo_cloud = readtiff(file_albedo_cloud[0])
    array_PREP = readtiff(file_PREP[0])
    array_preSM1 = readtiff(file_preSM1[0])
    array_preSM2 = readtiff(file_preSM2[0])
    array_preSM3 = readtiff(file_preSM3[0])
    array_DLWrad = readtiff(file_DLWrad[0])
    array_DSWrad = readtiff(file_DSWrad[0])
    array_Pres = readtiff(file_Pres[0])
    array_psy = readtiff(file_psy[0])
    array_Relahmdy = readtiff(file_Relahmdy[0])
    array_sswvp = readtiff(file_sswvp[0])
    array_swvp = readtiff(file_swvp[0])
    array_Tah = readtiff(file_Tah[0])
    array_Tamax = readtiff(file_Tamax[0])
    array_Tamin = readtiff(file_Tamin[0])
    array_vpd = readtiff(file_vpd[0])
    array_windspeed = readtiff(file_windspeed[0])
    array_wvp = readtiff(file_wvp[0])
    #image size
    RS_size = array_NDVI_cloud.shape
    MET_size = array_Tah.shape
    out_x = min(RS_size[0], MET_size[0])
    out_y = min(RS_size[1], MET_size[1])
    #output file names
    file_ET_forecast = ET_forecast_path + 'ET_forecast_' + year + mmdd + '.tif'
    file_SM1_forecast = SM_forecast_path + 'SM1_forecast_' + year + mmdd + '.tif'
    file_SM2_forecast = SM_forecast_path + 'SM2_forecast_' + year + mmdd + '.tif'
    file_SM3_forecast = SM_forecast_path + 'SM3_forecast_' + year + mmdd + '.tif'
    #define output arrays
    array_ET_forecast = np.zeros([out_x, out_y])
    array_SM1_forecast = np.zeros([out_x, out_y])
    array_SM2_forecast = np.zeros([out_x, out_y])
    array_SM3_forecast = np.zeros([out_x, out_y])
    #read training samples and train models for ET and SM
    # read training samples
    train_ET_forecast_file = record_path + 'ET_train_cloud.csv'
    train_SM1_forecast_file = record_path + 'SM1_train_cloud.csv'
    train_SM2_forecast_file = record_path + 'SM2_train_cloud.csv'
    train_SM3_forecast_file = record_path + 'SM3_train_cloud.csv'
    # ET training data for forecast condition
    train_ET_forecast_data = pd.read_csv(train_ET_forecast_file)
    train_ET_forecast_features = train_ET_forecast_data.drop(['LE_CORR'], axis=1)
    train_ET_forecast_targets = train_ET_forecast_data['LE_CORR']
    rf_forecast_model_ET = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_forecast_model_ET.fit(train_ET_forecast_features, train_ET_forecast_targets)
    # SM1 training data for forecast condition
    train_SM1_forecast_data = pd.read_csv(train_SM1_forecast_file)
    train_SM1_forecast_features = train_SM1_forecast_data.drop(['SWC'], axis=1)
    train_SM1_forecast_targets = train_SM1_forecast_data['SWC']
    rf_forecast_model_SM1 = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_forecast_model_SM1.fit(train_SM1_forecast_features, train_SM1_forecast_targets)
    # SM2 training data for forecast condition
    train_SM2_forecast_data = pd.read_csv(train_SM2_forecast_file)
    train_SM2_forecast_features = train_SM2_forecast_data.drop(['SWC'], axis=1)
    train_SM2_forecast_targets = train_SM2_forecast_data['SWC']
    rf_forecast_model_SM2 = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_forecast_model_SM2.fit(train_SM2_forecast_features, train_SM2_forecast_targets)
    # SM3 training data for forecast condition
    train_SM3_forecast_data = pd.read_csv(train_SM3_forecast_file)
    train_SM3_forecast_features = train_SM3_forecast_data.drop(['SWC'], axis=1)
    train_SM3_forecast_targets = train_SM3_forecast_data['SWC']
    rf_forecast_model_SM3 = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_forecast_model_SM3.fit(train_SM3_forecast_features, train_SM3_forecast_targets)
    #calculate ET and SM
    for i in range(0,out_x):
        doy_array = np.zeros(out_y) + int(doy)
        listx = {'DOY': doy_array}
        df_cloud_temp = pd.DataFrame(listx)
        df_cloud_temp["DSWrad"] = array_DSWrad[i, 0:out_y]
        df_cloud_temp["DLWrad"] = array_DLWrad[i,0:out_y]
        df_cloud_temp["Pres"] = array_Pres[i,0:out_y]
        df_cloud_temp["rh"] = array_Relahmdy[i,0:out_y]
        df_cloud_temp["windspeed"] = array_windspeed[i,0:out_y]
        df_cloud_temp["Ta"] = array_Tah[i,0:out_y]
        df_cloud_temp["Ta_max"] = array_Tamax[i,0:out_y]
        df_cloud_temp["Ta_min"] = array_Tamax[i,0:out_y]
        df_cloud_temp["LAI"] = array_LAI_cloud[i,0:out_y]
        df_cloud_temp["NDVI"] = array_NDVI_cloud[i,0:out_y]
        df_cloud_temp["albedo"] = array_albedo_cloud[i,0:out_y]
        #df_cloud_temp["emis"] = array_emis_clear[i, 0:out_y]
        df_cloud_temp["fv"] = array_fv_cloud[i,0:out_y]
        #df_cloud_temp["LST"] = array_LSTday_clear[i, 0:out_y]
        df_cloud_temp["CDL"] = array_CDL[i,0:out_y]
        #AGDD
        AGDD_temp = array_AGDD[i, 0:out_y]
        AGDD_start = AGDD_temp - AGDD_temp
        AGDD_corn0 = array_AGDD_corn0[i, 0:out_y]
        AGDD_soybean0 = array_AGDD_soybean0[i, 0:out_y]
        AGDD_other0 = array_AGDD_other0[i, 0:out_y]
        AGDD_start[np.where(array_CDL[i, 0:out_y] == 1)] = AGDD_corn0[np.where(array_CDL[i, 0:out_y] == 1)]
        AGDD_start[np.where(array_CDL[i, 0:out_y] == 5)] = AGDD_soybean0[np.where(array_CDL[i, 0:out_y] == 5)]
        AGDD_start[np.where(array_CDL[i, 0:out_y] == 0)] = AGDD_other0[np.where(array_CDL[i, 0:out_y] == 0)]
        df_cloud_temp["AGDD"] = AGDD_temp - AGDD_start
        #cropmask
        crop_mask = array_cropmask[i, 0:out_y]
        #PREP and SM
        sm1_x = {'PREP': array_PREP[i, 0:out_y]}
        df_SM = pd.DataFrame(sm1_x)
        df_SM["PSWC1"] = array_preSM1[i, 0:out_y] * 100
        df_SM["PSWC2"] = array_preSM2[i, 0:out_y] * 100
        df_SM["PSWC3"] = array_preSM3[i, 0:out_y] * 100
        #df_SM["PREP"] = array_PREP[i, 0:out_y]
        #model variables
        df_PM = generate_PM_para(df_cloud_temp)
        df_PM.fillna(0, inplace=True)
        df_PM = df_PM.replace([np.inf, -np.inf], 0)
        #prediction variables for clear sky ET and SM, used for ET and SM calculation
        df_cloud_ET = pd.concat([df_cloud_temp, df_PM], axis=1)
        df_cloud_SM1 = pd.concat([df_cloud_temp, df_PM, df_SM], axis=1)
        df_cloud_SM2 = pd.concat([df_cloud_temp, df_PM, df_SM], axis=1)
        df_cloud_SM3 = pd.concat([df_cloud_temp, df_PM], axis=1)
        df_cloud_SM3["PREP"] = array_PREP[i, 0:out_y]
        # predict ET and SM
        #ET cloud
        array_LE_cloud_temp = rf_forecast_model_ET.predict(df_cloud_ET)
        array_AETH_temp = 0.408 * array_LE_cloud_temp * 3600 / 1000000
        array_AETD_temp = ETtemp2daily_array(array_AETH_temp, doy)
        array_cropmask_temp = array_cropmask[i, 0:out_y]
        array_AETD_temp[np.where(array_cropmask_temp == 0)] = 0
        array_ET_forecast[i,0:out_y]=array_AETD_temp
        #SM1 cloud
        array_SM1_cloud_temp = rf_forecast_model_SM1.predict(df_cloud_SM1)
        array_SM1_cloud_temp[np.where(array_cropmask_temp == 0)] = 0
        array_SM1_forecast[i,0:out_y]=array_SM1_cloud_temp
        #SM2 cloud
        array_SM2_cloud_temp = rf_forecast_model_SM2.predict(df_cloud_SM2)
        array_SM2_cloud_temp[np.where(array_cropmask_temp == 0)] = 0
        array_SM2_forecast[i,0:out_y]=array_SM2_cloud_temp
        #SM3 cloud
        array_SM3_cloud_temp = rf_forecast_model_SM3.predict(df_cloud_SM3)
        array_SM3_cloud_temp[np.where(array_cropmask_temp == 0)] = 0
        array_SM3_forecast[i,0:out_y]=array_SM3_cloud_temp
    #from percent to 1/100
    array_SM1_forecast = array_SM1_forecast / 100
    array_SM2_forecast = array_SM2_forecast / 100
    array_SM3_forecast = array_SM3_forecast / 100
    #output files
     #ET cloud
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(file_ET_forecast, out_y, out_x, 1, gdal.GDT_Float32)
    outRaster.SetGeoTransform(geofile.GetGeoTransform())
    outRaster.SetProjection(geofile.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_ET_forecast)
    outRaster = None
    #SM1 cloud
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(file_SM1_forecast, out_y, out_x, 1, gdal.GDT_Float32)
    outRaster.SetGeoTransform(geofile.GetGeoTransform())
    outRaster.SetProjection(geofile.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_SM1_forecast)
    outRaster = None
    #SM2 cloud
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(file_SM2_forecast, out_y, out_x, 1, gdal.GDT_Float32)
    outRaster.SetGeoTransform(geofile.GetGeoTransform())
    outRaster.SetProjection(geofile.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_SM2_forecast)
    outRaster = None
    #SM3 cloud
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(file_SM3_forecast, out_y, out_x, 1, gdal.GDT_Float32)
    outRaster.SetGeoTransform(geofile.GetGeoTransform())
    outRaster.SetProjection(geofile.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(array_SM3_forecast)
    outRaster = None
    return 0

def kmto30m(time):
    # time: doy of the date that needs to be calculated
    year = time[0:4]
    use_path = '/home/phao/Watersmart_2020/use/'
    use_doy_path = use_path + time + '/'
    record_path = '/home/phao/Watersmart_2020/use/record/'
    tmp_path_30m = '/home/phao/Watersmart_2020/30m/Repro/tmp/'
    LT_path = '/home/phao/Watersmart_2020/30m/Repro/P030R031/'
    doypath_files = glob.glob(use_doy_path + '*.tif')
    record_files = glob.glob(record_path + time + '*.tif')
    geo_files = '/home/phao/Watersmart_2020/30m/Repro/geo_LT.tif'
    for in_file in record_files:
        loc_start = in_file.find('/'+time)
        loc_end = in_file.find('.tif')
        tmp_name = in_file[loc_start+1:loc_end]
        out_file = tmp_path_30m + tmp_name + '_recordfile.tif'
        repro2imgpro(in_file, out_file, geo_files)
    for in_file in doypath_files:
        loc_start = in_file.find('/'+time+'/')
        loc_end = in_file.find('.tif')
        tmp_name = in_file[loc_start+9:loc_end]
        out_file = tmp_path_30m + tmp_name + '_doypath.tif'
        repro2imgpro(in_file, out_file, geo_files)
    doy_plant = ['130','140','148']
    for doy in doy_plant:
        in_file = record_path + year + doy + '_AGDD.tif'
        loc_start = in_file.find('/' + year + doy)
        loc_end = in_file.find('.tif')
        tmp_name = in_file[loc_start + 1:loc_end]
        out_file = tmp_path_30m + tmp_name + '_recordfile.tif'
        repro2imgpro(in_file, out_file, geo_files)

def calculate_ET_pixel_NRT(use_path, lon, lat, year, doy_start, doy_end, doy_planting, cdl):
    #calculate the ET time series of a given series
    folder_names = glob.glob(use_path + '*')
    folder_names.sort()
    folder_num = folder_names.__len__()
    lon = [lon[0]]
    lat = [lat[0]]

    #get the max doy in the folder
    doy_last = folder_names[folder_num - 2][-3:]
    if int(doy_start) > int(doy_last):
        excep_df = pd.DataFrame({'DOY': ['000']})
        return excep_df
    if int(doy_end) > int(doy_last):
        doy_end = doy_last

    # get the doy range and doy number
    doy_range = []
    date_range = []
    for doy_i in range(int(doy_start), int(doy_end) + 1):
        doy_temp = str(doy_i).zfill(3)
        doy_range.append(doy_temp)
        date_temp = year + JulianDate_to_MMDD(year, doy_temp)
        date_range.append(date_temp)
    doy_num = doy_range.__len__()

    #get the record folder
    record_path = folder_names[folder_num - 1]
    record_path = record_path.replace('\\', '/') + '/'

    #define the input and the proccessing arraies
    array_cdl = np.zeros(doy_num)

    # read array from data
    array_DSWrad = np.zeros(doy_num)
    array_DLWrad = np.zeros(doy_num)
    array_Pres = np.zeros(doy_num)
    array_rh = np.zeros(doy_num)
    array_windspeed = np.zeros(doy_num)
    array_Ta = np.zeros(doy_num)
    array_LAI = np.zeros(doy_num)
    array_NDVI = np.zeros(doy_num)
    array_albedo = np.zeros(doy_num)
    array_fv = np.zeros(doy_num)
    array_agdd = np.zeros(doy_num)

    array_swvp = array_Ta - array_Ta
    array_sswvp = array_Ta - array_Ta
    array_vpd = array_Ta - array_Ta
    array_psy = array_Ta - array_Ta
    array_rvw = array_Ta - array_Ta
    array_rvd = array_Ta - array_Ta

    array_AETH = array_Ta - array_Ta
    array_AETD = array_Ta - array_Ta
    array_AETD_str = []

    #read training samples
    train_clear_file = record_path + 'training_clear_NRT.csv'
    #training data for clear condition
    train_clear_data = pd.read_csv(train_clear_file)
    train_clear_features = train_clear_data.drop(['LE_CORR'], axis=1)
    train_clear_targets = train_clear_data['LE_CORR']

    #train rf model for clear-condition
    rf_clear_model = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_clear_model.fit(train_clear_features, train_clear_targets)

    #array for LE and ET output
    array_LE_out = array_Ta - array_Ta
    array_ETH = array_Ta - array_Ta
    array_ETD = array_Ta - array_Ta

    #read input parameters from the tif files
    for doy in doy_range:
        #index of doy
        #print(doy)
        index = int(doy) - int(doy_range[0])
        #get the folder of the files
        use_doy_path = use_path + doy + '/'
        #albedo
        albedo_tif_path = glob.glob(use_doy_path + '*albedo*')
        temp = get_pixel_value(lon, lat, albedo_tif_path[0])
        array_albedo[index] = temp[0]

        #LAI
        LAI_tif_path = glob.glob(use_doy_path + '*LAI*')
        temp = get_pixel_value(lon, lat, LAI_tif_path[0])
        array_LAI[index] = temp[0]

        #NDVI
        NDVI_tif_path = glob.glob(use_doy_path + '*NDVI*')
        temp = get_pixel_value(lon, lat, NDVI_tif_path[0])
        array_NDVI[index] = temp[0]

        #fv
        fv_tif_path = glob.glob(use_doy_path + '*fv*')
        temp = get_pixel_value(lon, lat, fv_tif_path[0])
        array_fv[index] = temp[0]

        #DSWrad
        DSWrad_tif_path = glob.glob(use_doy_path + '*DSWradh_T23*')
        temp = get_pixel_value(lon, lat, DSWrad_tif_path[0])
        array_DSWrad[index] = temp[0]

        #DLWrad
        DLWrad_tif_path = glob.glob(use_doy_path + '*DLWradh_T23*')
        temp = get_pixel_value(lon, lat, DLWrad_tif_path[0])
        array_DLWrad[index] = temp[0]

        #Pres
        Pres_tif_path = glob.glob(use_doy_path + '*Presh_T23*')
        temp = get_pixel_value(lon, lat, Pres_tif_path[0])
        array_Pres[index] = temp[0]

        #rh
        rh_tif_path = glob.glob(use_doy_path + '*Relahmdyh_T23*')
        temp = get_pixel_value(lon, lat, rh_tif_path[0])
        array_rh[index] = temp[0]

        #windspeed
        windspeed_tif_path = glob.glob(use_doy_path + '*windspeedh_T23*')
        temp = get_pixel_value(lon, lat, windspeed_tif_path[0])
        array_windspeed[index] = temp[0]

        #Ta
        Ta_tif_path = glob.glob(use_doy_path + '*Tah_T23*')
        temp = get_pixel_value(lon, lat, Ta_tif_path[0])
        array_Ta[index] = temp[0]

        #agdd
        agdd_tif_path = glob.glob(record_path + year + doy + '*AGDD*')
        temp = get_pixel_value(lon, lat, agdd_tif_path[0])
        array_agdd[index] = temp[0]

        # if the date is before the crop planting date, continue
        if doy < doy_planting:
            continue
        #if LST equals to 0, continue
        elif array_NDVI[index] == 0:
            continue

        #agdd
        agdd_planting_tif_path = glob.glob(record_path + year + doy_planting + '*AGDD*')
        temp = get_pixel_value(lon, lat, agdd_planting_tif_path[0])
        array_agdd_planting = temp[0]
        array_agdd[index] = array_agdd[index] - array_agdd_planting

        # mete parameter calculation
        array_swvp[index] = calculator.swvp(array_Ta[index])
        array_sswvp[index] = calculator.sswvp(array_Ta[index])
        # array_Lsky[i, j] = calculator.Lsky(array_ta[i, j], array_emis_air[i, j])
        array_psy[index] = calculator.psy_cons(array_Ta[index])

        # resistence
        r_vw = 100 / array_LAI[index]
        r_vd = 2000
        array_rvw[index] = r_vw
        array_rvd[index] = r_vd

        # initial status
        PSIm = 0
        PSIh = 0

        #calculate temporal LE
        data_out = pd.DataFrame(
            {'albedo': [array_albedo[index]], 'LAI': [array_LAI[index]], 'NDVI': [array_NDVI[index]], 'fv': [array_fv[index]],
             'DSWrad': [array_DSWrad[index]], 'DLWrad': [array_DLWrad[index]], 'Pres': [array_Pres[index]], 'rh': [array_rh[index]],
             'windspeed': [array_windspeed[index]], 'Ta': [array_Ta[index]], 'AGDD': [array_agdd[index]], 'swvp': [array_swvp[index]],
              'sswvp': [array_sswvp[index]], 'psy': [array_psy[index]], 'r_vw': [array_rvw[index]], 'r_vd': [array_rvd[index]]})
        data_out = data_out.fillna(value=0)
        [array_LE_out[index]] = rf_clear_model.predict(data_out)
        #print(array_LE_out[index])
        #calculate hourly ET from temporal LE
        array_AETH[index] = 0.408 * array_LE_out[index] * 3600 / 1000000

        # calculated from the in-situ Fluxnet data between 2003 and 2012, R-square is 0.800
        array_AETD[index] = array_AETH[index] * 8.413 + 0.4229

        #print(array_AETD[index])
        #array_AETD_str.append(str(array_AETD[index]))
    doy_number = array_AETD.__len__()
    for doy_i in range(0, doy_number):
        array_AETD_str.append(str(array_AETD[doy_i]))
    #return DOY and daily ET
    #data_ET_out = pd.DataFrame({'DOY': doy_range, 'date': date_range, 'daily_ET(mm)': array_AETD})
    #print(doy_range, date_range, array_AETD, array_AETD_str)
    data_ET_out = pd.DataFrame({'DOY': doy_range, 'date': date_range, 'daily_ET(mm)': array_AETD_str})
    return data_ET_out

def calculate_LE_pixel_fill_NRT(use_path, lon, lat, year, doy_start, doy_end, doy_planting, cdl):
    #calculate the ET time series of a given series
    folder_names = glob.glob(use_path + '*')
    folder_names.sort()
    folder_num = folder_names.__len__()
    lon = [lon[0]]
    lat = [lat[0]]

    #get the max doy in the folder
    doy_last = folder_names[folder_num - 2][-3:]
    if int(doy_start) > int(doy_last):
        excep_df = pd.DataFrame({'DOY': ['000']})
        return excep_df
    if int(doy_end) > int(doy_last):
        doy_end = doy_last

    # get the doy range and doy number
    doy_range = []
    date_range = []
    for doy_i in range(int(doy_start), int(doy_end) + 1):
        doy_temp = str(doy_i).zfill(3)
        doy_range.append(doy_temp)
        date_temp = year + JulianDate_to_MMDD(year, doy_temp)
        date_range.append(date_temp)
    doy_num = doy_range.__len__()

    #get the record folder
    record_path = folder_names[folder_num - 1]
    record_path = record_path.replace('\\', '/') + '/'

    #define the input and the proccessing arraies
    array_cdl = np.zeros(doy_num)

    # read array from data
    array_DSWrad = np.zeros(doy_num)
    array_DLWrad = np.zeros(doy_num)
    array_Pres = np.zeros(doy_num)
    array_rh = np.zeros(doy_num)
    array_windspeed = np.zeros(doy_num)
    array_Ta = np.zeros(doy_num)
    array_LAI = np.zeros(doy_num)
    array_NDVI = np.zeros(doy_num)
    array_albedo = np.zeros(doy_num)
    array_fv = np.zeros(doy_num)
    array_agdd = np.zeros(doy_num)

    array_swvp = array_Ta - array_Ta
    array_sswvp = array_Ta - array_Ta
    array_vpd = array_Ta - array_Ta
    array_psy = array_Ta - array_Ta
    array_rvw = array_Ta - array_Ta
    array_rvd = array_Ta - array_Ta

    array_LE_str = []

    #read training samples
    train_clear_file = record_path + 'training_clear_NRT.csv'
    #training data for clear condition
    train_clear_data = pd.read_csv(train_clear_file)
    train_clear_features = train_clear_data.drop(['LE_CORR'], axis=1)
    train_clear_targets = train_clear_data['LE_CORR']

    #train rf model for clear-condition
    rf_clear_model = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_clear_model.fit(train_clear_features, train_clear_targets)

    #array for LE and ET output
    array_LE_out = array_Ta - array_Ta
    array_ETH = array_Ta - array_Ta
    array_ETD = array_Ta - array_Ta

    #read input parameters from the tif files
    for doy in doy_range:
        #index of doy
        #print(doy)
        index = int(doy) - int(doy_range[0])
        #get the folder of the files
        use_doy_path = use_path + doy + '/'
        #albedo
        albedo_tif_path = glob.glob(record_path + year + doy + '*albedo*')
        temp = get_pixel_value(lon, lat, albedo_tif_path[0])
        array_albedo[index] = temp[0]

        #LAI
        LAI_tif_path = glob.glob(use_doy_path + '*LAI*')
        temp = get_pixel_value(lon, lat, LAI_tif_path[0])
        array_LAI[index] = temp[0]

        #NDVI
        NDVI_tif_path = glob.glob(record_path + year + doy + '*NDVI*')
        temp = get_pixel_value(lon, lat, NDVI_tif_path[0])
        array_NDVI[index] = temp[0]

        #fv
        fv_tif_path = glob.glob(record_path + year + doy + '*fv*')
        temp = get_pixel_value(lon, lat, fv_tif_path[0])
        array_fv[index] = temp[0]

        #DSWrad
        DSWrad_tif_path = glob.glob(use_doy_path + '*DSWradh_T23*')
        temp = get_pixel_value(lon, lat, DSWrad_tif_path[0])
        array_DSWrad[index] = temp[0]

        #DLWrad
        DLWrad_tif_path = glob.glob(use_doy_path + '*DLWradh_T23*')
        temp = get_pixel_value(lon, lat, DLWrad_tif_path[0])
        array_DLWrad[index] = temp[0]

        #Pres
        Pres_tif_path = glob.glob(use_doy_path + '*Presh_T23*')
        temp = get_pixel_value(lon, lat, Pres_tif_path[0])
        array_Pres[index] = temp[0]

        #rh
        rh_tif_path = glob.glob(use_doy_path + '*Relahmdyh_T23*')
        temp = get_pixel_value(lon, lat, rh_tif_path[0])
        array_rh[index] = temp[0]

        #windspeed
        windspeed_tif_path = glob.glob(use_doy_path + '*windspeedh_T23*')
        temp = get_pixel_value(lon, lat, windspeed_tif_path[0])
        array_windspeed[index] = temp[0]

        #Ta
        Ta_tif_path = glob.glob(use_doy_path + '*Tah_T23*')
        temp = get_pixel_value(lon, lat, Ta_tif_path[0])
        array_Ta[index] = temp[0]

        #agdd
        agdd_tif_path = glob.glob(record_path + year + doy + '*AGDD*')
        temp = get_pixel_value(lon, lat, agdd_tif_path[0])
        array_agdd[index] = temp[0]

        # if the date is before the crop planting date, continue
        if doy < doy_planting:
            continue
        #if LST equals to 0, continue
        elif array_NDVI[index] == 0:
            continue

        #agdd
        agdd_planting_tif_path = glob.glob(record_path + year + doy_planting + '*AGDD*')
        temp = get_pixel_value(lon, lat, agdd_planting_tif_path[0])
        array_agdd_planting = temp[0]
        array_agdd[index] = array_agdd[index] - array_agdd_planting

        # mete parameter calculation
        array_swvp[index] = calculator.swvp(array_Ta[index])
        array_sswvp[index] = calculator.sswvp(array_Ta[index])
        # array_Lsky[i, j] = calculator.Lsky(array_ta[i, j], array_emis_air[i, j])
        array_psy[index] = calculator.psy_cons(array_Ta[index])

        # resistence
        r_vw = 100 / array_LAI[index]
        r_vd = 2000
        array_rvw[index] = r_vw
        array_rvd[index] = r_vd

        # initial status
        PSIm = 0
        PSIh = 0

        #calculate temporal LE
        data_out = pd.DataFrame(
            {'albedo': [array_albedo[index]], 'LAI': [array_LAI[index]], 'NDVI': [array_NDVI[index]], 'fv': [array_fv[index]],
             'DSWrad': [array_DSWrad[index]], 'DLWrad': [array_DLWrad[index]], 'Pres': [array_Pres[index]], 'rh': [array_rh[index]],
             'windspeed': [array_windspeed[index]], 'Ta': [array_Ta[index]], 'AGDD': [array_agdd[index]], 'swvp': [array_swvp[index]],
              'sswvp': [array_sswvp[index]], 'psy': [array_psy[index]], 'r_vw': [array_rvw[index]], 'r_vd': [array_rvd[index]]})
        data_out = data_out.fillna(value=0)
        [array_LE_out[index]] = rf_clear_model.predict(data_out)

    return array_LE_out

def calculate_ET_pixel_fill_PRE(use_path, lon, lat, year, doy, doy_planting, cdl):
    folder_names = glob.glob(use_path + '*')
    folder_names.sort()
    folder_num = folder_names.__len__()
    lon = [lon[0]]
    lat = [lat[0]]

    # get the doy range and doy number
    date = year + JulianDate_to_MMDD(year, doy)
    doy_start = str(int(doy) - 5).zfill(3)
    doy_end = str(int(doy) - 1).zfill(3)
    LE_pre = calculate_LE_pixel_fill_NRT(use_path, lon, lat, year, doy_start, doy_end, doy_planting, cdl)
    LE_ave = np.average(LE_pre)

    #get the record folder
    record_path = folder_names[folder_num - 1]
    record_path = record_path.replace('\\', '/') + '/'

    #read training samples
    train_clear_file = record_path + 'train_predict.csv'
    #training data for clear condition
    train_clear_data = pd.read_csv(train_clear_file)
    train_clear_features = train_clear_data.drop(['LE_CORR'], axis=1)
    train_clear_targets = train_clear_data['LE_CORR']

    #train rf model for clear-condition
    rf_clear_model = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_clear_model.fit(train_clear_features, train_clear_targets)

    #get the folder of the files
    use_doy_path = use_path + doy_end + '/'
    #albedo
    albedo_tif_path = glob.glob(record_path + year + doy_end + '*albedo*')
    temp = get_pixel_value(lon, lat, albedo_tif_path[0])
    tmp_albedo = temp[0]

    #LAI
    LAI_tif_path = glob.glob(use_doy_path + '*LAI*')
    temp = get_pixel_value(lon, lat, LAI_tif_path[0])
    tmp_LAI = temp[0]

    #NDVI
    NDVI_tif_path = glob.glob(record_path + year + doy_end + '*NDVI*')
    temp = get_pixel_value(lon, lat, NDVI_tif_path[0])
    tmp_NDVI = temp[0]

    #fv
    fv_tif_path = glob.glob(record_path + year + doy_end + '*fv*')
    temp = get_pixel_value(lon, lat, fv_tif_path[0])
    tmp_fv = temp[0]

    #agdd
    agdd_tif_path = glob.glob(record_path + year + doy_end + '*AGDD*')
    temp = get_pixel_value(lon, lat, agdd_tif_path[0])
    tmp_agdd = temp[0]

    #agdd
    agdd_planting_tif_path = glob.glob(record_path + year + doy_planting + '*AGDD*')
    temp = get_pixel_value(lon, lat, agdd_planting_tif_path[0])
    tmp_agdd_planting = temp[0]
    tmp_agdd = tmp_agdd - tmp_agdd_planting

    #get vegetation height
    tmp_veghgt = calculator.vegetation_height(tmp_agdd, cdl)

    #calculate temporal LE
    data_out = pd.DataFrame(
        {'DOY': [doy_end], 'LAI': [tmp_LAI], 'NDVI': [tmp_NDVI], 'albedo': [tmp_albedo], 'fv': [tmp_fv],
         'CDL': [cdl], 'AGDD': [tmp_agdd], 'veghgt': [tmp_veghgt], 'LE_CORR_5': [LE_pre[0]],'LE_CORR_4': [LE_pre[1]],
         'LE_CORR_3': [LE_pre[2]], 'LE_CORR_2': [LE_pre[3]], 'LE_CORR_1': [LE_pre[4]],  'LE_CORR_AVE': [LE_ave]})
    data_out = data_out.fillna(value=0)
    [tmp_LE_out] = rf_clear_model.predict(data_out)
    #print(array_LE_out[index])
    #calculate hourly ET from temporal LE
    tmp_AETH = 0.408 * tmp_LE_out * 3600 / 1000000

    # calculated from the in-situ Fluxnet data between 2003 and 2012, R-square is 0.800
    tmp_AETD = tmp_AETH * 8.413 + 0.4229

    tmp_AETD_str = str(tmp_AETD)
    #return DOY and daily ET
    #data_ET_out = pd.DataFrame({'DOY': doy_range, 'date': date_range, 'daily_ET(mm)': array_AETD})
    #print(doy_range, date_range, array_AETD, array_AETD_str)
    data_ET_out = pd.DataFrame({'DOY': [doy], 'date': [date], 'daily_ET(mm)': [tmp_AETD_str]})
    return data_ET_out

def calculate_ET_multipixel(use_path, lons, lats, years, doy_starts, doy_ends, doy_plantings, cdls):
    #get number of lon and lat
    lon_num = lons.__len__()
    lat_num = lats.__len__()
    if lon_num != lat_num:
        excep_df = pd.DataFrame({'DOY': ['000']})
        return excep_df
    pixel_num = lon_num

    ET_record = []
    for pixel_i in range(0, pixel_num):
        ET_temp = calculate_ET_pixel(use_path, [lons[pixel_i]], [lats[pixel_i]], years[pixel_i], doy_starts[pixel_i], doy_ends[pixel_i], doy_plantings[pixel_i], cdls[pixel_i])
        ET_record.append(ET_temp)
    #get output dataframe
    ET_output = ET_record[0]
    #if start doy larger than the record
    if ET_output.DOY[0] == '000':
        return ET_output.DOY[0]
    else:
        column_names = ['DOY', 'date', 'daily_ET_P01']
        for merge_i in range(0, pixel_num - 1):
            col_subname = 'daily_ET_P' + str(merge_i + 2).zfill(2)
            column_names.append(col_subname)
            ET_output = pd.merge(ET_output, ET_record[merge_i + 1], how='outer', on = ['DOY', 'date'])
        ET_output.columns = column_names
        ET_output = ET_output.sort_values(by = 'DOY')
        return ET_output

def calculate_ET_multipixel_NRT(use_path, lons, lats, years, doy_starts, doy_ends, doy_plantings, cdls):
    #get number of lon and lat
    lon_num = lons.__len__()
    lat_num = lats.__len__()
    if lon_num != lat_num:
        excep_df = pd.DataFrame({'DOY': ['000']})
        return excep_df
    pixel_num = lon_num

    ET_record = []
    for pixel_i in range(0, pixel_num):
        ET_temp = calculate_ET_pixel_NRT(use_path, [lons[pixel_i]], [lats[pixel_i]], years[pixel_i], doy_starts[pixel_i], doy_ends[pixel_i], doy_plantings[pixel_i], cdls[pixel_i])
        ET_record.append(ET_temp)
    #get output dataframe
    ET_output = ET_record[0]
    #if start doy larger than the record
    if ET_output.DOY[0] == '000':
        return ET_output.DOY[0]
    else:
        column_names = ['DOY', 'date', 'daily_ET_P01']
        for merge_i in range(0, pixel_num - 1):
            col_subname = 'daily_ET_P' + str(merge_i + 2).zfill(2)
            column_names.append(col_subname)
            ET_output = pd.merge(ET_output, ET_record[merge_i + 1], how='outer', on = ['DOY', 'date'])
        ET_output.columns = column_names
        ET_output = ET_output.sort_values(by = 'DOY')
        return ET_output

def calculate_ET_multipixel_fill_PRE(use_path, lons, lats, years, doys, doy_plantings, cdls):
    #get number of lon and lat
    lon_num = lons.__len__()
    lat_num = lats.__len__()
    if lon_num != lat_num:
        excep_df = pd.DataFrame({'DOY': ['000']})
        return excep_df
    pixel_num = lon_num

    ET_record = []
    for pixel_i in range(0, pixel_num):
        ET_temp = calculate_ET_pixel_fill_PRE(use_path, [lons[pixel_i]], [lats[pixel_i]], years[pixel_i], doys[pixel_i], doy_plantings[pixel_i], cdls[pixel_i])
        ET_record.append(ET_temp)
    #get output dataframe
    ET_output = ET_record[0]
    #if start doy larger than the record
    if ET_output.DOY[0] == '000':
        return ET_output.DOY[0]
    else:
        column_names = ['DOY', 'date', 'daily_ET_P01']
        for merge_i in range(0, pixel_num - 1):
            col_subname = 'daily_ET_P' + str(merge_i + 2).zfill(2)
            column_names.append(col_subname)
            ET_output = pd.merge(ET_output, ET_record[merge_i + 1], how='outer', on = ['DOY', 'date'])
        ET_output.columns = column_names
        ET_output = ET_output.sort_values(by = 'DOY')
        return ET_output

def calculate_LE_pixel(use_path, lon, lat, year, doy_start, doy_end, doy_planting, cdl):
    #calculate the ET time series of a given series
    folder_names = glob.glob(use_path + '*')
    folder_names.sort()
    folder_num = folder_names.__len__()
    lon = [lon[0]]
    lat = [lat[0]]

    #get the max doy in the folder
    doy_last = folder_names[folder_num - 3][-3:]
    if int(doy_start) > int(doy_last):
        excep_df = pd.DataFrame({'DOY': ['000']})
        return excep_df
    if int(doy_end) > int(doy_last):
        doy_end = doy_last

    # get the doy range and doy number
    doy_range = []
    date_range = []
    for doy_i in range(int(doy_start), int(doy_end) + 1):
        doy_temp = str(doy_i).zfill(3)
        doy_range.append(doy_temp)
        date_temp = year + JulianDate_to_MMDD(year, doy_temp)
        date_range.append(date_temp)
    doy_num = doy_range.__len__()

    #get the record folder
    record_path = folder_names[folder_num - 1]
    record_path = record_path.replace('\\', '/') + '/'

    #define the input and the proccessing arraies
    array_cdl = np.zeros(doy_num)

    # read array from data
    array_DSWrad = np.zeros(doy_num)
    array_DLWrad = np.zeros(doy_num)
    array_ULWrad = np.zeros(doy_num)
    array_Pres = np.zeros(doy_num)
    array_rh = np.zeros(doy_num)
    array_windspeed = np.zeros(doy_num)
    array_Ta = np.zeros(doy_num)
    array_Tamax = np.zeros(doy_num)
    array_Tamin = np.zeros(doy_num)
    array_LAI = np.zeros(doy_num)
    array_NDVI = np.zeros(doy_num)
    array_albedo = np.zeros(doy_num)
    array_emis = np.zeros(doy_num)
    array_fv = np.zeros(doy_num)
    array_LST = np.zeros(doy_num)
    array_agdd = np.zeros(doy_num)
    #array_agdd_planting = np.zeros(doy_num)

    # output parameters using only remote sensing data
    array_veghgt = array_Ta - array_Ta
    array_albedo_soil = array_Ta - array_Ta
    array_emis_soil = array_Ta - array_Ta
    array_wvp = array_Ta - array_Ta
    array_swvp = array_Ta - array_Ta
    array_sswvp = array_Ta - array_Ta
    array_vpd = array_Ta - array_Ta
    array_emis_air = array_Ta - array_Ta
    # array_Lsky = array_ta - array_ta
    array_psy = array_Ta - array_Ta
    array_Lv = array_Ta - array_Ta
    array_Ts_out = array_Ta - array_Ta
    array_Ls = array_Ta - array_Ta
    array_Rns = array_Ta - array_Ta
    array_Rnv = array_Ta - array_Ta
    array_Gs = array_Ta - array_Ta
    array_rvw = array_Ta - array_Ta
    array_rvd = array_Ta - array_Ta

    array_ras = array_Ta - array_Ta
    array_rav = array_Ta - array_Ta
    array_Tsd = array_Ta - array_Ta
    array_Tvd = array_Ta - array_Ta
    array_Tsw = array_Ta - array_Ta
    array_Tvw = array_Ta - array_Ta
    array_PLEv = array_Ta - array_Ta
    array_PLEs = array_Ta - array_Ta
    array_LEv = array_Ta - array_Ta
    array_LEs = array_Ta - array_Ta
    array_LEall = array_Ta - array_Ta

    array_ras0 = array_Ta - array_Ta
    array_rav0 = array_Ta - array_Ta
    array_Tsd0 = array_Ta - array_Ta
    array_Tvd0 = array_Ta - array_Ta
    array_Tsw0 = array_Ta - array_Ta
    array_Tvw0 = array_Ta - array_Ta
    array_PLEv0 = array_Ta - array_Ta
    array_PLEs0 = array_Ta - array_Ta
    array_LEv0 = array_Ta - array_Ta
    array_LEs0 = array_Ta - array_Ta
    array_LEall0 = array_Ta - array_Ta

    array_rasx = array_Ta - array_Ta
    array_ravx = array_Ta - array_Ta
    array_Tsdx = array_Ta - array_Ta
    array_Tvdx = array_Ta - array_Ta
    array_Tswx = array_Ta - array_Ta
    array_Tvwx = array_Ta - array_Ta
    array_PLEvx = array_Ta - array_Ta
    array_PLEsx = array_Ta - array_Ta
    array_LEvx = array_Ta - array_Ta
    array_LEsx = array_Ta - array_Ta
    array_LEallx = array_Ta - array_Ta
    array_AETH = array_Ta - array_Ta
    array_AETD = array_Ta - array_Ta
    array_LE_str = []

    #daily parameters for daily ET calculation
    array_DSWradD = array_Ta - array_Ta
    array_DLWradD = array_Ta - array_Ta
    array_ULWradD = array_Ta - array_Ta
    array_TaD = array_Ta - array_Ta
    array_psyD = array_Ta - array_Ta
    array_sswvpD = array_Ta - array_Ta
    array_WDD = array_Ta - array_Ta
    array_vpdD = array_Ta - array_Ta
    array_RnD = array_Ta - array_Ta
    array_GsD = array_Ta - array_Ta
    array_PETD = array_Ta - array_Ta
    array_Rnh = array_Ta - array_Ta
    array_Gsh = array_Ta - array_Ta
    array_PETH = array_Ta - array_Ta
    array_ETF = array_Ta - array_Ta
    array_AETDE = array_Ta - array_Ta

    #read training samples
    train_clear_file = record_path + 'training_clear.csv'
    #training data for clear condition
    train_clear_data = pd.read_csv(train_clear_file)
    train_clear_features = train_clear_data.drop(['LE_CORR'], axis=1)
    train_clear_targets = train_clear_data['LE_CORR']

    #train rf model for clear-condition
    rf_clear_model = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_clear_model.fit(train_clear_features, train_clear_targets)

    #array for LE and ET output
    array_LE_out = array_Ta - array_Ta
    array_ETH = array_Ta - array_Ta
    array_ETD = array_Ta - array_Ta

    #read input parameters from the tif files
    for doy in doy_range:
        #index of doy
        #print(doy)
        index = int(doy) - int(doy_range[0])
        #get the folder of the files
        use_doy_path = use_path + doy + '/'
        #albedo
        albedo_tif_path = glob.glob(use_doy_path + '*albedo*')
        temp = get_pixel_value(lon, lat, albedo_tif_path[0])
        array_albedo[index] = temp[0]
        #LAI
        LAI_tif_path = glob.glob(use_doy_path + '*LAI*')
        temp = get_pixel_value(lon, lat, LAI_tif_path[0])
        array_LAI[index] = temp[0]
        #NDVI
        NDVI_tif_path = glob.glob(use_doy_path + '*NDVI*')
        temp = get_pixel_value(lon, lat, NDVI_tif_path[0])
        array_NDVI[index] = temp[0]
        #emis
        emis_tif_path = glob.glob(use_doy_path + '*emis*')
        temp = get_pixel_value(lon, lat, emis_tif_path[0])
        array_emis[index] = temp[0]
        #fv
        fv_tif_path = glob.glob(use_doy_path + '*fv*')
        temp = get_pixel_value(lon, lat, fv_tif_path[0])
        array_fv[index] = temp[0]
        #LST
        LST_tif_path = glob.glob(use_doy_path + '*LST*')
        temp = get_pixel_value(lon, lat, LST_tif_path[0])
        array_LST[index] = temp[0]
        #DSWrad
        DSWrad_tif_path = glob.glob(use_doy_path + '*DSWradh_T23*')
        temp = get_pixel_value(lon, lat, DSWrad_tif_path[0])
        array_DSWrad[index] = temp[0]
        #DLWrad
        DLWrad_tif_path = glob.glob(use_doy_path + '*DLWradh_T23*')
        temp = get_pixel_value(lon, lat, DLWrad_tif_path[0])
        array_DLWrad[index] = temp[0]
        #ULWrad
        ULWrad_tif_path = glob.glob(use_doy_path + '*ULWradh_T23*')
        temp = get_pixel_value(lon, lat, ULWrad_tif_path[0])
        array_ULWrad[index] = temp[0]
        #Pres
        Pres_tif_path = glob.glob(use_doy_path + '*Presh_T23*')
        temp = get_pixel_value(lon, lat, Pres_tif_path[0])
        array_Pres[index] = temp[0]
        #rh
        rh_tif_path = glob.glob(use_doy_path + '*Relahmdyh_T23*')
        temp = get_pixel_value(lon, lat, rh_tif_path[0])
        array_rh[index] = temp[0]
        #windspeed
        windspeed_tif_path = glob.glob(use_doy_path + '*windspeedh_T23*')
        temp = get_pixel_value(lon, lat, windspeed_tif_path[0])
        array_windspeed[index] = temp[0]
        #Ta
        Ta_tif_path = glob.glob(use_doy_path + '*Tah_T23*')
        temp = get_pixel_value(lon, lat, Ta_tif_path[0])
        array_Ta[index] = temp[0]
        #agdd
        agdd_tif_path = glob.glob(record_path + year + doy + '*AGDD*')
        temp = get_pixel_value(lon, lat, agdd_tif_path[0])
        array_agdd[index] = temp[0]

        # if the date is before the crop planting date, continue
        if doy < doy_planting:
            continue
        #if LST equals to 0, continue
        elif array_LST[index] == 0:
            continue
        #exception of LST < air temperature
        elif array_LST[index] < array_Ta[index]:
            array_LST[index] = array_Ta[index] + 0.01

        #agdd
        agdd_planting_tif_path = glob.glob(record_path + year + doy_planting + '*AGDD*')
        temp = get_pixel_value(lon, lat, agdd_tif_path[0])
        array_agdd_planting = temp
        array_agdd[index] = array_agdd[index] - array_agdd_planting

        # calculate vegetation height
        array_veghgt[index] = calculator.vegetation_height(array_agdd[index], cdl)

            # mete parameter calculation
        array_swvp[index] = calculator.swvp(array_Ta[index])
        array_sswvp[index] = calculator.sswvp(array_Ta[index])
        array_wvp[index] = calculator.wvp(array_swvp[index], array_rh[index])
        array_vpd[index] = array_swvp[index] - array_wvp[index]
        array_emis_air[index] = calculator.emis_air(array_Ta[index], array_wvp[index])
        # array_Lsky[i, j] = calculator.Lsky(array_ta[i, j], array_emis_air[i, j])
        array_psy[index] = calculator.psy_cons(array_Ta[index])
        array_Lv[index] = calculator.Lv(array_Ta[index])

        # calculate albedo, NDVI fv and emis_soil
        array_albedo_soil[index] = calculator.albedo_soil(array_albedo[index], array_fv[index])
        array_emis_soil[index] = calculator.emis_soil(array_emis[index], array_fv[index])

        array_Ts_out[index] = calculator.TS_trans(array_LST[index], array_Ta[index], array_fv[index])
        # array_Ls[i, j] = calculator.Ls(array_emis_soil[i, j], array_Ts_out[i, j])
        array_Ls[index] = calculator.Ls(array_emis_soil[index], array_Ts_out[index])
        array_Rns[index] = calculator.Rns(array_albedo_soil[index], array_DSWrad[index], array_LAI[index],
                                      array_DLWrad[index], array_Lv[index], array_Ls[index])
        array_Rnv[index] = calculator.Rnv(array_DSWrad[index], array_LAI[index], array_DLWrad[index], array_Lv[index],
                                      array_Ls[index])
        array_Gs[index] = calculator.G_soil(array_Rns[index])

        # resistence
        r_vw = 100 / array_LAI[index]
        r_vd = 2000

        array_rvw[index] = r_vw
        array_rvd[index] = r_vd

        # initial status
        PSIm = 0
        PSIh = 0
        r_as0 = calculator.r_as(array_windspeed[index], PSIm, PSIh)
        r_av0 = calculator.r_av(array_veghgt[index], array_windspeed[index], PSIm, PSIh)

        Tsd0, Tsw0, Tvd0, Tvw0, PLEs0, PLEv0, LEs0, LEv0, LEall0 = calculator.LE_cal(array_fv[index], array_LST[index],
                                                                                     array_Rns[index], array_Rnv[index],
                                                                                     array_Gs[index], array_Ta[index],
                                                                                     array_vpd[index], array_psy[index],
                                                                                     array_sswvp[index], r_as0, r_av0,
                                                                                     r_vd, r_vw)

        # iterate for stable resistence
        while True:
            H = calculator.Sens_HE(array_LST[index], array_Ta[index], r_av0, array_LAI[index])
            ux = calculator.friction_velocity(array_windspeed[index], array_veghgt[index], PSIm)
            L = calculator.L_cons(array_Ta[index], ux, H)
            PSIm, PSIh = calculator.PSI(array_veghgt[index], L)
            r_as = calculator.r_as(array_windspeed[index], PSIm, PSIh)
            r_av = calculator.r_av(array_veghgt[index], array_windspeed[index], PSIm, PSIh)
            if abs(r_av / r_av0) > 3:
                r_av = r_av0
                r_as = r_as0
            if abs(r_av0 - r_av) >= 1:
                r_as0 = r_as
                r_av0 = r_av
            else:
                break

        Tsdx, Tswx, Tvdx, Tvwx, PLEsx, PLEvx, LEsx, LEvx, LEallx = calculator.LE_cal(array_fv[index], array_LST[index],
                                                                                     array_Rns[index], array_Rnv[index],
                                                                                     array_Gs[index], array_Ta[index],
                                                                                     array_vpd[index], array_psy[index],
                                                                                     array_sswvp[index], r_as, r_av,
                                                                                     r_vd, r_vw)

        if LEall0 <= LEallx:
            array_Tsd[index] = Tsd0
            array_Tsw[index] = Tsw0
            array_Tvd[index] = Tvd0
            array_Tvw[index] = Tvw0
            array_ras[index] = r_as0
            array_rav[index] = r_av0
            array_PLEs[index] = PLEs0
            array_PLEv[index] = PLEv0
            array_LEs[index] = LEs0
            array_LEv[index] = LEv0
            array_LEall[index] = LEall0
        else:
            array_Tsd[index] = Tsdx
            array_Tsw[index] = Tswx
            array_Tvd[index] = Tvdx
            array_Tvw[index] = Tvwx
            array_ras[index] = r_as
            array_rav[index] = r_av
            array_PLEs[index] = PLEsx
            array_PLEv[index] = PLEvx
            array_LEs[index] = LEsx
            array_LEv[index] = LEvx
            array_LEall[index] = LEallx

        array_Tsd0[index] = Tsd0
        array_Tsw0[index] = Tsw0
        array_Tvd0[index] = Tvd0
        array_Tvw0[index] = Tvw0
        array_ras0[index] = r_as0
        array_rav0[index] = r_av0
        array_PLEs0[index] = PLEs0
        array_PLEv0[index] = PLEv0
        array_LEs0[index] = LEs0
        array_LEv0[index] = LEv0
        array_LEall0[index] = LEall0

        array_Tsdx[index] = Tsdx
        array_Tswx[index] = Tswx
        array_Tvdx[index] = Tvdx
        array_Tvwx[index] = Tvwx
        array_rasx[index] = r_as
        array_ravx[index] = r_av
        array_PLEsx[index] = PLEsx
        array_PLEvx[index] = PLEvx
        array_LEsx[index] = LEsx
        array_LEvx[index] = LEvx
        array_LEallx[index] = LEallx

        #calculate temporal LE
        data_out = pd.DataFrame(
            {'NDVI': [array_NDVI[index]], 'fv': [array_fv[index]], 'LST': [array_LST[index]], 'LAI': [array_LAI[index]],
             'Ta': [array_Ta[index]], 'DSWrad': [array_DSWrad[index]], 'AGDD': [array_agdd[index]], 'veghgt': [array_veghgt[index]],
             'PLEvx': [array_PLEvx[index]], 'PLEv0': [array_PLEv0[index]], 'Rnv': [array_Rnv[index]], 'r_vw': [array_rvw[index]]})
        data_out = data_out.fillna(value=0)
        [array_LE_out[index]] = rf_clear_model.predict(data_out)
        #print(array_LE_out[index])
        '''
        #calculate hourly ET from temporal LE
        array_AETH[index] = 0.408 * array_LE_out[index] * 3600 / 1000000

        #DSWrad
        DSWradD_tif_path = glob.glob(use_doy_path + '*DSWradh_sumD*')
        temp = get_pixel_value(lon, lat, DSWradD_tif_path[0])
        array_DSWradD[index] = temp[0]
        #DSWrad
        DLWradD_tif_path = glob.glob(use_doy_path + '*DLWradh_sumD*')
        temp = get_pixel_value(lon, lat, DLWradD_tif_path[0])
        array_DLWradD[index] = temp[0]
        #ULWrad
        ULWradD_tif_path = glob.glob(use_doy_path + '*ULWradh_sumD*')
        temp = get_pixel_value(lon, lat, ULWradD_tif_path[0])
        array_ULWradD[index] = temp[0]
        #Ta
        TaD_tif_path = glob.glob(use_doy_path + '*Tah_meanD*')
        temp = get_pixel_value(lon, lat, TaD_tif_path[0])
        array_TaD[index] = temp[0]
        #psy
        psyD_tif_path = glob.glob(use_doy_path + '*psy_meanD*')
        temp = get_pixel_value(lon, lat, psyD_tif_path[0])
        array_psyD[index] = temp[0]
        #sswvp
        sswvpD_tif_path = glob.glob(use_doy_path + '*sswvp_meanD*')
        temp = get_pixel_value(lon, lat, sswvpD_tif_path[0])
        array_sswvpD[index] = temp[0]
        #WD
        WDD_tif_path = glob.glob(use_doy_path + '*windspeedh_meanD*')
        temp = get_pixel_value(lon, lat, WDD_tif_path[0])
        array_WDD[index] = temp[0]
        #vpd
        vpdD_tif_path = glob.glob(use_doy_path + '*vpd_meanD*')
        temp = get_pixel_value(lon, lat, vpdD_tif_path[0])
        array_vpdD[index] = temp[0]

        # calculate Rn (J)
        array_RnD[index] = (1 - array_albedo[index]) * array_DSWradD[index] + array_DLWradD[index] - array_ULWradD[index]
        # calculate Gs (J)
        array_GsD[index] = 0.296 * array_RnD[index]

        # calculate daily Potential ET
        array_PETD[index] = (0.408 * array_sswvpD[index] * (
                    array_RnD[index] - array_GsD[index]) / 1000000 + 900 * array_psyD[index] * array_WDD[index] * array_vpdD[index] / array_TaD[index]) / (
                                 array_sswvpD[index] + array_psyD[index] * (1 + 0.34 * array_WDD[index]))

        # hourly Rn and Gs at the observation time
        array_Rnh[index] = 3600 * ((1 - array_albedo[index]) * array_DSWrad[index] + array_DLWrad[index] - array_ULWrad[index])
        # calculate Gs (J)
        array_Gsh[index] = 0.296 * array_Rnh[index]

        # calculate daily Potential ET
        array_PETH[index] = (0.408 * array_sswvp[index] * (
                    array_Rnh[index] - array_Rnh[index]) / 1000000 + 37 * array_psy[index] * array_windspeed[index] * array_vpd[index] / array_Ta[index]) / (
                                 array_sswvp[index] + array_psy[index] * (1 + 0.34 * array_windspeed[index]))

        #calculate ET fraction and then actuall ET, also calculate the ratio based daily ET
        array_ETF[index] = array_AETH[index] / array_PETH[index]
        array_AETD[index] = array_PETD[index] * array_ETF[index]
        # calculated from the in-situ Fluxnet data between 2003 and 2012, R-square is 0.800
        array_AETDE[index] = array_AETH[index] * 8.413 + 0.4229

        if array_PETD[index] / array_PETH[index] > 12:
            array_AETD[index] = array_AETDE[index]
        elif array_PETD[index] / array_PETH[index] < 6:
            array_AETD[index] = array_AETDE[index]
        #print(array_AETD[index])
        #array_AETD_str.append(str(array_AETD[index]))
        '''
    doy_number = array_LE_out.__len__()
    for doy_i in range(0, doy_number):
        array_LE_str.append(str(array_LE_out[doy_i]))
    #return DOY and daily ET
    #data_ET_out = pd.DataFrame({'DOY': doy_range, 'date': date_range, 'daily_ET(mm)': array_AETD})
    #print(doy_range, date_range, array_AETD, array_AETD_str)
    data_LE_out = pd.DataFrame({'DOY': doy_range, 'date': date_range, 'daily_ET(mm)': array_LE_str})
    return data_LE_out

def calculate_LE_PRI_pixel(use_path, lon, lat, year, doy_start, doy_end, doy_planting, cdl):
    #calculate the ET time series of a given series
    folder_names = glob.glob(use_path + '*')
    folder_names.sort()
    folder_num = folder_names.__len__()
    lon = [lon[0]]
    lat = [lat[0]]

    #get the max doy in the folder
    doy_last = folder_names[folder_num - 3][-3:]
    if int(doy_start) > int(doy_last):
        excep_df = pd.DataFrame({'DOY': ['000']})
        return excep_df
    if int(doy_end) > int(doy_last):
        doy_end = doy_last

    # get the doy range and doy number
    doy_range = []
    date_range = []
    for doy_i in range(int(doy_start), int(doy_end) + 1):
        doy_temp = str(doy_i).zfill(3)
        doy_range.append(doy_temp)
        date_temp = year + JulianDate_to_MMDD(year, doy_temp)
        date_range.append(date_temp)
    doy_num = doy_range.__len__()

    #get the record folder
    record_path = folder_names[folder_num - 1]
    record_path = record_path.replace('\\', '/') + '/'

    #define the input and the proccessing arraies
    array_cdl = np.zeros(doy_num)

    # read array from data
    array_DSWrad = np.zeros(doy_num)
    array_DLWrad = np.zeros(doy_num)
    array_ULWrad = np.zeros(doy_num)
    array_Pres = np.zeros(doy_num)
    array_rh = np.zeros(doy_num)
    array_windspeed = np.zeros(doy_num)
    array_Ta = np.zeros(doy_num)
    array_LAI = np.zeros(doy_num)
    array_NDVI = np.zeros(doy_num)
    array_albedo = np.zeros(doy_num)
    array_fv = np.zeros(doy_num)
    array_agdd = np.zeros(doy_num)

    # output parameters using only remote sensing data
    array_veghgt = array_Ta - array_Ta
    array_LE_str = []

    #read training samples
    train_clear_file = record_path + 'train_pri.csv'
    #training data for clear condition
    train_clear_data = pd.read_csv(train_clear_file)
    train_clear_features = train_clear_data.drop(['LE_CORR'], axis=1)
    train_clear_targets = train_clear_data['LE_CORR']

    #train rf model for clear-condition
    rf_clear_model = RandomForestRegressor(oob_score=True, random_state=1000)
    rf_clear_model.fit(train_clear_features, train_clear_targets)

    #array for LE and ET output
    array_LE_out = array_Ta - array_Ta

    #read input parameters from the tif files
    for doy in doy_range:
        #index of doy
        #print(doy)
        index = int(doy) - int(doy_range[0])
        #get the folder of the files
        use_doy_path = use_path + doy + '/'
        #albedo
        albedo_tif_path = glob.glob(use_doy_path + '*albedo*')
        temp = get_pixel_value(lon, lat, albedo_tif_path[0])
        array_albedo[index] = temp[0]
        #LAI
        LAI_tif_path = glob.glob(use_doy_path + '*LAI*')
        temp = get_pixel_value(lon, lat, LAI_tif_path[0])
        array_LAI[index] = temp[0]
        #NDVI
        NDVI_tif_path = glob.glob(use_doy_path + '*NDVI*')
        temp = get_pixel_value(lon, lat, NDVI_tif_path[0])
        array_NDVI[index] = temp[0]
        #fv
        fv_tif_path = glob.glob(use_doy_path + '*fv*')
        temp = get_pixel_value(lon, lat, fv_tif_path[0])
        array_fv[index] = temp[0]
        #DSWrad
        DSWrad_tif_path = glob.glob(use_doy_path + '*DSWradh_T23*')
        temp = get_pixel_value(lon, lat, DSWrad_tif_path[0])
        array_DSWrad[index] = temp[0]
        #DLWrad
        DLWrad_tif_path = glob.glob(use_doy_path + '*DLWradh_T23*')
        temp = get_pixel_value(lon, lat, DLWrad_tif_path[0])
        array_DLWrad[index] = temp[0]
        #ULWrad
        ULWrad_tif_path = glob.glob(use_doy_path + '*ULWradh_T23*')
        temp = get_pixel_value(lon, lat, ULWrad_tif_path[0])
        array_ULWrad[index] = temp[0]
        #Pres
        Pres_tif_path = glob.glob(use_doy_path + '*Presh_T23*')
        temp = get_pixel_value(lon, lat, Pres_tif_path[0])
        array_Pres[index] = temp[0]
        #rh
        rh_tif_path = glob.glob(use_doy_path + '*Relahmdyh_T23*')
        temp = get_pixel_value(lon, lat, rh_tif_path[0])
        array_rh[index] = temp[0]
        #windspeed
        windspeed_tif_path = glob.glob(use_doy_path + '*windspeedh_T23*')
        temp = get_pixel_value(lon, lat, windspeed_tif_path[0])
        array_windspeed[index] = temp[0]
        #Ta
        Ta_tif_path = glob.glob(use_doy_path + '*Tah_T23*')
        temp = get_pixel_value(lon, lat, Ta_tif_path[0])
        array_Ta[index] = temp[0]
        #agdd
        agdd_tif_path = glob.glob(record_path + year + doy + '*AGDD*')
        temp = get_pixel_value(lon, lat, agdd_tif_path[0])
        array_agdd[index] = temp[0]

        # if the date is before the crop planting date, continue
        if doy < doy_planting:
            continue

        #agdd
        agdd_planting_tif_path = glob.glob(record_path + year + doy_planting + '*AGDD*')
        temp = get_pixel_value(lon, lat, agdd_tif_path[0])
        array_agdd_planting = temp
        array_agdd[index] = array_agdd[index] - array_agdd_planting

        # calculate vegetation height
        array_veghgt[index] = calculator.vegetation_height(array_agdd[index], cdl)

        #calculate temporal LE
        data_out = pd.DataFrame(
            {'DSWrad': [array_DSWrad[index]],'DLWrad': [array_DLWrad[index]], 'ULWrad': [array_ULWrad[index]],
             'Pres': [array_Pres[index]], 'rh': [array_rh[index]], 'windspeed': [array_windspeed[index]], 'Ta': [array_Ta[index]],
             'LAI': [array_LAI[index]],'NDVI': [array_NDVI[index]], 'albedo': [array_albedo[index]],
             'fv': [array_fv[index]], 'CDL': [array_cdl[index]], 'AGDD': [array_agdd[index]], 'veghgt': [array_veghgt[index]]})
        data_out = data_out.fillna(value=0)
        [array_LE_out[index]] = rf_clear_model.predict(data_out)
        #print(array_LE_out[index])
    doy_number = array_LE_out.__len__()
    for doy_i in range(0, doy_number):
        array_LE_str.append(str(array_LE_out[doy_i]))
    #return DOY and daily ET
    #data_ET_out = pd.DataFrame({'DOY': doy_range, 'date': date_range, 'daily_ET(mm)': array_AETD})
    #print(doy_range, date_range, array_AETD, array_AETD_str)
    data_LE_out = pd.DataFrame({'DOY': doy_range, 'date': date_range, 'LE(W/m2)': array_LE_str})
    return data_LE_out

#mask the raster using a raster file
def img_mask_raster(ori_file, mask_file, out_file):
    # the mask image should be a image of 0/1, 0 denotes pixels to be masked
    #the ori_file and mask file should be of the same projection and bound
    file_geo = gdal.Open(ori_file, gdal.GA_ReadOnly)

    ori_array = readtiff(ori_file)
    mask_array = readtiff(mask_file)
    ori_shape = ori_array.shape
    mask_shape = mask_array.shape
    shape_x = min(ori_shape[0], mask_shape[0])
    shape_y = min(ori_shape[1], mask_shape[1])
    ori_array_new = ori_array[0:shape_x, 0:shape_y]
    mask_array_new = mask_array[0:shape_x, 0:shape_y]
    mask_array_new[np.where(mask_array_new == 1)] = 0
    mask_array_new[np.where(mask_array_new == 2)] = 1

    out_array = ori_array_new * mask_array_new

    #write the LE file to disk as tiff
    driver = gdal.GetDriverByName('Gtiff')
    outRaster = driver.Create(out_file, shape_y, shape_x, 1, gdal.GDT_Float64)
    outRaster.SetGeoTransform(file_geo.GetGeoTransform())
    outRaster.SetProjection(file_geo.GetProjection())
    outRaster.GetRasterBand(1).WriteArray(out_array)
    outRaster = None

    return 0

#calculate the histogram statistics of a image
def img_statistics(file, min_value, max_value, step_num):
    #file: the input file
    #min_value: minvalue used for the statistics
    #max_value: maxvalue used for the statistics
    #step_num: number of binds for the statistics
    # read the image file
    img_array = readtiff(file)
    img_array[np.where(img_array == 0)] = -9999
    hist, bins = np.histogram(img_array, bins=step_num, range=(min_value, max_value))
    total_pixel = sum(hist)
    if total_pixel == 0:
        total_pixel = 1
    #get the number of pixels less than min and larger than max
    min_num = np.sum(img_array < min_value)
    max_num = np.sum(img_array > max_value)

    statis = pd.DataFrame(columns=('category', 'pixels'))
    statis = statis.append([{'category': 'less than ' + str(min_value), 'pixels': str(min_num)}], ignore_index=True)
    len = hist.__len__()
    for i in range(0,len):
        #string in the category colume
        cate_str = str(round(bins[i],2)) + '~' + str(round(bins[i+1],2))
        pixel_number = str(hist[i])
        #percent_ratio = "%.2f" % (pixel_ratio * 100) + '%'
        statis = statis.append([{'category':cate_str, 'pixels':pixel_number}], ignore_index=True)
    statis = statis.append([{'category': 'larger than ' + str(max_value), 'pixels': str(max_num)}], ignore_index=True)

    return statis

def get_pixel_value_folder(lon, lat, path):
    #get the pixel value from tif file using lon and lat
    pixel_number = lon.__len__()
    files = glob.glob(path + '*.tif')

    for file in files:
        temp = get_pixel_value_mul(lon, lat, file)
        data_out = pd.DataFrame({'P01': temp[0]})

        for merge_i in range(1, pixel_number):
            col_subname = 'P' + str(merge_i + 1).zfill(2)
            data_out = pd.concat([data_out, pd.DataFrame({col_subname: temp[merge_i]})], sort=False)

        para_name = file.strip(path).strip('.tif')
        out_name = path + para_name + '.csv'
        data_out.to_csv(out_name)

    return 0