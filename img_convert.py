import geojson as gj
from geojson import Polygon
from osgeo import ogr, osr, gdal
import numpy as np
import netCDF4 as nc
import shapefile
import calendar
import glob
import os
#os.environ['PROJ_LIB'] ='C:/Users/Administrator/Anaconda3/envs/WS/Lib/site-packages/osgeo/data/proj'#only for PC
# Enable GDAL/OGR exceptions
gdal.UseExceptions()

# GDAL & OGR memory drivers
GDAL_MEMORY_DRIVER = gdal.GetDriverByName('MEM')
OGR_MEMORY_DRIVER = ogr.GetDriverByName('Memory')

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

def cut_by_geojson(input_file, output_file, clip_geojson):

    # Get coords for bounding box
    x, y = zip(*gj.utils.coords(clip_geojson))
    min_x, max_x, min_y, max_y = min(x), max(x), min(y), max(y)

    # Open original data as read only
    dataset = gdal.Open(input_file, gdal.GA_ReadOnly)

    bands = dataset.RasterCount

    # Getting georeference info
    transform = dataset.GetGeoTransform()
    projection = dataset.GetProjection()
    xOrigin = transform[0]
    yOrigin = transform[3]
    pixelWidth = transform[1]
    pixelHeight = -transform[5]

    # Getting spatial reference of input raster
    srs = osr.SpatialReference()
    srs.ImportFromWkt(projection)

    # WGS84 projection reference
    OSR_WGS84_REF = osr.SpatialReference()
    OSR_WGS84_REF.ImportFromEPSG(4326)

    # OSR transformation
    wgs84_to_image_trasformation = osr.CoordinateTransformation(OSR_WGS84_REF,srs)
    XYmin = wgs84_to_image_trasformation.TransformPoint(min_x, max_y)
    XYmax = wgs84_to_image_trasformation.TransformPoint(max_x, min_y)

    # Computing Point1(i1,j1), Point2(i2,j2)
    i1 = int((XYmin[0] - xOrigin) / pixelWidth)
    j1 = int((yOrigin - XYmin[1]) / pixelHeight)
    i2 = int((XYmax[0] - xOrigin) / pixelWidth)
    j2 = int((yOrigin - XYmax[1]) / pixelHeight)
    new_cols = i2 - i1 + 1
    new_rows = j2 - j1 + 1

    # New upper-left X,Y values
    new_x = xOrigin + i1 * pixelWidth
    new_y = yOrigin - j1 * pixelHeight
    new_transform = (new_x, transform[1], transform[2], new_y, transform[4],
                     transform[5])

    wkt_geom = ogr.CreateGeometryFromJson(str(clip_geojson))
    wkt_geom.Transform(wgs84_to_image_trasformation)

    target_ds = GDAL_MEMORY_DRIVER.Create('', new_cols, new_rows, 1,
                                          gdal.GDT_Byte)
    target_ds.SetGeoTransform(new_transform)
    target_ds.SetProjection(projection)

    # Create a memory layer to rasterize from.
    ogr_dataset = OGR_MEMORY_DRIVER.CreateDataSource('shapemask')
    ogr_layer = ogr_dataset.CreateLayer('shapemask', srs=srs)
    ogr_feature = ogr.Feature(ogr_layer.GetLayerDefn())
    ogr_feature.SetGeometryDirectly(ogr.Geometry(wkt=wkt_geom.ExportToWkt()))
    ogr_layer.CreateFeature(ogr_feature)

    gdal.RasterizeLayer(target_ds, [1], ogr_layer, burn_values=[1],
                        options=["ALL_TOUCHED=TRUE"])

    # Create output file
    driver = gdal.GetDriverByName('GTiff')
    outds = driver.Create(output_file, new_cols, new_rows, bands,
                          gdal.GDT_Float32)

    # Read in bands and store all the data in bandList
    mask_array = target_ds.GetRasterBand(1).ReadAsArray()
    band_list = []

    for i in range(bands):
        band_list.append(dataset.GetRasterBand(i + 1).ReadAsArray(i1, j1,
                         new_cols, new_rows))

    for j in range(bands):
        data = np.where(mask_array == 1, band_list[j], mask_array)
        outds.GetRasterBand(j + 1).SetNoDataValue(0)
        outds.GetRasterBand(j + 1).WriteArray(data)

    outds.SetProjection(projection)
    outds.SetGeoTransform(new_transform)

    target_ds = None
    dataset = None
    outds = None
    ogr_dataset = None

def UCARnc2tif_HRLDAS_ANA (input_file, para_name, output_name):
    #read the input file of netcdf format
    file = nc.Dataset(input_file, 'r')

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

    # example array and define the out put array
    array_exp = np.asarray(file.variables['QFX'])[0]
    array_new = array_exp - array_exp
    img_size = array_exp.shape

    #read the array from the nc file
    if para_name == 'ET':
        array_out = np.asarray(file.variables['QFX'])[0]
    elif para_name == 'SM1':
        array_out = np.asarray(file.variables['SOIL_M'])[0][0]
    elif para_name == 'SM2':
        array_out = np.asarray(file.variables['SOIL_M'])[0][1]
    elif para_name == 'SM3':
        array_out = np.asarray(file.variables['SOIL_M'])[0][2]
    elif para_name == 'SM4':
        array_out = np.asarray(file.variables['SOIL_M'])[0][3]

    for i in range(int(img_size[0])):
        array_new[i, :] = array_out[img_size[0] - 1 - i, :]

    # output the file
    driver = gdal.GetDriverByName('GTiff');
    out_tif_name = output_name;
    out_tif = driver.Create(out_tif_name, para_N_Lon, para_N_Lat, 1, gdal.GDT_Float32);
    geotransform = (para_LonMin, para_Lon_Res, 0, para_LatMax, 0, -para_Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    # srs = osr.SpatialReference();
    # srs.ImportFromWkt(proj);
    out_tif.SetProjection(para_srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(array_new)
    out_tif.FlushCache()
    out_tif = None

    return 0

def UCARnc2tif_HRLDAS_ANA_SM (input_path, output_path, year, doy):
    #read the input file of netcdf format
    monthday = JulianDate_to_MMDD(year, doy)
    filename = glob.glob(input_path + '*' + year + monthday + '16*')
    file = nc.Dataset(filename[0], 'r')

    output_SM1_name = output_path + year + doy + '_SM1_temp.tif'
    output_SM2_name = output_path + year + doy + '_SM2_temp.tif'
    output_SM3_name = output_path + year + doy + '_SM3_temp.tif'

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

    # example array and define the out put array
    array_exp = np.asarray(file.variables['QFX'])[0]
    array_SM1_new = array_exp - array_exp
    array_SM2_new = array_exp - array_exp
    array_SM3_new = array_exp - array_exp
    img_size = array_exp.shape

    #read the array from the nc file
    array_SM1 = np.asarray(file.variables['SOIL_M'])[0][0]
    array_SM2 = np.asarray(file.variables['SOIL_M'])[0][1]
    array_SM3 = np.asarray(file.variables['SOIL_M'])[0][2]

    for i in range(int(img_size[0])):
        array_SM1_new[i, :] = array_SM1[img_size[0] - 1 - i, :]
        array_SM2_new[i, :] = array_SM2[img_size[0] - 1 - i, :]
        array_SM3_new[i, :] = array_SM3[img_size[0] - 1 - i, :]

    array_SM1_new[np.where(array_SM1_new == 9.96920996838687e+36)] = 0
    array_SM2_new[np.where(array_SM2_new == 9.96920996838687e+36)] = 0
    array_SM3_new[np.where(array_SM3_new == 9.96920996838687e+36)] = 0

    # output the file
    driver = gdal.GetDriverByName('GTiff');
    out_tif_name = output_SM1_name;
    out_tif = driver.Create(out_tif_name, para_N_Lon, para_N_Lat, 1, gdal.GDT_Float32);
    geotransform = (para_LonMin, para_Lon_Res, 0, para_LatMax, 0, -para_Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    # srs = osr.SpatialReference();
    # srs.ImportFromWkt(proj);
    out_tif.SetProjection(para_srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(array_SM1_new)
    out_tif.FlushCache()
    out_tif = None

    # output the file
    driver = gdal.GetDriverByName('GTiff');
    out_tif_name = output_SM2_name;
    out_tif = driver.Create(out_tif_name, para_N_Lon, para_N_Lat, 1, gdal.GDT_Float32);
    geotransform = (para_LonMin, para_Lon_Res, 0, para_LatMax, 0, -para_Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    # srs = osr.SpatialReference();
    # srs.ImportFromWkt(proj);
    out_tif.SetProjection(para_srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(array_SM2_new)
    out_tif.FlushCache()
    out_tif = None

    # output the file
    driver = gdal.GetDriverByName('GTiff');
    out_tif_name = output_SM3_name;
    out_tif = driver.Create(out_tif_name, para_N_Lon, para_N_Lat, 1, gdal.GDT_Float32);
    geotransform = (para_LonMin, para_Lon_Res, 0, para_LatMax, 0, -para_Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    # srs = osr.SpatialReference();
    # srs.ImportFromWkt(proj);
    out_tif.SetProjection(para_srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(array_SM3_new)
    out_tif.FlushCache()
    out_tif = None
    return [output_SM1_name, output_SM2_name, output_SM3_name]

def UCARnc2tif_HRLDAS_FCST_SM (input_path, output_path, year, doy):
    #read the input file of netcdf format
    monthday = JulianDate_to_MMDD(year, doy)
    filename = glob.glob(input_path + '*' + year + monthday + '16*')
    file = nc.Dataset(filename[0], 'r')

    output_SM1_name = output_path + year + doy + '_SM1_temp.tif'
    output_SM2_name = output_path + year + doy + '_SM2_temp.tif'
    output_SM3_name = output_path + year + doy + '_SM3_temp.tif'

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

    # example array and define the out put array
    array_exp = np.asarray(file.variables['QFX'])[0]
    array_SM1_new = array_exp - array_exp
    array_SM2_new = array_exp - array_exp
    array_SM3_new = array_exp - array_exp
    img_size = array_exp.shape

    #read the array from the nc file
    array_SM1 = np.asarray(file.variables['SOIL_M'])[0][0]
    array_SM2 = np.asarray(file.variables['SOIL_M'])[0][1]
    array_SM3 = np.asarray(file.variables['SOIL_M'])[0][2]

    for i in range(int(img_size[0])):
        array_SM1_new[i, :] = array_SM1[img_size[0] - 1 - i, :]
        array_SM2_new[i, :] = array_SM2[img_size[0] - 1 - i, :]
        array_SM3_new[i, :] = array_SM3[img_size[0] - 1 - i, :]

    array_SM1_new[np.where(array_SM1_new == 9.96920996838687e+36)] = 0
    array_SM2_new[np.where(array_SM2_new == 9.96920996838687e+36)] = 0
    array_SM3_new[np.where(array_SM3_new == 9.96920996838687e+36)] = 0

    # output the file
    driver = gdal.GetDriverByName('GTiff');
    out_tif_name = output_SM1_name;
    out_tif = driver.Create(out_tif_name, para_N_Lon, para_N_Lat, 1, gdal.GDT_Float32);
    geotransform = (para_LonMin, para_Lon_Res, 0, para_LatMax, 0, -para_Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    # srs = osr.SpatialReference();
    # srs.ImportFromWkt(proj);
    out_tif.SetProjection(para_srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(array_SM1_new)
    out_tif.FlushCache()
    out_tif = None

    # output the file
    driver = gdal.GetDriverByName('GTiff');
    out_tif_name = output_SM2_name;
    out_tif = driver.Create(out_tif_name, para_N_Lon, para_N_Lat, 1, gdal.GDT_Float32);
    geotransform = (para_LonMin, para_Lon_Res, 0, para_LatMax, 0, -para_Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    # srs = osr.SpatialReference();
    # srs.ImportFromWkt(proj);
    out_tif.SetProjection(para_srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(array_SM2_new)
    out_tif.FlushCache()
    out_tif = None

    # output the file
    driver = gdal.GetDriverByName('GTiff');
    out_tif_name = output_SM3_name;
    out_tif = driver.Create(out_tif_name, para_N_Lon, para_N_Lat, 1, gdal.GDT_Float32);
    geotransform = (para_LonMin, para_Lon_Res, 0, para_LatMax, 0, -para_Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    # srs = osr.SpatialReference();
    # srs.ImportFromWkt(proj);
    out_tif.SetProjection(para_srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(array_SM3_new)
    out_tif.FlushCache()
    out_tif = None
    return [output_SM1_name, output_SM2_name, output_SM3_name]

def UCARnc2tif_HRLDAS_FCST (input_file, para_name, output_name):
    #read the input file of netcdf format
    file = nc.Dataset(input_file, 'r')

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

    # example array and define the out put array
    array_exp = np.asarray(file.variables['QFX'])[0]
    array_new = array_exp - array_exp
    img_size = array_exp.shape

    #read the array from the nc file
    if para_name == 'ET':
        array_out = np.asarray(file.variables['QFX'])[0]
    elif para_name == 'SM1':
        array_out = np.asarray(file.variables['SOIL_M'])[0][0]
    elif para_name == 'SM2':
        array_out = np.asarray(file.variables['SOIL_M'])[0][1]
    elif para_name == 'SM3':
        array_out = np.asarray(file.variables['SOIL_M'])[0][2]
    elif para_name == 'SM4':
        array_out = np.asarray(file.variables['SOIL_M'])[0][3]

    for i in range(int(img_size[0])):
        array_new[i, :] = array_out[img_size[0] - 1 - i, :]

    # output the file
    driver = gdal.GetDriverByName('GTiff');
    out_tif_name = output_name;
    out_tif = driver.Create(out_tif_name, para_N_Lon, para_N_Lat, 1, gdal.GDT_Float32);
    geotransform = (para_LonMin, para_Lon_Res, 0, para_LatMax, 0, -para_Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    # srs = osr.SpatialReference();
    # srs.ImportFromWkt(proj);
    out_tif.SetProjection(para_srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(array_new)
    out_tif.FlushCache()
    out_tif = None

    return 0

def UCARnc2tif_HRLDAS_GFS (input_file, para_name, output_name):
    #read the input file of netcdf format
    file = nc.Dataset(input_file, 'r')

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

    # example array and define the out put array
    array_exp = np.asarray(file.variables[para_name])[0]
    array_new = array_exp - array_exp
    img_size = array_exp.shape

    #read the array from the nc file
    array_out = np.asarray(file.variables[para_name])[0]

    for i in range(int(img_size[0])):
        array_new[i, :] = array_out[img_size[0] - 1 - i, :]

    # output the file
    driver = gdal.GetDriverByName('GTiff');
    out_tif_name = output_name;
    out_tif = driver.Create(out_tif_name, para_N_Lon, para_N_Lat, 1, gdal.GDT_Float32);
    geotransform = (para_LonMin, para_Lon_Res, 0, para_LatMax, 0, -para_Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    # srs = osr.SpatialReference();
    # srs.ImportFromWkt(proj);
    out_tif.SetProjection(para_srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(array_new)
    out_tif.FlushCache()
    out_tif = None

    return 0

def UCARnc2tif_HRLDAS_NWM (input_file, para_name, output_name):
    #read the input file of netcdf format
    file = nc.Dataset(input_file, 'r')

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

    # example array and define the out put array
    array_exp = np.asarray(file.variables[para_name])[0]
    array_new = array_exp - array_exp
    img_size = array_exp.shape

    #read the array from the nc file
    array_out = np.asarray(file.variables[para_name])[0]

    for i in range(int(img_size[0])):
        array_new[i, :] = array_out[img_size[0] - 1 - i, :]

    # output the file
    driver = gdal.GetDriverByName('GTiff');
    out_tif_name = output_name;
    out_tif = driver.Create(out_tif_name, para_N_Lon, para_N_Lat, 1, gdal.GDT_Float32);
    geotransform = (para_LonMin, para_Lon_Res, 0, para_LatMax, 0, -para_Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    # srs = osr.SpatialReference();
    # srs.ImportFromWkt(proj);
    out_tif.SetProjection(para_srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(array_new)
    out_tif.FlushCache()
    out_tif = None

    return 0

def UCARnc2tif_NWM (input_file, para_name, output_file):
    #read the input file of netcdf format
    file = nc.Dataset(input_file, 'r')

    #get the transformation
    Lon = file.variables['x'][:];
    Lat = file.variables['y'][:];
    pro_info = file.variables['ProjectionCoordinateSystem']
    proj = pro_info.esri_pe_string

    # example array and define the out put array
    array_exp = np.asarray(file.variables['T2D'])[0]
    array_new = array_exp - array_exp
    img_size = array_exp.shape

    #read the array from the nc file
    if para_name == 'TMP':
        array_out = np.asarray(file.variables['T2D'])[0]
        array_out[np.where(array_out == -1009900)] = 0
    elif para_name == 'PREP':
        array_out = np.asarray(file.variables['RAINRATE'])[0]
        array_out[np.where(array_out == -9999000)] = 0

    for i in range(int(img_size[0])):
        array_new[i, :] = array_out[img_size[0] - 1 - i, :]

    # max and min Lon/lat
    LonMin, LatMax, LonMax, LatMin = [Lon.min(), Lat.max(), Lon.max(), Lat.min()];

    # resolution
    N_Lat = Lat.__len__();
    N_Lon = Lon.__len__();
    Lon_Res = (LonMax - LonMin) / (float(N_Lon) - 1);
    Lat_Res = (LatMax - LatMin) / (float(N_Lat) - 1);

    driver = gdal.GetDriverByName('GTiff');
    out_tif = driver.Create(output_file, N_Lon, N_Lat, 1, gdal.GDT_Float32);
    geotransform = (LonMin, Lon_Res, 0, LatMax, 0, -Lat_Res);
    out_tif.SetGeoTransform(geotransform);
    srs = osr.SpatialReference();
    srs.ImportFromWkt(proj);
    out_tif.SetProjection(srs.ExportToWkt());
    out_tif.GetRasterBand(1).WriteArray(array_new)
    out_tif.FlushCache()
    out_tif = None

    return 0

def get_axis_from_polygon4NE(polygon_ID):
    filename = '/home/phao/Watersmart_2020/polygons/NE_county.shp'
    sf = shapefile.Reader(filename)
    #fields = sf.fields[1:]
    #field_names = [field[0] for field in fields]
    for r in sf.shapeRecords():
        if r.record.COUNTYID == str(polygon_ID):
            polygon_points = r.shape.points

    clip_geojson = {
        'type': 'Polygon',
        'coordinates': [[[polygon_points[i][0], polygon_points[i][1]] for i in range(0, len(polygon_points) - 1)]]
    }
    return clip_geojson

def generate_geopdf(tiffname, pdfname):
    src_ds = gdal.Open(tiffname)
    driver = gdal.GetDriverByName("PDF")
    dst_ds = driver.CreateCopy(pdfname, src_ds ,1)