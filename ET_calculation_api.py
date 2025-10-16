import os
import glob
import json
import numpy as np
import pandas as pd
import imgD_process
import img_convert
import PDF_gen
import uuid
import re
import requests
import io
import csv
from geojson import Polygon

import flask
from settings import APP_PORT
from flask import app, request, jsonify, Response, make_response, send_file, send_from_directory

app = flask.Flask(__name__)
app.config["DEBUG"] = True

use_path = '/home/phao/Watersmart_2020/use/'
record_path = '/home/phao/Watersmart_2020/use/record/'
GFS_use_path = '/home/phao/Watersmart_2020/use/GFS/'
GFS_record_path = '/home/phao/Watersmart_2020/use/GFS/record/'

def save_to_file(file_name, contents):
    fh = open(file_name, 'wb')
    fh.write(contents)
    fh.close()

def layername2DOYH(layername):
    doys = re.search(r"\d", layername)
    doy_start = doys.start()
    hs = re.search('z.', layername)
    h_start = hs.start()
    doy = layername[doy_start:doy_start+8]
    h = layername[h_start-2:h_start]
    return doy + h

@app.route('/ET_calculation_home', methods=['GET'])
def home():
    content = "<h1>ET calculation API</h1><p>This site is a API for ET time series calculation.</p>" \
              "<p>There are two interfaces in this API: </p>" \
              "<p>(1) API for single pixel ET calculation, the URL of this interface is http://geobrain.csiss.gmu.edu/et/single_pixel_ET</p>" \
              "<p>&nbsp&nbsp&nbspThe construction of the input json:  </p>" \
              "<p>&nbsp&nbsp&nbsp[{\"Lon\": string, \"Lat\": string, \"Year\": string, \"DOY_start\": string, \"DOY_end\": string, \"DOY_planting\": string, \"CDL\": string}]</p>" \
              "<p>&nbsp&nbsp&nbspAn example of the input json: </p>" \
              "<p>&nbsp&nbsp&nbsprequest_body='[{\"longitude\":\"-98\",\"latitude\":\"40\",\"year\":\"2020\",\"day_start\":\"002\",\"day_end\":\"002\",\"day_planting\":\"002\",\"crop_type\":\"1\"}]'</p>" \
              "<p>&nbsp&nbsp&nbspFor the CDL input, '1 denotes corn, 5 denotes soybean and 0 denotes the other crops.</p>" \
              "<p>&nbsp&nbsp&nbsp *** </p>" \
              "<p>&nbsp&nbsp&nbspThe construction of the output json: </p>" \
              "<p>&nbsp&nbsp&nbsp[{\"DOY\": string, \"date\": string ,\"daily_ET(mm)\": string}]</p>" \
              "<p>&nbsp&nbsp&nbspAn example of the output json: </p>" \
              "<p>&nbsp&nbsp&nbsp[{\"DOY\":\"002\",\"date\":\"20200102\",\"daily_ET(mm)\":\"2.8300361241\"}] </p>" \
              "<p>&nbsp&nbsp&nbsp *** </p>" \
              "<p>&nbsp&nbsp&nbspA python example for using the single pixel ET calculation interface: </p>" \
              "<p>&nbsp&nbsp&nbspurl='http://geobrain.csiss.gmu.edu/et/single_pixel_ET' </p>" \
              "<p>&nbsp&nbsp&nbsprequest_body='[{\"longitude\":\"-98\",\"latitude\":\"40\",\"year\":\"2020\",\"day_start\":\"002\",\"day_end\":\"002\",\"day_planting\":\"002\",\"crop_type\":\"1\"}]' </p>" \
              "<p>&nbsp&nbsp&nbspresult0=requests.post(url=url, json=request_body) </p>" \
              "<p>&nbsp&nbsp&nbspET_json_single = result0.text </p>" \
              "<p>&nbsp&nbsp&nbsp *** </p>" \
              "<p>&nbsp&nbsp&nbsp *** </p>" \
              "<p>(2) API for multiple-pixel ET calculation, the URL of this interface is http://geobrain.csiss.gmu.edu/et/multiple_pixel_ET</p>" \
              "<p>&nbsp&nbsp&nbspThe construction of the input json:  </p>" \
              "<p>&nbsp&nbsp&nbsp[{\"longitude\":string, \"latitude\": string, \"year\": string, \"day_start\": string, \"day_end\": string, \"day_planting\": string, \"crop_type\": Int},{second pixel record}, … {last pixel record}] </p>" \
              "<p>&nbsp&nbsp&nbspAn example of the input json: </p>" \
              "<p>&nbsp&nbsp&nbsprequest_body = '[{\"longitude\":\"-98.0\",\"latitude\":\"40.0\",\"year\":\"2020\",\"day_start\":\"002\",\"day_end\":\"002\",\"day_planting\":\"002\",\"crop_type\":\"1\"},{\"longitude\":\"-98.5\",\"latitude\":\"40.5\",\"year\":\"2020\",\"day_start\":\"002\",\"day_end\":\"002\",\"day_planting\":\"002\",\"crop_type\":\"1\"},{\"longitude\":\"-99.0\",\"latitude\":\"41.0\",\"year\":\"2020\",\"day_start\":\"002\",\"day_end\":\"002\",\"day_planting\":\"002\",\"crop_type\":\"1\"}]'</p>" \
              "<p>&nbsp&nbsp&nbsp *** </p>" \
              "<p>&nbsp&nbsp&nbspThe construction of the output json:</p>" \
              "<p>&nbsp&nbsp&nbsp{\"DOY\": {\"0\": String, \"1\": string …}, \"date\": {\"0\": string, \"1\": string …}, \"daily_ET_P01\": {\"0\": string, \"0\": string…}, \"daily_ET_P02\": {\"0\": string, \"0\": string…}, …\"daily_ET_Pn\": {\"0\": string, \"0\": string…}} </p>" \
              "<p>&nbsp&nbsp&nbspAn example of the output json </p>" \
              "<p>&nbsp&nbsp&nbsp{\"DOY\":{\"0\":\"002\"},\"date\":{\"0\":\"20200102\"},\"daily_ET_P01\":{\"0\":\"2.8300361241\"},\"daily_ET_P02\":{\"0\":\"2.1780018739\"},\"daily_ET_P03\":{\"0\":\"0.0\"}} </p>" \
              "<p>&nbsp&nbsp&nbsp *** </p>" \
              "<p>&nbsp&nbsp&nbspA python example for using the multiple-pixel ET calculation interface: </p>" \
              "<p>&nbsp&nbsp&nbsp url = 'http://geobrain.csiss.gmu.edu/et/multiple_pixel_ET' </p>" \
              "<p>&nbsp&nbsp&nbsp request_body = '[{\"longitude\":\"-98.0\",\"latitude\":\"40.0\",\"year\":\"2020\",\"day_start\":\"002\",\"day_end\":\"002\",\"day_planting\":\"002\",\"crop_type\":\"1\"},{\"longitude\":\"-98.5\",\"latitude\":\"40.5\",\"year\":\"2020\",\"day_start\":\"002\",\"day_end\":\"002\",\"day_planting\":\"002\",\"crop_type\":\"1\"},{\"longitude\":\"-99.0\",\"latitude\":\"41.0\",\"year\":\"2020\",\"day_start\":\"002\",\"day_end\":\"002\",\"day_planting\":\"002\",\"crop_type\":\"1\"}]' </p>" \
              "<p>&nbsp&nbsp&nbsp result1 = requests.post(url=url, json=request_body) </p>" \
              "<p>&nbsp&nbsp&nbsp ET_json_multi = result1.text </p>" \
              "<p>&nbsp&nbsp&nbsp *** </p>" \
              "<p>This API is developed by GMU CSISS </p>"

    return content

# A route to return single pixel ET time series
@app.route('/profile_ET_clear', methods=['GET','POST'])
def get_single_pixel_ET_clear():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #dj = json.loads(data_json)
        #data = pd.json_normalize(dj)
        #convert json to dataframe
        lon = [float(data.longitude.values)]
        lat = [float(data.latitude.values)]
        starttime = str(data.starttime.values[0])
        endtime = str(data.endtime.values[0])
        planttime = str(data.planttime.values[0])
        cdl = int(data.crop_type.values[0])
        m = imgD_process.calculate_ET_clear_profile(use_path, record_path, lon[0], lat[0], starttime, endtime, planttime, cdl)

        if isinstance(m, pd.DataFrame):
            if m.empty:
                return 'no cloud-free time phase'
            else:
                return m.to_csv(index=False)
        elif m == -1:
            return 'start date and end date should be in the same year'
        elif m == -2:
            return 'start date is not included in the data set'
    except:
        return 'error occur'

# A route to return single pixel ET time series
@app.route('/profile_ET_clear0', methods=['GET','POST'])
def get_single_pixel_ET_clear0():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #dj = json.loads(data_json)
        #data = pd.json_normalize(dj)
        #convert json to dataframe
        lon = [float(data.longitude.values)]
        lat = [float(data.latitude.values)]
        starttime = str(data.starttime.values[0])
        endtime = str(data.endtime.values[0])
        planttime = str(data.planttime.values[0])
        cdl = int(data.crop_type.values[0])
        m = imgD_process.calculate_ET_clear_profile0(use_path, record_path, lon[0], lat[0], starttime, endtime, planttime, cdl)

        if isinstance(m, pd.DataFrame):
            if m.empty:
                return 'no cloud-free time phase'
            else:
                return m.to_csv(index=False)
        elif m == -1:
            return 'start date and end date should be in the same year'
        elif m == -2:
            return 'start date is not included in the data set'
    except:
        return 'error occur'

# daily statistics for ET clear.
@app.route('/polygon_histogram_statistics_MLET_clear_ANA', methods=['GET','POST'])
def get_polygon_histogram_statistics_MLET_clear_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        layer = data.layername.values[0]
        min_value = float(data.minValue.values[0])
        max_value = float(data.maxValue.values[0])
        step_num = int(data.step_num.values[0])
        crop_only = 'true'
        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }
        file_path = '/home/phao/Watersmart_2020/product/ET_clear/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #statistics
            m = imgD_process.img_statistics(statis_resample_file, min_value, max_value, step_num)
            pixel_num_list = list(map(int, m["pixels"].values))
            area_list = [i * 61.78 for i in pixel_num_list]
            m["arceage"] = area_list
            #remove the tif files in the temp folder
            tif_names = glob.glob(temp_path + str(x) + '*.tif')
            for file in tif_names:
                os.remove(file)
            return m.to_csv()
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/CountyID_histogram_statistics_MLET_clear_ANA', methods=['GET','POST'])
def CountyID_histogram_statistics_MLET_clear_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])
        layer = data.layername.values[0]
        min_value = float(data.minValue.values[0])
        max_value = float(data.maxValue.values[0])
        step_num = int(data.step_num.values[0])
        crop_only = 'true'
        #generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)
        file_path = '/home/phao/Watersmart_2020/product/ET_clear/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #statistics
            m = imgD_process.img_statistics(statis_resample_file, min_value, max_value, step_num)
            pixel_num_list = list(map(int, m["pixels"].values))
            area_list = [i * 61.78 for i in pixel_num_list]
            m["arceage"] = area_list
            #remove the tif files in the temp folder
            tif_names = glob.glob(temp_path + str(x) + '*.tif')
            for file in tif_names:
                os.remove(file)
            return m.to_csv()
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/polygon_download_MLET_clear_ANA', methods=['GET','POST'])
def polygon_download_MLET_clear_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        layer = data.layername.values[0]
        crop_only = 'true'
        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }
        file_path = '/home/phao/Watersmart_2020/product/ET_clear/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(statis_resample_file))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(statis_resample_file)
            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/CountyID_download_MLET_clear_ANA', methods=['GET','POST'])
def CountyID_download_MLET_clear_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])
        layer = data.layername.values[0]
        crop_only = 'true'
        # generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)
        file_path = '/home/phao/Watersmart_2020/product/ET_clear/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(statis_resample_file))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(statis_resample_file)
            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/polygon_PDF_MLET_clear_ANA', methods=['GET','POST'])
def polygon_PDF_MLET_clear_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        layer = data.layername.values[0]
        crop_only = 'true'
        #get the title name
        title_index = layer.find('.tif')
        title_str = 'ML_' + layer[:title_index]
        title_str = title_str.replace('PREP', 'PRCP')
        title_str = title_str.replace('clear', 'cloud_free')
        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }
        file_path = '/home/phao/Watersmart_2020/product/ET_clear/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        PDF_name = temp_path + str(x) + 'output.pdf'
        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #generate PDF
            if 'ET' in layer:
                PDF_gen.ET_daily_pdf(statis_resample_file, PDF_name, title_str)
            elif 'PREP' in layer:
                PDF_gen.PREP_daily_pdf(statis_resample_file, PDF_name, title_str)
            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(PDF_name))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(PDF_name)
            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

# daily HRLDAS ANA download.
@app.route('/CountyID_PDF_MLET_clear_ANA', methods=['GET','POST'])
def CountyID_PDF_MLET_clear_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])
        layer = data.layername.values[0]
        crop_only = 'true'
        # get the title name
        title_index = layer.find('.tif')
        title_str = 'ML_' + layer[:title_index]
        title_str = title_str.replace('PREP', 'PRCP')
        title_str = title_str.replace('clear', 'cloud_free')
        # generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)
        file_path = '/home/phao/Watersmart_2020/product/ET_clear/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        PDF_name = temp_path + str(x) + 'output.pdf'
        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            # generate PDF
            if 'ET' in layer:
                PDF_gen.ET_daily_pdf(statis_resample_file, PDF_name, title_str)
            elif 'PREP' in layer:
                PDF_gen.PREP_daily_pdf(statis_resample_file, PDF_name, title_str)
            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(PDF_name))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(PDF_name)
            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

# A route to return single pixel ET time series
@app.route('/profile_SM_clear', methods=['GET','POST'])
def get_single_pixel_SM_clear():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        lon = [float(data.longitude.values)]
        lat = [float(data.latitude.values)]
        starttime = str(data.starttime.values[0])
        endtime = str(data.endtime.values[0])
        planttime = str(data.planttime.values[0])
        cdl = int(data.crop_type.values[0])
        m = imgD_process.calculate_SM_clear_profile(use_path, record_path, lon[0], lat[0], starttime, endtime, planttime, cdl)

        if isinstance(m, pd.DataFrame):
            return m.to_csv(index=False)
        elif m == -1:
            return 'start date and end date should be in the same year'
        elif m == -2:
            return 'start date is not included in the data set'
    except:
        return 'error occur'

# A route to return single pixel ET time series
@app.route('/profile_SM_clear0', methods=['GET','POST'])
def get_single_pixel_SM_clear0():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        lon = [float(data.longitude.values)]
        lat = [float(data.latitude.values)]
        starttime = str(data.starttime.values[0])
        endtime = str(data.endtime.values[0])
        planttime = str(data.planttime.values[0])
        cdl = int(data.crop_type.values[0])
        m = imgD_process.calculate_SM_clear_profile0(use_path, record_path, lon[0], lat[0], starttime, endtime, planttime, cdl)

        if isinstance(m, pd.DataFrame):
            return m.to_csv(index=False)
        elif m == -1:
            return 'start date and end date should be in the same year'
        elif m == -2:
            return 'start date is not included in the data set'
    except:
        return 'error occur'

# daily statistics for SM clear.
@app.route('/polygon_histogram_statistics_MLSM_clear_ANA', methods=['GET','POST'])
def polygon_histogram_statistics_MLSM_clear_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        layer = data.layername.values[0]
        min_value = float(data.minValue.values[0])
        max_value = float(data.maxValue.values[0])
        step_num = int(data.step_num.values[0])
        crop_only = 'true'
        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }
        file_path = '/home/phao/Watersmart_2020/product/SM_clear/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #statistics
            m = imgD_process.img_statistics(statis_resample_file, min_value, max_value, step_num)
            pixel_num_list = list(map(int, m["pixels"].values))
            area_list = [i * 61.78 for i in pixel_num_list]
            m["arceage"] = area_list
            #remove the tif files in the temp folder
            tif_names = glob.glob(temp_path + str(x) + '*.tif')
            for file in tif_names:
                os.remove(file)
            return m.to_csv()
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/CountyID_histogram_statistics_MLSM_clear_ANA', methods=['GET','POST'])
def CountyID_histogram_statistics_MLSM_clear_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])
        layer = data.layername.values[0]
        min_value = float(data.minValue.values[0])
        max_value = float(data.maxValue.values[0])
        step_num = int(data.step_num.values[0])
        crop_only = 'true'
        #generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)
        file_path = '/home/phao/Watersmart_2020/product/SM_clear/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #statistics
            m = imgD_process.img_statistics(statis_resample_file, min_value, max_value, step_num)
            pixel_num_list = list(map(int, m["pixels"].values))
            area_list = [i * 61.78 for i in pixel_num_list]
            m["arceage"] = area_list
            #remove the tif files in the temp folder
            tif_names = glob.glob(temp_path + str(x) + '*.tif')
            for file in tif_names:
                os.remove(file)
            return m.to_csv()
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/polygon_download_MLSM_clear_ANA', methods=['GET','POST'])
def polygon_download_MLSM_clear_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        layer = data.layername.values[0]
        crop_only = 'true'
        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }
        file_path = '/home/phao/Watersmart_2020/product/SM_clear/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(statis_resample_file))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(statis_resample_file)
            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/CountyID_download_MLSM_clear_ANA', methods=['GET','POST'])
def CountyID_download_MLSM_clear_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])
        layer = data.layername.values[0]
        crop_only = 'true'
        # generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)
        file_path = '/home/phao/Watersmart_2020/product/SM_clear/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(statis_resample_file))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(statis_resample_file)
            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/polygon_PDF_MLSM_clear_ANA', methods=['GET','POST'])
def polygon_PDF_MLSM_clear_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        layer = data.layername.values[0]
        crop_only = 'true'
        #get the title name
        title_index = layer.find('.tif')
        title_str = 'ML_' + layer[:title_index]
        title_str = title_str.replace('PREP', 'PRCP')
        title_str = title_str.replace('clear', 'cloud_free')
        if 'SM1' in layer:
            title_str = title_str.replace('SM1', 'Soil_Moisture(0~10cm)')
        elif 'SM2' in layer:
            title_str = title_str.replace('SM2', 'Soil_Moisture(10~50cm)')
        elif 'SM3' in layer:
            title_str = title_str.replace('SM3', 'Soil_Moisture(50~100cm)')
        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }
        file_path = '/home/phao/Watersmart_2020/product/SM_clear/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        PDF_name = temp_path + str(x) + 'output.pdf'
        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #generate PDF
            if 'ET' in layer:
                PDF_gen.ET_daily_pdf(statis_resample_file, PDF_name, title_str)
            elif 'SM' in layer:
                PDF_gen.SM_hourly_pdf(statis_resample_file, PDF_name, title_str)
            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(PDF_name))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(PDF_name)
            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

# daily HRLDAS ANA download.
@app.route('/CountyID_PDF_MLSM_clear_ANA', methods=['GET','POST'])
def CountyID_PDF_MLSM_clear_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])
        layer = data.layername.values[0]
        crop_only = 'true'
        # get the title name
        title_index = layer.find('.tif')
        title_str = 'ML_' + layer[:title_index]
        title_str = title_str.replace('PREP', 'PRCP')
        title_str = title_str.replace('clear', 'cloud_free')
        if 'SM1' in layer:
            title_str = title_str.replace('SM1', 'Soil_Moisture(0~10cm)')
        elif 'SM2' in layer:
            title_str = title_str.replace('SM2', 'Soil_Moisture(10~50cm)')
        elif 'SM3' in layer:
            title_str = title_str.replace('SM3', 'Soil_Moisture(50~100cm)')
        # generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)
        file_path = '/home/phao/Watersmart_2020/product/SM_clear/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        PDF_name = temp_path + str(x) + 'output.pdf'
        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            # generate PDF
            if 'ET' in layer:
                PDF_gen.ET_daily_pdf(statis_resample_file, PDF_name, title_str)
            elif 'SM' in layer:
                PDF_gen.SM_hourly_pdf(statis_resample_file, PDF_name, title_str)
            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(PDF_name))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(PDF_name)
            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

# A route to return single pixel ET time series NRT
@app.route('/profile_ET_cloud', methods=['GET','POST'])
def get_single_pixel_ET_cloud():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #dj = json.loads(data_json)
        #data = pd.json_normalize(dj)
        #convert json to dataframe
        lon = [float(data.longitude.values)]
        lat = [float(data.latitude.values)]
        starttime = str(data.starttime.values[0])
        endtime = str(data.endtime.values[0])
        planttime = str(data.planttime.values[0])
        cdl = int(data.crop_type.values[0])
        m = imgD_process.calculate_ET_cloud_profile(use_path, record_path, lon[0], lat[0], starttime, endtime, planttime, cdl)

        if isinstance(m, pd.DataFrame):
            return m.to_csv(index=False)
        elif m == -1:
            return 'start date and end date should be in the same year'
        elif m == -2:
            return 'start date is not included in the data set'
    except:
        return 'error occur'

# daily statistics for ET clear.
@app.route('/polygon_histogram_statistics_MLET_cloud_ANA', methods=['GET','POST'])
def polygon_histogram_statistics_MLET_cloud_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        layer = data.layername.values[0]
        min_value = float(data.minValue.values[0])
        max_value = float(data.maxValue.values[0])
        step_num = int(data.step_num.values[0])
        crop_only = 'true'
        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }
        file_path = '/home/phao/Watersmart_2020/product/ET_cloud/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #statistics
            m = imgD_process.img_statistics(statis_resample_file, min_value, max_value, step_num)
            pixel_num_list = list(map(int, m["pixels"].values))
            area_list = [i * 61.78 for i in pixel_num_list]
            m["arceage"] = area_list
            #remove the tif files in the temp folder
            tif_names = glob.glob(temp_path + str(x) + '*.tif')
            for file in tif_names:
                os.remove(file)
            return m.to_csv()
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/CountyID_histogram_statistics_MLET_cloud_ANA', methods=['GET','POST'])
def CountyID_histogram_statistics_MLET_cloud_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])
        layer = data.layername.values[0]
        min_value = float(data.minValue.values[0])
        max_value = float(data.maxValue.values[0])
        step_num = int(data.step_num.values[0])
        crop_only = 'true'
        #generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)
        file_path = '/home/phao/Watersmart_2020/product/ET_cloud/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #statistics
            m = imgD_process.img_statistics(statis_resample_file, min_value, max_value, step_num)
            pixel_num_list = list(map(int, m["pixels"].values))
            area_list = [i * 61.78 for i in pixel_num_list]
            m["arceage"] = area_list
            #remove the tif files in the temp folder
            tif_names = glob.glob(temp_path + str(x) + '*.tif')
            for file in tif_names:
                os.remove(file)
            return m.to_csv()
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/polygon_download_MLET_cloud_ANA', methods=['GET','POST'])
def polygon_download_MLET_cloud_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        layer = data.layername.values[0]
        crop_only = 'true'
        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }
        file_path = '/home/phao/Watersmart_2020/product/ET_cloud/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(statis_resample_file))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(statis_resample_file)
            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/CountyID_download_MLET_cloud_ANA', methods=['GET','POST'])
def CountyID_download_MLET_cloud_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])
        layer = data.layername.values[0]
        crop_only = 'true'
        # generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)
        file_path = '/home/phao/Watersmart_2020/product/ET_cloud/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(statis_resample_file))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(statis_resample_file)
            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/polygon_PDF_MLET_cloud_ANA', methods=['GET','POST'])
def polygon_PDF_MLET_cloud_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        layer = data.layername.values[0]
        crop_only = 'true'
        #get the title name
        title_index = layer.find('.tif')
        title_str = 'ML_' + layer[:title_index]
        title_str = title_str.replace('PREP', 'PRCP')
        title_str = title_str.replace('_cloud_', '_')
        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }
        file_path = '/home/phao/Watersmart_2020/product/ET_cloud/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        PDF_name = temp_path + str(x) + 'output.pdf'
        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #generate PDF
            if 'ET' in layer:
                PDF_gen.ET_daily_pdf(statis_resample_file, PDF_name, title_str)
            elif 'PREP' in layer:
                PDF_gen.PREP_daily_pdf(statis_resample_file, PDF_name, title_str)
            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(PDF_name))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(PDF_name)
            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

# daily HRLDAS ANA download.
@app.route('/CountyID_PDF_MLET_cloud_ANA', methods=['GET','POST'])
def CountyID_PDF_MLET_cloud_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])
        layer = data.layername.values[0]
        crop_only = 'true'
        # get the title name
        title_index = layer.find('.tif')
        title_str = 'ML_' + layer[:title_index]
        title_str = title_str.replace('PREP', 'PRCP')
        title_str = title_str.replace('_cloud_', '_')
        # generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)
        file_path = '/home/phao/Watersmart_2020/product/ET_cloud/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        PDF_name = temp_path + str(x) + 'output.pdf'
        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            # generate PDF
            if 'ET' in layer:
                PDF_gen.ET_daily_pdf(statis_resample_file, PDF_name, title_str)
            elif 'PREP' in layer:
                PDF_gen.PREP_daily_pdf(statis_resample_file, PDF_name, title_str)
            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(PDF_name))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(PDF_name)
            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

# A route to return single pixel ET time series
@app.route('/profile_SM_cloud', methods=['GET','POST'])
def get_single_pixel_SM_cloud():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        lon = [float(data.longitude.values)]
        lat = [float(data.latitude.values)]
        starttime = str(data.starttime.values[0])
        endtime = str(data.endtime.values[0])
        planttime = str(data.planttime.values[0])
        cdl = int(data.crop_type.values[0])
        m = imgD_process.calculate_SM_cloud_profile(use_path, record_path, lon[0], lat[0], starttime, endtime, planttime, cdl)

        if isinstance(m, pd.DataFrame):
            return m.to_csv(index=False)
        elif m == -1:
            return 'start date and end date should be in the same year'
        elif m == -2:
            return 'start date is not included in the data set'
    except:
        return 'error occur'

# daily statistics for SM clear.
@app.route('/polygon_histogram_statistics_MLSM_cloud_ANA', methods=['GET','POST'])
def polygon_histogram_statistics_MLSM_cloud_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        layer = data.layername.values[0]
        min_value = float(data.minValue.values[0])
        max_value = float(data.maxValue.values[0])
        step_num = int(data.step_num.values[0])
        crop_only = 'true'
        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }
        file_path = '/home/phao/Watersmart_2020/product/SM_cloud/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #statistics
            m = imgD_process.img_statistics(statis_resample_file, min_value, max_value, step_num)
            pixel_num_list = list(map(int, m["pixels"].values))
            area_list = [i * 61.78 for i in pixel_num_list]
            m["arceage"] = area_list
            #remove the tif files in the temp folder
            tif_names = glob.glob(temp_path + str(x) + '*.tif')
            for file in tif_names:
                os.remove(file)
            return m.to_csv()
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/CountyID_histogram_statistics_MLSM_cloud_ANA', methods=['GET','POST'])
def CountyID_histogram_statistics_MLSM_cloud_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])
        layer = data.layername.values[0]
        min_value = float(data.minValue.values[0])
        max_value = float(data.maxValue.values[0])
        step_num = int(data.step_num.values[0])
        crop_only = 'true'
        #generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)
        file_path = '/home/phao/Watersmart_2020/product/SM_cloud/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #statistics
            m = imgD_process.img_statistics(statis_resample_file, min_value, max_value, step_num)
            pixel_num_list = list(map(int, m["pixels"].values))
            area_list = [i * 61.78 for i in pixel_num_list]
            m["arceage"] = area_list
            #remove the tif files in the temp folder
            tif_names = glob.glob(temp_path + str(x) + '*.tif')
            for file in tif_names:
                os.remove(file)
            return m.to_csv()
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/polygon_download_MLSM_cloud_ANA', methods=['GET','POST'])
def polygon_download_MLSM_cloud_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        layer = data.layername.values[0]
        crop_only = 'true'
        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }
        file_path = '/home/phao/Watersmart_2020/product/SM_cloud/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(statis_resample_file))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(statis_resample_file)
            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/CountyID_download_MLSM_cloud_ANA', methods=['GET','POST'])
def CountyID_download_MLSM_cloud_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])
        layer = data.layername.values[0]
        crop_only = 'true'
        # generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)
        file_path = '/home/phao/Watersmart_2020/product/SM_cloud/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(statis_resample_file))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(statis_resample_file)
            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/polygon_PDF_MLSM_cloud_ANA', methods=['GET','POST'])
def polygon_PDF_MLSM_cloud_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        layer = data.layername.values[0]
        crop_only = 'true'
        #get the title name
        title_index = layer.find('.tif')
        title_str = 'ML_' + layer[:title_index]
        title_str = title_str.replace('PREP', 'PRCP')
        title_str = title_str.replace('_cloud_', '_')
        if 'SM1' in layer:
            title_str = title_str.replace('SM1', 'Soil_Moisture(0~10cm)')
        elif 'SM2' in layer:
            title_str = title_str.replace('SM2', 'Soil_Moisture(10~50cm)')
        elif 'SM3' in layer:
            title_str = title_str.replace('SM3', 'Soil_Moisture(50~100cm)')
        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }
        file_path = '/home/phao/Watersmart_2020/product/SM_cloud/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        PDF_name = temp_path + str(x) + 'output.pdf'
        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #generate PDF
            if 'ET' in layer:
                PDF_gen.ET_daily_pdf(statis_resample_file, PDF_name, title_str)
            elif 'SM' in layer:
                PDF_gen.SM_hourly_pdf(statis_resample_file, PDF_name, title_str)
            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(PDF_name))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(PDF_name)
            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

# daily HRLDAS ANA download.
@app.route('/CountyID_PDF_MLSM_cloud_ANA', methods=['GET','POST'])
def CountyID_PDF_MLSM_cloud_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])
        layer = data.layername.values[0]
        crop_only = 'true'
        # get the title name
        title_index = layer.find('.tif')
        title_str = 'ML_' + layer[:title_index]
        title_str = title_str.replace('PREP', 'PRCP')
        title_str = title_str.replace('_cloud_', '_')
        if 'SM1' in layer:
            title_str = title_str.replace('SM1', 'Soil_Moisture(0~10cm)')
        elif 'SM2' in layer:
            title_str = title_str.replace('SM2', 'Soil_Moisture(10~50cm)')
        elif 'SM3' in layer:
            title_str = title_str.replace('SM3', 'Soil_Moisture(50~100cm)')
        # generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)
        file_path = '/home/phao/Watersmart_2020/product/SM_cloud/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        PDF_name = temp_path + str(x) + 'output.pdf'
        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            # generate PDF
            if 'ET' in layer:
                PDF_gen.ET_daily_pdf(statis_resample_file, PDF_name, title_str)
            elif 'SM' in layer:
                PDF_gen.SM_hourly_pdf(statis_resample_file, PDF_name, title_str)
            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(PDF_name))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(PDF_name)
            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

# A route to return single pixel ET time series NRT
@app.route('/profile_ET_fcst', methods=['GET','POST'])
def get_single_pixel_ET_fcst():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        lon = [float(data.longitude.values)]
        lat = [float(data.latitude.values)]
        starttime = str(data.starttime.values[0])
        endtime = str(data.endtime.values[0])
        planttime = str(data.planttime.values[0])
        cdl = int(data.crop_type.values[0])
        m = imgD_process.calculate_ET_GFS_profile(GFS_use_path, GFS_record_path, record_path, lon[0], lat[0], starttime, endtime, planttime, cdl)

        if isinstance(m, pd.DataFrame):
            return m.to_csv(index=False)
        elif m == -1:
            return 'start date and end date should be in the same year'
        elif m == -2:
            return 'start date is not included in the data set'
    except:
        return 'error occur'

# daily statistics for ET clear.
@app.route('/polygon_histogram_statistics_MLET_FCST', methods=['GET','POST'])
def polygon_histogram_statistics_MLET_FCST():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        layer = data.layername.values[0]
        min_value = float(data.minValue.values[0])
        max_value = float(data.maxValue.values[0])
        step_num = int(data.step_num.values[0])
        crop_only = 'true'
        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }
        file_path = '/home/phao/Watersmart_2020/product/ET_forecast/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #statistics
            m = imgD_process.img_statistics(statis_resample_file, min_value, max_value, step_num)
            pixel_num_list = list(map(int, m["pixels"].values))
            area_list = [i * 61.78 for i in pixel_num_list]
            m["arceage"] = area_list
            #remove the tif files in the temp folder
            tif_names = glob.glob(temp_path + str(x) + '*.tif')
            for file in tif_names:
                os.remove(file)
            return m.to_csv()
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/CountyID_histogram_statistics_MLET_FCST', methods=['GET','POST'])
def CountyID_histogram_statistics_MLET_FCST():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])
        layer = data.layername.values[0]
        min_value = float(data.minValue.values[0])
        max_value = float(data.maxValue.values[0])
        step_num = int(data.step_num.values[0])
        crop_only = 'true'
        #generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)
        file_path = '/home/phao/Watersmart_2020/product/ET_forecast/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #statistics
            m = imgD_process.img_statistics(statis_resample_file, min_value, max_value, step_num)
            pixel_num_list = list(map(int, m["pixels"].values))
            area_list = [i * 61.78 for i in pixel_num_list]
            m["arceage"] = area_list
            #remove the tif files in the temp folder
            tif_names = glob.glob(temp_path + str(x) + '*.tif')
            for file in tif_names:
                os.remove(file)
            return m.to_csv()
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/polygon_download_MLET_FCST', methods=['GET','POST'])
def polygon_download_MLET_FCST():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        layer = data.layername.values[0]
        crop_only = 'true'
        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }
        file_path = '/home/phao/Watersmart_2020/product/ET_forecast/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(statis_resample_file))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(statis_resample_file)
            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/CountyID_download_MLET_FCST', methods=['GET','POST'])
def CountyID_download_MLET_FCST():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])
        layer = data.layername.values[0]
        crop_only = 'true'
        # generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)
        file_path = '/home/phao/Watersmart_2020/product/ET_forecast/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(statis_resample_file))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(statis_resample_file)
            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/polygon_PDF_MLET_FCST', methods=['GET','POST'])
def polygon_PDF_MLET_FCST():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        layer = data.layername.values[0]
        crop_only = 'true'
        #get the title name
        title_index = layer.find('.tif')
        title_str = 'ML_' + layer[:title_index]
        title_str = title_str.replace('PREP', 'PRCP')
        #title_str = title_str.replace('_cloud_', '_')
        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }
        file_path = '/home/phao/Watersmart_2020/product/ET_forecast/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        PDF_name = temp_path + str(x) + 'output.pdf'
        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #generate PDF
            if 'ET' in layer:
                PDF_gen.ET_daily_pdf(statis_resample_file, PDF_name, title_str)
            elif 'PREP' in layer:
                PDF_gen.PREP_daily_pdf(statis_resample_file, PDF_name, title_str)
            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(PDF_name))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(PDF_name)
            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

# daily HRLDAS ANA download.
@app.route('/CountyID_PDF_MLET_FCST', methods=['GET','POST'])
def CountyID_PDF_MLET_FCST():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])
        layer = data.layername.values[0]
        crop_only = 'true'
        # get the title name
        title_index = layer.find('.tif')
        title_str = 'ML_' + layer[:title_index]
        title_str = title_str.replace('PREP', 'PRCP')
        #title_str = title_str.replace('_cloud_', '_')
        # generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)
        file_path = '/home/phao/Watersmart_2020/product/ET_forecast/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        PDF_name = temp_path + str(x) + 'output.pdf'
        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            # generate PDF
            if 'ET' in layer:
                PDF_gen.ET_daily_pdf(statis_resample_file, PDF_name, title_str)
            elif 'PREP' in layer:
                PDF_gen.PREP_daily_pdf(statis_resample_file, PDF_name, title_str)
            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(PDF_name))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(PDF_name)
            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

# A route to return single pixel ET time series
@app.route('/profile_SM_fcst', methods=['GET','POST'])
def get_single_pixel_SM_fcst():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        lon = [float(data.longitude.values)]
        lat = [float(data.latitude.values)]
        starttime = str(data.starttime.values[0])
        endtime = str(data.endtime.values[0])
        planttime = str(data.planttime.values[0])
        cdl = int(data.crop_type.values[0])
        m = imgD_process.calculate_SM_GFS_profile(GFS_use_path, GFS_record_path, record_path, lon[0], lat[0], starttime, endtime, planttime, cdl)

        if isinstance(m, pd.DataFrame):
            return m.to_csv(index=False)
        elif m == -1:
            return 'start date and end date should be in the same year'
        elif m == -2:
            return 'start date is not included in the data set'
    except:
        return 'error occur'

# daily statistics for SM clear.
@app.route('/polygon_histogram_statistics_MLSM_FCST', methods=['GET','POST'])
def polygon_histogram_statistics_MLSM_FCST():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        layer = data.layername.values[0]
        min_value = float(data.minValue.values[0])
        max_value = float(data.maxValue.values[0])
        step_num = int(data.step_num.values[0])
        crop_only = 'true'
        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }
        file_path = '/home/phao/Watersmart_2020/product/SM_forecast/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #statistics
            m = imgD_process.img_statistics(statis_resample_file, min_value, max_value, step_num)
            pixel_num_list = list(map(int, m["pixels"].values))
            area_list = [i * 61.78 for i in pixel_num_list]
            m["arceage"] = area_list
            #remove the tif files in the temp folder
            tif_names = glob.glob(temp_path + str(x) + '*.tif')
            for file in tif_names:
                os.remove(file)
            return m.to_csv()
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/CountyID_histogram_statistics_MLSM_FCST', methods=['GET','POST'])
def CountyID_histogram_statistics_MLSM_FCST():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])
        layer = data.layername.values[0]
        min_value = float(data.minValue.values[0])
        max_value = float(data.maxValue.values[0])
        step_num = int(data.step_num.values[0])
        crop_only = 'true'
        #generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)
        file_path = '/home/phao/Watersmart_2020/product/SM_forecast/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #statistics
            m = imgD_process.img_statistics(statis_resample_file, min_value, max_value, step_num)
            pixel_num_list = list(map(int, m["pixels"].values))
            area_list = [i * 61.78 for i in pixel_num_list]
            m["arceage"] = area_list
            #remove the tif files in the temp folder
            tif_names = glob.glob(temp_path + str(x) + '*.tif')
            for file in tif_names:
                os.remove(file)
            return m.to_csv()
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/polygon_download_MLSM_FCST', methods=['GET','POST'])
def polygon_download_MLSM_FCST():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        layer = data.layername.values[0]
        crop_only = 'true'
        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }
        file_path = '/home/phao/Watersmart_2020/product/SM_forecast/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(statis_resample_file))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(statis_resample_file)
            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/CountyID_download_MLSM_FCST', methods=['GET','POST'])
def CountyID_download_MLSM_FCST():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])
        layer = data.layername.values[0]
        crop_only = 'true'
        # generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)
        file_path = '/home/phao/Watersmart_2020/product/SM_forecast/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(statis_resample_file))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(statis_resample_file)
            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/polygon_PDF_MLSM_FCST', methods=['GET','POST'])
def polygon_PDF_MLSM_FCST():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        layer = data.layername.values[0]
        crop_only = 'true'
        #get the title name
        title_index = layer.find('.tif')
        title_str = 'ML_' + layer[:title_index]
        title_str = title_str.replace('PREP', 'PRCP')
        #title_str = title_str.replace('_cloud_', '_')
        if 'SM1' in layer:
            title_str = title_str.replace('SM1', 'Soil_Moisture(0~10cm)')
        elif 'SM2' in layer:
            title_str = title_str.replace('SM2', 'Soil_Moisture(10~50cm)')
        elif 'SM3' in layer:
            title_str = title_str.replace('SM3', 'Soil_Moisture(50~100cm)')
        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }
        file_path = '/home/phao/Watersmart_2020/product/SM_forecast/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        PDF_name = temp_path + str(x) + 'output.pdf'
        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #generate PDF
            if 'ET' in layer:
                PDF_gen.ET_daily_pdf(statis_resample_file, PDF_name, title_str)
            elif 'SM' in layer:
                PDF_gen.SM_hourly_pdf(statis_resample_file, PDF_name, title_str)
            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(PDF_name))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(PDF_name)
            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

# daily HRLDAS ANA download.
@app.route('/CountyID_PDF_MLSM_FCST', methods=['GET','POST'])
def CountyID_PDF_MLSM_FCST():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])
        layer = data.layername.values[0]
        crop_only = 'true'
        # get the title name
        title_index = layer.find('.tif')
        title_str = 'ML_' + layer[:title_index]
        title_str = title_str.replace('PREP', 'PRCP')
        #title_str = title_str.replace('_cloud_', '_')
        if 'SM1' in layer:
            title_str = title_str.replace('SM1', 'Soil_Moisture(0~10cm)')
        elif 'SM2' in layer:
            title_str = title_str.replace('SM2', 'Soil_Moisture(10~50cm)')
        elif 'SM3' in layer:
            title_str = title_str.replace('SM3', 'Soil_Moisture(50~100cm)')
        # generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)
        file_path = '/home/phao/Watersmart_2020/product/SM_forecast/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        PDF_name = temp_path + str(x) + 'output.pdf'
        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            # generate PDF
            if 'ET' in layer:
                PDF_gen.ET_daily_pdf(statis_resample_file, PDF_name, title_str)
            elif 'SM' in layer:
                PDF_gen.SM_hourly_pdf(statis_resample_file, PDF_name, title_str)
            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(PDF_name))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(PDF_name)
            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

# A route to return single pixel ET time series NRT
@app.route('/profile_ET_PRE_clear', methods=['GET','POST'])
def get_single_pixel_ET_PRE():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #dj = json.loads(data_json)
        #data = pd.json_normalize(dj)
        #convert json to dataframe
        print(data)
        lon = [float(data.longitude.values)]
        lat = [float(data.latitude.values)]
        year = str(data.year.values[0])
        doy = str(data.day.values[0]).zfill(3)
        doy_planting = str(data.day_planting.values[0]).zfill(3)
        cdl = int(data.crop_type.values[0])
        m = imgD_process.calculate_ET_pixel_fill_PRE(use_path, lon, lat, year, doy, doy_planting, cdl)
        #print(m)
        #return Response(m.to_json(orient="records"), mimetype='application/json')
        #x = Response(m.to_json(orient="records"), mimetype='application/json')
        jdata = m.to_json(orient="records", force_ascii=False)
        #js = jsonify(jdata)
        print(jdata)
        return jdata
    except:
        return 'error occur'

# daily statistics.
@app.route('/polygon_histogram_statistics_Daily_HRLDAS_ANA', methods=['GET','POST'])
def get_polygon_statistics_Daily_HRLDAS_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        layer = data.layername.values[0]
        min_value = float(data.minValue.values[0])
        max_value = float(data.maxValue.values[0])
        step_num = int(data.step_num.values[0])
        crop_only = data.crop_only.values[0]

        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }

        file_path = '/home/hzhao/data/output/MCET/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'

        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)

            #statistics
            m = imgD_process.img_statistics(statis_resample_file, min_value, max_value, step_num)
            pixel_num_list = list(map(int, m["pixels"].values))
            area_list = [i * 61.78 for i in pixel_num_list]
            m["arceage"] = area_list
            #remove the tif files in the temp folder
            tif_names = glob.glob(temp_path + str(x) + '*.tif')
            for file in tif_names:
                os.remove(file)
            return m.to_csv()
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/CountyID_histogram_statistics_Daily_HRLDAS_ANA', methods=['GET','POST'])
def get_CountyID_statistics_Daily_HRLDAS_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])
        layer = data.layername.values[0]
        min_value = float(data.minValue.values[0])
        max_value = float(data.maxValue.values[0])
        step_num = int(data.step_num.values[0])
        crop_only = data.crop_only.values[0]

        #generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)

        file_path = '/home/hzhao/data/output/MCET/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'

        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)

            #statistics
            m = imgD_process.img_statistics(statis_resample_file, min_value, max_value, step_num)
            pixel_num_list = list(map(int, m["pixels"].values))
            area_list = [i * 61.78 for i in pixel_num_list]
            m["arceage"] = area_list
            #remove the tif files in the temp folder
            tif_names = glob.glob(temp_path + str(x) + '*.tif')
            for file in tif_names:
                os.remove(file)
            return m.to_csv()
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/polygon_download_HRLDAS_ANA_Daily', methods=['GET','POST'])
def download_polygon_HRLDAS_ANA_Daily():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        layer = data.layername.values[0]
        crop_only = data.crop_only.values[0]

        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }

        file_path = '/home/hzhao/data/output/MCET/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'

        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)

            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(statis_resample_file))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(statis_resample_file)

            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

# daily HRLDAS ANA download.
@app.route('/CountyID_download_HRLDAS_ANA_Daily', methods=['GET','POST'])
def download_CountyID_HRLDAS_ANA_Daily():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])
        layer = data.layername.values[0]
        crop_only = data.crop_only.values[0]

        # generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)

        file_path = '/home/hzhao/data/output/MCET/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'

        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)

            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(statis_resample_file))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(statis_resample_file)

            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/polygon_PDF_HRLDAS_ANA_Daily', methods=['GET','POST'])
def PDF_polygon_HRLDAS_ANA_Daily():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        layer = data.layername.values[0]
        crop_only = data.crop_only.values[0]
        #get the title name
        title_index = layer.find('.tif')
        title_str = layer[:title_index]
        title_str = title_str.replace('PREP', 'PRCP')
        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }

        file_path = '/home/hzhao/data/output/MCET/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        PDF_name = temp_path + str(x) + 'output.pdf'

        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #generate PDF
            if 'ET' in layer:
                PDF_gen.ET_daily_pdf(statis_resample_file, PDF_name, title_str)
            elif 'PREP' in layer:
                PDF_gen.PREP_daily_pdf(statis_resample_file, PDF_name, title_str)
            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(PDF_name))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(PDF_name)

            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

# daily HRLDAS ANA download.
@app.route('/CountyID_PDF_HRLDAS_ANA_Daily', methods=['GET','POST'])
def PDF_CountyID_HRLDAS_ANA_Daily():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])
        layer = data.layername.values[0]
        crop_only = data.crop_only.values[0]
        # get the title name
        title_index = layer.find('.tif')
        title_str = layer[:title_index]
        title_str = title_str.replace('PREP', 'PRCP')
        # generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)

        file_path = '/home/hzhao/data/output/MCET/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        PDF_name = temp_path + str(x) + 'output.pdf'

        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            # generate PDF
            if 'ET' in layer:
                PDF_gen.ET_daily_pdf(statis_resample_file, PDF_name, title_str)
            elif 'PREP' in layer:
                PDF_gen.PREP_daily_pdf(statis_resample_file, PDF_name, title_str)
            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(PDF_name))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(PDF_name)

            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

# daily profile.
@app.route('/profile_Daily_HRLDAS_ANA', methods=['GET','POST'])
def get_profile_Daily_HRLDAS_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        start_time = str(data.starttime.values[0])
        end_time = str(data.endtime.values[0])
        para_name = data.paraname.values[0]
        pixel_number = len(lons)

        file_path = '/home/hzhao/data/output/MCET/'
        #temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        #cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_files = glob.glob(file_path + '*' + para_name + '*.tif')
        ori_files.sort()
        file_start = file_path + 'Daily_' + para_name + '_' + start_time + '.tif'
        file_end = file_path + 'Daily_' + para_name + '_' + end_time + '.tif'
        if file_start not in ori_files:
            file_start = ori_files[0]
        if file_end not in ori_files:
            file_end = ori_files[-1]
        start_index = ori_files.index(file_start)
        end_index = ori_files.index(file_end)

        #array to record the output data
        data_read = []
        #list to record the time
        time_list = []
        cycle_count = 0

        for i in range (start_index, end_index + 1):
            #get the time from filename and add the time to time list
            temp_file = ori_files[i]
            name_index = temp_file.index('.tif')
            temp_time = temp_file[name_index-8:name_index]
            time_list.append(temp_time)
            #read the data and add data to data_read array
            temp_value = imgD_process.get_pixel_value_tif(lons, lats, temp_file)
            data_read = np.r_[data_read,temp_value]

            cycle_count = cycle_count + 1

        #convert the array as 2D array
        data_read = data_read.reshape(cycle_count, pixel_number)
        #generate df based on time
        time_x = {'time': time_list}
        df = pd.DataFrame(time_x)

        #add puxel values to the df
        for pixel_index in range(0,pixel_number):
            tmp_pixel_str = 'pixel_' + str(pixel_index + 1)
            df[tmp_pixel_str] = data_read[:,pixel_index]

        return df.to_csv(index = False)
    except:
        return 'error occur'

# daily statistics.
@app.route('/polygon_histogram_statistics_Daily_HRLDAS_FORE', methods=['GET','POST'])
def get_polygon_statistics_Daily_HRLDAS_FORE():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        folder = data.foldername.values[0]
        layer = data.layername.values[0]
        min_value = float(data.minValue.values[0])
        max_value = float(data.maxValue.values[0])
        step_num = int(data.step_num.values[0])
        crop_only = data.crop_only.values[0]

        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }

        file_path = '/home/hzhao/data/output/MCET/' + str(folder) + '/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'

        if os.path.exists(ori_file):
            #clip the image
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)

            #statistics
            m = imgD_process.img_statistics(statis_resample_file, min_value, max_value, step_num)
            pixel_num_list = list(map(int, m["pixels"].values))
            area_list = [i * 61.78 for i in pixel_num_list]
            m["arceage"] = area_list
            #remove the tif files in the temp folder
            tif_names = glob.glob(temp_path + str(x) + '*.tif')
            for file in tif_names:
                os.remove(file)
            return m.to_csv()
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/CountyID_histogram_statistics_Daily_HRLDAS_FORE', methods=['GET','POST'])
def get_CountyID_statistics_Daily_HRLDAS_FORE():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])
        folder = data.foldername.values[0]
        layer = data.layername.values[0]
        min_value = float(data.minValue.values[0])
        max_value = float(data.maxValue.values[0])
        step_num = int(data.step_num.values[0])
        crop_only = data.crop_only.values[0]

        #generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)

        file_path = '/home/hzhao/data/output/MCET/' + str(folder) + '/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'

        if os.path.exists(ori_file):
            #clip the image
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)

            #statistics
            m = imgD_process.img_statistics(statis_resample_file, min_value, max_value, step_num)
            pixel_num_list = list(map(int, m["pixels"].values))
            area_list = [i * 61.78 for i in pixel_num_list]
            m["arceage"] = area_list
            #remove the tif files in the temp folder
            tif_names = glob.glob(temp_path + str(x) + '*.tif')
            for file in tif_names:
                os.remove(file)
            return m.to_csv()
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/polygon_download_HRLDAS_FORE_Daily', methods=['GET','POST'])
def download_polygon_HRLDAS_FORE_Daily():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        folder = data.foldername.values[0]
        layer = data.layername.values[0]
        crop_only = data.crop_only.values[0]

        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }

        file_path = '/home/hzhao/data/output/MCET/' + str(folder) + '/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'

        if os.path.exists(ori_file):
            #clip the image
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)

            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(statis_resample_file))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(statis_resample_file)

            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

# daily HRLDAS ANA download.
@app.route('/CountyID_download_HRLDAS_FORE_Daily', methods=['GET','POST'])
def download_CountyID_HRLDAS_FORE_Daily():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])
        folder = data.foldername.values[0]
        layer = data.layername.values[0]
        crop_only = data.crop_only.values[0]

        # generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)

        file_path = '/home/hzhao/data/output/MCET/' + str(folder) + '/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'

        if os.path.exists(ori_file):
            #clip the image
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)

            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(statis_resample_file))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(statis_resample_file)

            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/polygon_PDF_HRLDAS_FORE_Daily', methods=['GET','POST'])
def PDF_polygon_HRLDAS_FORE_Daily():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        folder = data.foldername.values[0]
        layer = data.layername.values[0]
        crop_only = data.crop_only.values[0]
        title_index = layer.find('.tif')
        title_str = layer[:title_index]
        title_str = title_str.replace('PREP', 'PRCP')
        title_str = title_str + '\n (predicted_at_' + str(folder) + ')'
        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }

        file_path = '/home/hzhao/data/output/MCET/' + str(folder) + '/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        PDF_name = temp_path + str(x) + 'output.pdf'

        if os.path.exists(ori_file):
            #clip the image
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            # generate PDF
            if 'ET' in layer:
                PDF_gen.ET_daily_pdf(statis_resample_file, PDF_name, title_str)
            elif 'PREP' in layer:
                PDF_gen.PREP_daily_pdf(statis_resample_file, PDF_name, title_str)
            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(PDF_name))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(PDF_name)

            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

# daily HRLDAS ANA download.
@app.route('/CountyID_PDF_HRLDAS_FORE_Daily', methods=['GET','POST'])
def PDF_CountyID_HRLDAS_FORE_Daily():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])
        folder = data.foldername.values[0]
        layer = data.layername.values[0]
        crop_only = data.crop_only.values[0]
        # get the title name
        title_index = layer.find('.tif')
        title_str = layer[:title_index]
        title_str = title_str.replace('PREP', 'PRCP')
        title_str = title_str + '\n (predicted_at_' + str(folder) + ')'
        # generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)

        file_path = '/home/hzhao/data/output/MCET/' + str(folder) + '/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        PDF_name = temp_path + str(x) + 'output.pdf'

        if os.path.exists(ori_file):
            #clip the image
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            if 'ET' in layer:
                PDF_gen.ET_daily_pdf(statis_resample_file, PDF_name, title_str)
            elif 'PREP' in layer:
                PDF_gen.PREP_daily_pdf(statis_resample_file, PDF_name, title_str)
            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(PDF_name))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(PDF_name)

            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

# daily profile.
@app.route('/profile_Daily_HRLDAS_FORE', methods=['GET','POST'])
def get_profile_Daily_HRLDAS_FORE():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        folder = data.foldername.values[0]
        start_time = str(data.starttime.values[0])
        end_time = str(data.endtime.values[0])
        para_name = data.paraname.values[0]
        pixel_number = len(lons)

        file_path = '/home/hzhao/data/output/MCET/' + str(folder) + '/'
        #temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        #cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_files = glob.glob(file_path + '*' + para_name + '*.tif')
        ori_files.sort()
        file_start = file_path + 'Daily_' + para_name + '_' + start_time + '.tif'
        file_end = file_path + 'Daily_' + para_name + '_' + end_time + '.tif'
        if file_start not in ori_files:
            file_start = ori_files[0]
        if file_end not in ori_files:
            file_end = ori_files[-1]
        start_index = ori_files.index(file_start)
        end_index = ori_files.index(file_end)

        #array to record the output data
        data_read = []
        #list to record the time
        time_list = []
        cycle_count = 0

        for i in range (start_index, end_index + 1):
            #get the time from filename and add the time to time list
            temp_file = ori_files[i]
            name_index = temp_file.index('.tif')
            temp_time = temp_file[name_index-8:name_index]
            time_list.append(temp_time)
            #read the data and add data to data_read array
            temp_value = imgD_process.get_pixel_value_tif(lons, lats, temp_file)
            data_read = np.r_[data_read,temp_value]

            cycle_count = cycle_count + 1

        #convert the array as 2D array
        data_read = data_read.reshape(cycle_count, pixel_number)
        #generate df based on time
        time_x = {'time': time_list}
        df = pd.DataFrame(time_x)

        #add puxel values to the df
        for pixel_index in range(0,pixel_number):
            tmp_pixel_str = 'pixel_' + str(pixel_index + 1)
            df[tmp_pixel_str] = data_read[:,pixel_index]

        return df.to_csv(index = False)
    except:
        return 'error occur'

# daily profile all.
@app.route('/profile_Daily_HRLDAS_ANA_all', methods=['GET','POST'])
def get_profile_Daily_HRLDAS_ANA_all():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        start_time = str(data.starttime.values[0])
        end_time = str(data.endtime.values[0])
        #para_name = data.paraname.values[0]
        pixel_number = len(lons)
        para_list = ['ET', 'PREP']
        time_list = []

        for para in para_list:
            url_in = 'http://geobrain.csiss.gmu.edu/et/profile_Daily_HRLDAS_ANA'
            json_in = [{"longitude": [str(lons[0])], "latitude": [str(lats[0])], "starttime": start_time, "endtime": end_time, "paraname": para}]
            #return_body = requests.post(url = url_in, json = json_in)
            return_content = requests.get(url=url_in, json=json_in).content
            data_temp = pd.read_csv(io.StringIO(return_content.decode('utf-8')))
            size_time = data_temp['time'].shape[0]
            if len(time_list) == 0:
                #time_list = np.empty([size_time,])
                time_list = data_temp['time'].to_list()
                time_x = {'time': time_list}
                df = pd.DataFrame(time_x)
            #add the column to the df
            df[para] = data_temp['pixel_1']
        #output df as csv
        return df.to_csv(index = False)
    except:
        return 'error occur'

# Hourly_HRLDAS_ANA profile reduced version
@app.route('/profile_Daily_HRLDAS_ANA_allR', methods=['GET','POST'])
def get_profile_Daily_HRLDAS_ANA_allR():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        start_time = str(data.starttime.values[0])
        end_time = str(data.endtime.values[0])
        #para_name = data.paraname.values[0]
        para_list = ['ET', 'PREP']

        file_path = '/home/hzhao/data/output/MCET/'
        #temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        #cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_PREP_files = glob.glob(file_path + '*PREP*.tif')
        ori_PREP_files.sort()
        ori_ET_files = glob.glob(file_path + '*ET*.tif')
        ori_ET_files.sort()
        file_start = file_path + 'Daily_PREP_' + start_time + '.tif'
        file_end = file_path + 'Daily_PREP_' + end_time + '.tif'
        if file_start not in ori_PREP_files:
            file_start = ori_PREP_files[0]
        if file_end not in ori_PREP_files:
            file_end = ori_PREP_files[-1]
        start_index = ori_PREP_files.index(file_start)
        end_index = ori_PREP_files.index(file_end)
        #start_index_ET = ori_ET_files.index(file_path + 'Daily_ET_' + start_time + '.tif')
        #end_index_ET = ori_ET_files.index(file_path + 'Daily_ET_' + end_time + '.tif')

        #array to record the output data
        data_ET = []
        data_PREP = []
        #list to record the time
        time_list = []
        cycle_count = 0

        #get the reduced index of the files
        list_index = list(range(start_index, end_index+1))
        order_index = list(range(0,len(list_index)))
        if len(list_index) < 200:
            fin_index = order_index
        else:
            cycle = int(len(order_index)/200)
            residue = len(order_index) - cycle * 200
            list_p = order_index[0:(cycle + 1) * residue]
            list_q = order_index[(cycle + 1) * residue:len(order_index)]
            if list_p==[]:
                pre_index=[]
            else:
                array_p = np.reshape(list_p, (residue, int(len(list_p) / residue)))
                pre_index = array_p[:, 0]
            array_q = np.reshape(list_q, (200 - residue, int(len(list_q) / (200 - residue))))
            #pre_index = array_p[:,0]
            lat_index = array_q[:,0]
            fin_index = np.r_[pre_index, lat_index]
            if fin_index[len(fin_index)-1] != order_index[len(list_index)-1]:
                fin_index = np.r_[fin_index, order_index[len(list_index)-1]]

        for i in fin_index:
            #get the time from filename and add the time to time list
            file_index = list_index[int(i)]
            #read  PREP data
            temp_file = ori_PREP_files[file_index]
            name_index = temp_file.index('.tif')
            temp_time = temp_file[name_index-8:name_index]
            time_list.append(temp_time)
            #read the data and add data to data_read array
            temp_value = imgD_process.get_pixel_value_tif(lons, lats, temp_file)
            data_PREP = np.r_[data_PREP,temp_value]

            #read  PREP data
            temp_file = ori_ET_files[file_index]
            name_index = temp_file.index('.tif')
            #read the data and add data to data_read array
            temp_value = imgD_process.get_pixel_value_tif(lons, lats, temp_file)
            data_ET = np.r_[data_ET,temp_value]

        # generate df based on time
        time_x = {'time': time_list}
        df = pd.DataFrame(time_x)
        df["ET"] = data_ET
        df["PREP"] = data_PREP

        return df.to_csv(index = False)
    except:
        return 'error occur'

# daily statistics.
@app.route('/polygon_histogram_statistics_ETSM_ML', methods=['GET','POST'])
def get_polygon_statistics_ETSM_ML():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        date = data.date.values[0]
        parameter = data.paraname.values[0]
        min_value = float(data.minValue.values[0])
        max_value = float(data.maxValue.values[0])
        step_num = int(data.step_num.values[0])
        crop_only = data.crop_only.values[0]
        ETSM_path = '/home/phao/Watersmart_2020/product/final/'
        if 'ET' in parameter:
            product_path = ETSM_path + parameter + '/'
        elif "SM" in parameter:
            product_path = ETSM_path + 'SM/'
        temp_imgs = glob.glob(product_path + parameter + '*' + str(date) + '.tif')
        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }
        #file_path = '/home/hzhao/data/output/MCET/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = temp_imgs[0]
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        #clip the image
        if os.path.exists(ori_file):
            #imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(ori_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #statistics
            m = imgD_process.img_statistics(statis_resample_file, min_value, max_value, step_num)
            pixel_num_list = list(map(int, m["pixels"].values))
            area_list = [i * 61.78 for i in pixel_num_list]
            m["arceage"] = area_list
            #remove the tif files in the temp folder
            tif_names = glob.glob(temp_path + str(x) + '*.tif')
            for file in tif_names:
                os.remove(file)
            return m.to_csv()
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/polygon_download_ETSM_ML', methods=['GET','POST'])
def download_polygon_ETSM_ML():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        lons = list(map(float, data.longitude.values[0]))
        lats = list(map(float, data.latitude.values[0]))
        date = data.date.values[0]
        parameter = data.paraname.values[0]
        crop_only = data.crop_only.values[0]
        ETSM_path = '/home/phao/Watersmart_2020/product/final/'
        if 'ET' in parameter:
            product_path = ETSM_path + parameter + '/'
        elif "SM" in parameter:
            product_path = ETSM_path + 'SM/'
        temp_imgs = glob.glob(product_path + parameter + '*' + str(date) + '.tif')
        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }
        file_path = '/home/hzhao/data/output/MCET/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = temp_imgs[0]
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        #clip the image
        if os.path.exists(ori_file):
            #imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(ori_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(statis_resample_file))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(statis_resample_file)
            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/polygon_PDF_ETSM_ML', methods=['GET','POST'])
def PDF_polygon_ETSM_ML():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        date = data.date.values[0]
        parameter = data.paraname.values[0]
        crop_only = data.crop_only.values[0]
        ETSM_path = '/home/phao/Watersmart_2020/product/final/'
        if 'ET' in parameter:
            product_path = ETSM_path + parameter + '/'
            title_str = 'Daily_machine_learning_ET_' + str(date)
        elif "SM" in parameter:
            product_path = ETSM_path + 'SM/'
            if parameter == 'SM1':
                title_str = 'Machine_learning_soil_moisture_(0~10cm)_' + str(date)
            elif parameter =='SM2':
                title_str = 'Machine_learning_soil_moisture_(10~50cm)_' + str(date)
            elif parameter == 'SM2':
                title_str = 'Machine_learning_soil_moisture_(10~50cm)_' + str(date)
        temp_imgs = glob.glob(product_path + parameter + '*' + str(date) + '.tif')
        #get the title name
        #title_index = layer.find('.tif')
        #title_str = layer[:title_index]
        #title_str = title_str.replace('PREP', 'PRCP')
        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }
        file_path = '/home/hzhao/data/output/MCET/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = temp_imgs[0]
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        PDF_name = temp_path + str(x) + 'output.pdf'
        #clip the image
        if os.path.exists(ori_file):
            #imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(ori_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #generate PDF
            if 'ET' in parameter:
                PDF_gen.ET_daily_pdf(statis_resample_file, PDF_name, title_str)
            elif 'SM' in parameter:
                PDF_gen.SM_hourly_pdf(statis_resample_file, PDF_name, title_str)
            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(PDF_name))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(PDF_name)
            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/CountyID_histogram_statistics_ETSM_ML', methods=['GET','POST'])
def get_CountyID_statistics_ETSM_ML():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])
        date = data.date.values[0]
        parameter = data.paraname.values[0]
        min_value = float(data.minValue.values[0])
        max_value = float(data.maxValue.values[0])
        step_num = int(data.step_num.values[0])
        crop_only = data.crop_only.values[0]
        ETSM_path = '/home/phao/Watersmart_2020/product/final/'
        if 'ET' in parameter:
            product_path = ETSM_path + parameter + '/'
        elif "SM" in parameter:
            product_path = ETSM_path + 'SM/'
        temp_imgs = glob.glob(product_path + parameter + '*' + str(date) + '.tif')
        #generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)
        #file_path = '/home/hzhao/data/output/MCET/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = temp_imgs[0]
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        #clip the image
        if os.path.exists(ori_file):
            #imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(ori_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #statistics
            m = imgD_process.img_statistics(statis_resample_file, min_value, max_value, step_num)
            pixel_num_list = list(map(int, m["pixels"].values))
            area_list = [i * 61.78 for i in pixel_num_list]
            m["arceage"] = area_list
            #remove the tif files in the temp folder
            tif_names = glob.glob(temp_path + str(x) + '*.tif')
            for file in tif_names:
                os.remove(file)
            return m.to_csv()
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/CountyID_download_ETSM_ML', methods=['GET','POST'])
def download_CountyID_ETSM_ML():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])
        date = data.date.values[0]
        parameter = data.paraname.values[0]
        crop_only = data.crop_only.values[0]
        ETSM_path = '/home/phao/Watersmart_2020/product/final/'
        if 'ET' in parameter:
            product_path = ETSM_path + parameter + '/'
        elif "SM" in parameter:
            product_path = ETSM_path + 'SM/'
        temp_imgs = glob.glob(product_path + parameter + '*' + str(date) + '.tif')
        # generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)
        #file_path = '/home/hzhao/data/output/MCET/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = temp_imgs[0]
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        #clip the image
        if os.path.exists(ori_file):
            #imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(ori_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(statis_resample_file))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(statis_resample_file)
            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/CountyID_PDF_ETSM_ML', methods=['GET','POST'])
def PDF_CountyID_ETSM_ML():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])
        date = data.date.values[0]
        parameter = data.paraname.values[0]
        crop_only = data.crop_only.values[0]
        ETSM_path = '/home/phao/Watersmart_2020/product/final/'
        if 'ET' in parameter:
            product_path = ETSM_path + parameter + '/'
            title_str = 'Daily_machine_learning_ET_' + str(date)
        elif "SM" in parameter:
            product_path = ETSM_path + 'SM/'
            if parameter == 'SM1':
                title_str = 'Machine_learning_soil_moisture_(0~10cm)_' + str(date)
            elif parameter =='SM2':
                title_str = 'Machine_learning_soil_moisture_(10~50cm)_' + str(date)
            elif parameter == 'SM2':
                title_str = 'Machine_learning_soil_moisture_(10~50cm)_' + str(date)
        temp_imgs = glob.glob(product_path + parameter + '*' + str(date) + '.tif')
        #get the title name
        #title_index = layer.find('.tif')
        #title_str = layer[:title_index]
        #title_str = title_str.replace('PREP', 'PRCP')
        #generate the geojson from the lons and lats
        clip_geojson = clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)
        file_path = '/home/hzhao/data/output/MCET/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = temp_imgs[0]
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        PDF_name = temp_path + str(x) + 'output.pdf'
        #clip the image
        if os.path.exists(ori_file):
            #imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(ori_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #generate PDF
            if 'ET' in parameter:
                PDF_gen.ET_daily_pdf(statis_resample_file, PDF_name, title_str)
            elif 'SM' in parameter:
                PDF_gen.SM_hourly_pdf(statis_resample_file, PDF_name, title_str)
            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(PDF_name))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(PDF_name)
            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

# daily profile.
@app.route('/profile_ETSM_ML', methods=['GET','POST'])
def get_profile_ETSM_ML():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        lons = data.longitude.values[0]
        lats = data.latitude.values[0]
        start_time = str(data.starttime.values[0])
        end_time = str(data.endtime.values[0])
        #para_name = data.paraname.values[0]
        #pixel_number = len(lons)
        ET_path = '/home/phao/Watersmart_2020/product/final/ET/'
        SM_path = '/home/phao/Watersmart_2020/product/final/SM/'
        #temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        #cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ET_ori_files = glob.glob(ET_path + 'ET*.tif')
        SM1_ori_files = glob.glob(SM_path + 'SM1*.tif')
        SM2_ori_files = glob.glob(SM_path + 'SM2*.tif')
        SM3_ori_files = glob.glob(SM_path + 'SM3*.tif')
        ET_ori_files.sort()
        SM1_ori_files.sort()
        SM2_ori_files.sort()
        SM3_ori_files.sort()
        file_ET_start = ET_path + 'ET_IMG_' + start_time + '.tif'
        file_ET_end = ET_path + 'ET_IMG_' + end_time + '.tif'
        file_SM1_start = SM_path + 'SM1_IMG_' + start_time + '.tif'
        file_SM1_end = SM_path + 'SM1_IMG_' + end_time + '.tif'
        file_SM2_start = SM_path + 'SM2_IMG_' + start_time + '.tif'
        file_SM2_end = SM_path + 'SM2_IMG_' + end_time + '.tif'
        file_SM3_start = SM_path + 'SM3_IMG_' + start_time + '.tif'
        file_SM3_end = SM_path + 'SM3_IMG_' + end_time + '.tif'
        if file_ET_start not in ET_ori_files:
            file_ET_start = ET_ori_files[0]
            file_SM1_start = SM1_ori_files[0]
            file_SM2_start = SM2_ori_files[0]
            file_SM3_start = SM3_ori_files[0]
        if file_ET_end not in ET_ori_files:
            file_ET_end = ET_ori_files[-1]
            file_SM1_end = SM1_ori_files[-1]
            file_SM2_end = SM2_ori_files[-1]
            file_SM3_end = SM3_ori_files[-1]
        start_index = ET_ori_files.index(file_ET_start)
        end_index = ET_ori_files.index(file_ET_end)
        # array to record the output data
        data_ET = []
        data_SM1 = []
        data_SM2 = []
        data_SM3 = []
        # list to record the time
        time_list = []
        cycle_count = 0
        #convert the array as 2D array
        for i in range(start_index, end_index + 1):
            # get the time from filename and add the time to time list
            ET_file = ET_ori_files[i]
            SM1_file = SM1_ori_files[i]
            SM2_file = SM2_ori_files[i]
            SM3_file = SM3_ori_files[i]
            name_index = ET_file.index('.tif')
            temp_time = ET_file[name_index - 8:name_index]
            time_list.append(temp_time)
            # read the data and add data to data_read array
            ET_value = imgD_process.get_pixel_value([lons], [lats], ET_file)
            SM1_value = imgD_process.get_pixel_value([lons], [lats], SM1_file)
            SM2_value = imgD_process.get_pixel_value([lons], [lats], SM2_file)
            SM3_value = imgD_process.get_pixel_value([lons], [lats], SM3_file)
            data_ET = np.r_[data_ET, ET_value]
            data_SM1 = np.r_[data_SM1, SM1_value]
            data_SM2 = np.r_[data_SM2, SM2_value]
            data_SM3 = np.r_[data_SM3, SM3_value]
            cycle_count = cycle_count + 1
        # generate df based on time
        time_x = {'time': time_list}
        df = pd.DataFrame(time_x)
        df["ET"] = data_ET
        df["SM1"] = data_SM1
        df["SM2"] = data_SM2
        df["SM3"] = data_SM3
        return df.to_csv(index = False)
    except:
        return 'error occur'

# daily statistics.
@app.route('/polygon_histogram_statistics_ETSM_ML_30', methods=['GET','POST'])
def get_polygon_statistics_ETSM_ML():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        date = data.date.values[0]
        parameter = data.paraname.values[0]
        min_value = float(data.minValue.values[0])
        max_value = float(data.maxValue.values[0])
        step_num = int(data.step_num.values[0])
        crop_only = data.crop_only.values[0]
        ETSM_path = '/home/phao/Watersmart_2020/30m/Repro/product/P030R031/'
        if 'ET' in parameter:
            product_path = ETSM_path + parameter + '/'
        elif "SM" in parameter:
            product_path = ETSM_path + 'SM/'
        temp_imgs = glob.glob(product_path + parameter + '*' + str(date) + '.tif')
        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }
        #file_path = '/home/hzhao/data/output/MCET/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = temp_imgs[0]
        ori_cropmask = cropmask_path + '2018_crop_mask_30.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        #clip the image
        if os.path.exists(ori_file):
            #imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(ori_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #statistics
            m = imgD_process.img_statistics(statis_resample_file, min_value, max_value, step_num)
            pixel_num_list = list(map(int, m["pixels"].values))
            area_list = [i * 0.2223 for i in pixel_num_list]
            m["arceage"] = area_list
            #remove the tif files in the temp folder
            tif_names = glob.glob(temp_path + str(x) + '*.tif')
            for file in tif_names:
                os.remove(file)
            return m.to_csv()
        else:
            return 'file not exist'
    except:
        return 'error occur'

# daily statistics.
@app.route('/polygon_histogram_statistics_soil_property', methods=['GET','POST'])
def get_polygon_statistics_soil_property():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        layer = data.layername.values[0]
        min_value = float(data.minValue.values[0])
        max_value = float(data.maxValue.values[0])
        step_num = int(data.step_num.values[0])
        crop_only = data.crop_only.values[0]

        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }

        file_path = '/home/phao/Watersmart_2020/soilProperty/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'

        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)

            #statistics
            m = imgD_process.img_statistics(statis_resample_file, min_value, max_value, step_num)
            pixel_num_list = list(map(int, m["pixels"].values))
            area_list = [i * 61.78 for i in pixel_num_list]
            m["arceage"] = area_list
            #remove the tif files in the temp folder
            tif_names = glob.glob(temp_path + str(x) + '*.tif')
            for file in tif_names:
                os.remove(file)
            return m.to_csv()
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/CountyID_histogram_statistics_soil_property', methods=['GET','POST'])
def get_CountyID_statistics_soil_property():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])
        layer = data.layername.values[0]
        min_value = float(data.minValue.values[0])
        max_value = float(data.maxValue.values[0])
        step_num = int(data.step_num.values[0])
        crop_only = data.crop_only.values[0]

        #generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)

        file_path = '/home/phao/Watersmart_2020/soilProperty/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'

        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)

            #statistics
            m = imgD_process.img_statistics(statis_resample_file, min_value, max_value, step_num)
            pixel_num_list = list(map(int, m["pixels"].values))
            area_list = [i * 61.78 for i in pixel_num_list]
            m["arceage"] = area_list
            #remove the tif files in the temp folder
            tif_names = glob.glob(temp_path + str(x) + '*.tif')
            for file in tif_names:
                os.remove(file)
            return m.to_csv()
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/polygon_download_soil_property', methods=['GET','POST'])
def download_polygon_soil_property():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        layer = data.layername.values[0]
        crop_only = data.crop_only.values[0]

        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }

        file_path = '/home/phao/Watersmart_2020/soilProperty/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'

        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)

            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(statis_resample_file))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(statis_resample_file)

            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

# daily HRLDAS ANA download.
@app.route('/CountyID_download_soil_property', methods=['GET','POST'])
def download_CountyID_soil_property():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])
        layer = data.layername.values[0]
        crop_only = data.crop_only.values[0]

        # generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)

        file_path = '/home/phao/Watersmart_2020/soilProperty/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'

        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)

            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(statis_resample_file))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(statis_resample_file)

            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/profile_soil_property', methods=['GET','POST'])
def get_profile_soil_property():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        pixel_number = len(lons)

        file_path = '/home/phao/Watersmart_2020/soilProperty/'
        #temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        #cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_files = glob.glob(file_path + '*.tif')
        ori_files.sort()
        para_len = len(ori_files)

        #array to record the output data
        data_read = []
        #list to record the time
        para_list = []
        cycle_count = 0

        para_dict = pd.read_csv('/home/phao/Watersmart_2020/soilProperty/para_list.csv')

        for i in range (0, para_len):
            #get the time from filename and add the time to time list
            temp_file = ori_files[i]
            name_index = temp_file.index('.tif')
            index_x = temp_file.index('soilProperty/')
            index_start = index_x + 13
            index_end = temp_file.index('.tif')
            para_name = temp_file[index_start:index_end]
            para_index = np.where(para_dict['para_name'] == para_name)
            para_name = para_dict['Label_name'][para_index[0][0]]
            para_list.append(para_name)
            #read the data and add data to data_read array
            temp_value = imgD_process.get_pixel_value_tif(lons, lats, temp_file)
            data_read = np.r_[data_read,temp_value]
            cycle_count = cycle_count + 1

        #convert the array as 2D array
        data_read = data_read.reshape(cycle_count, pixel_number)
        #generate df based on time
        time_x = {'para_name': para_list}
        df = pd.DataFrame(time_x)

        #add puxel values to the df
        for pixel_index in range(0,pixel_number):
            tmp_pixel_str = 'pixel_' + str(pixel_index + 1)
            df[tmp_pixel_str] = data_read[:,pixel_index]

        return df.to_csv(index = False)
    except:
        return 'error occur'

# hourly statistics of HRLDAS analysis.
@app.route('/download_test', methods=['GET','POST'])
def download_test():
    temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
    data_json = request.get_json()
    data_str = json.dumps(data_json)
    data = pd.read_json(data_str)
    filename = data.download_file.values[0]
    download_name = temp_path + filename

    response = make_response(send_file(download_name))
    response.headers["Content-Disposition"] = "attachment; filename = {};".format(download_name)

    return response

# hourly statistics of HRLDAS analysis.
@app.route('/download_test_2', methods=['GET','POST'])
def download_test2():
    temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
    data_json = request.get_json()
    data_str = json.dumps(data_json)
    data = pd.read_json(data_str)
    filename = data.download_file.values[0]
    download_name = temp_path + filename

    return app.send_static_file(download_name)

# hourly statistics of HRLDAS analysis.
@app.route('/polygon_histogram_statistics_Hourly_HRLDAS_ANA', methods=['GET','POST'])
def get_polygon_statistics_Hourly_HRLDAS_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        layer = data.layername.values[0]
        para_name = data.paraname.values[0]
        min_value = float(data.minValue.values[0])
        max_value = float(data.maxValue.values[0])
        step_num = int(data.step_num.values[0])
        crop_only = data.crop_only.values[0]

        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }

        file_path = '/home/hzhao/data/output/analysis/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_hourly/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        convert_file = temp_path + str(x) + '_convert.tif'
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'

        #clip the image
        if os.path.exists(ori_file):
            # convert the file from nc to netcdf
            img_convert.UCARnc2tif_HRLDAS_ANA(ori_file, para_name, convert_file)
            imgD_process.img_reproject(inpath=convert_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            # mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)

            #statistics
            m = imgD_process.img_statistics(statis_resample_file, min_value, max_value, step_num)
            pixel_num_list = list(map(int, m["pixels"].values))
            area_list = [i * 61.78 for i in pixel_num_list]
            m["arceage"] = area_list
            #remove the tif files in the temp folder
            tif_names = glob.glob(temp_path + str(x) + '*.tif')
            for file in tif_names:
                os.remove(file)
            return m.to_csv()
        else:
            return 'file not exist'
    except:
        return 'error occur'

# hourly statistics of HRLDAS analysis.
@app.route('/CountyID_histogram_statistics_Hourly_HRLDAS_ANA', methods=['GET','POST'])
def get_CountyID_statistics_Hourly_HRLDAS_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])
        layer = data.layername.values[0]
        para_name = data.paraname.values[0]
        min_value = float(data.minValue.values[0])
        max_value = float(data.maxValue.values[0])
        step_num = int(data.step_num.values[0])
        crop_only = data.crop_only.values[0]

        #generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)

        file_path = '/home/hzhao/data/output/analysis/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_hourly/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        convert_file = temp_path + str(x) + '_convert.tif'
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'

        if os.path.exists(ori_file):
            #convert the file from nc to netcdf
            img_convert.UCARnc2tif_HRLDAS_ANA(ori_file, para_name, convert_file)
            #clip the image
            imgD_process.img_reproject(inpath=convert_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            # mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)

            #statistics
            m = imgD_process.img_statistics(statis_resample_file, min_value, max_value, step_num)
            pixel_num_list = list(map(int, m["pixels"].values))
            area_list = [i * 61.78 for i in pixel_num_list]
            m["arceage"] = area_list
            #remove the tif files in the temp folder
            tif_names = glob.glob(temp_path + str(x) + '*.tif')
            for file in tif_names:
                os.remove(file)
            return m.to_csv()
        else:
            return 'file not exist'
    except:
        return 'error occur'

# hourly download of HRLDAS analysis.
@app.route('/polygon_download_Hourly_HRLDAS_ANA', methods=['GET','POST'])
def get_polygon_download_Hourly_HRLDAS_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        layer = data.layername.values[0]
        para_name = data.paraname.values[0]
        crop_only = data.crop_only.values[0]

        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }

        file_path = '/home/hzhao/data/output/analysis/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_hourly/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        convert_file = temp_path + str(x) + '_convert.tif'
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'

        if os.path.exists(ori_file):
            #convert the file from nc to netcdf
            img_convert.UCARnc2tif_HRLDAS_ANA(ori_file, para_name, convert_file)
            #clip the image
            imgD_process.img_reproject(inpath=convert_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            # mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)

            #download
            response = make_response(send_file(statis_resample_file))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(statis_resample_file)

            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/CountyID_download_Hourly_HRLDAS_ANA', methods=['GET','POST'])
def get_CountyID_download_Hourly_HRLDAS_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])
        layer = data.layername.values[0]
        para_name = data.paraname.values[0]
        crop_only = data.crop_only.values[0]

        #generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)

        file_path = '/home/hzhao/data/output/analysis/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_hourly/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        convert_file = temp_path + str(x) + '_convert.tif'
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'

        if os.path.exists(ori_file):
            #convert the file from nc to netcdf
            img_convert.UCARnc2tif_HRLDAS_ANA(ori_file, para_name, convert_file)
            #clip the image
            imgD_process.img_reproject(inpath=convert_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            # mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)

            #download
            response = make_response(send_file(statis_resample_file))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(statis_resample_file)

            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

# hourly download of HRLDAS analysis.
@app.route('/polygon_PDF_Hourly_HRLDAS_ANA', methods=['GET','POST'])
def get_PDF_download_Hourly_HRLDAS_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        layer = data.layername.values[0]
        para_name = data.paraname.values[0]
        crop_only = data.crop_only.values[0]
        #get the output title
        if para_name == 'ET':
            para_name_out = 'ET'
        elif para_name == 'SM1':
            para_name_out = 'Soil_Moisture_(0~10cm)'
        elif para_name == 'SM2':
            para_name_out = 'Soil_Moisture_(10~40cm)'
        elif para_name == 'SM3':
            para_name_out = 'Soil_Moisture_(40~100cm)'
        elif para_name == 'SM4':
            para_name_out = 'Soil_Moisture_(100~200cm)'
        time_index = layer.find('M_')
        title_time = layer[time_index + 2: time_index + 12]
        title_str = 'Hourly_HRLDAS_' + para_name_out + '_' + title_time
        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }

        file_path = '/home/hzhao/data/output/analysis/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_hourly/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        convert_file = temp_path + str(x) + '_convert.tif'
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        PDF_name = temp_path + str(x) + 'output.pdf'
        if os.path.exists(ori_file):
            #convert the file from nc to netcdf
            img_convert.UCARnc2tif_HRLDAS_ANA(ori_file, para_name, convert_file)
            #clip the image
            imgD_process.img_reproject(inpath=convert_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            # mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            if 'ET' in para_name:
                PDF_gen.ET_hourly_pdf(statis_resample_file, PDF_name, title_str)
            elif 'SM' in para_name:
                PDF_gen.SM_hourly_pdf(statis_resample_file, PDF_name, title_str)
            #download
            response = make_response(send_file(PDF_name))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(PDF_name)

            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/CountyID_PDF_Hourly_HRLDAS_ANA', methods=['GET','POST'])
def get_CountyID_PDF_Hourly_HRLDAS_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])
        layer = data.layername.values[0]
        para_name = data.paraname.values[0]
        crop_only = data.crop_only.values[0]
        # get the output title
        if para_name == 'ET':
            para_name_out = 'ET'
        elif para_name == 'SM1':
            para_name_out = 'Soil_Moisture_(0~10cm)'
        elif para_name == 'SM2':
            para_name_out = 'Soil_Moisture_(10~40cm)'
        elif para_name == 'SM3':
            para_name_out = 'Soil_Moisture_(40~100cm)'
        elif para_name == 'SM4':
            para_name_out = 'Soil_Moisture_(100~200cm)'
        time_index = layer.find('M_')
        title_time = layer[time_index + 2: time_index + 12]
        title_str = 'Hourly_HRLDAS_' + para_name_out + '_' + title_time
        #generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)

        file_path = '/home/hzhao/data/output/analysis/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_hourly/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        convert_file = temp_path + str(x) + '_convert.tif'
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        PDF_name = temp_path + str(x) + 'output.pdf'
        if os.path.exists(ori_file):
            #convert the file from nc to netcdf
            img_convert.UCARnc2tif_HRLDAS_ANA(ori_file, para_name, convert_file)
            #clip the image
            imgD_process.img_reproject(inpath=convert_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)
            # mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            if 'ET' in para_name:
                PDF_gen.ET_hourly_pdf(statis_resample_file, PDF_name, title_str)
            elif 'SM' in para_name:
                PDF_gen.SM_hourly_pdf(statis_resample_file, PDF_name, title_str)
            #download
            response = make_response(send_file(PDF_name))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(PDF_name)

            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

# HRLDAS_ANA profile.
@app.route('/profile_Hourly_HRLDAS_ANA', methods=['GET','POST'])
def get_profile_Hourly_HRLDAS_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        start_time = str(data.starttime.values[0])
        end_time = str(data.endtime.values[0])
        para_name = data.paraname.values[0]
        pixel_number = len(lons)

        file_path = '/home/hzhao/data/output/analysis/'
        #temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        #cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_files = glob.glob(file_path + '*')
        ori_files.sort()
        file_start = file_path + 'M_' + start_time + '.LDASOUT_DOMAIN1'
        file_end = file_path + 'M_' + end_time + '.LDASOUT_DOMAIN1'
        if file_start not in ori_files:
            file_start = ori_files[0]
        if file_end not in ori_files:
            file_end = ori_files[-1]
        start_index = ori_files.index(file_start)
        end_index = ori_files.index(file_end)

        #array to record the output data
        data_read = []
        #list to record the time
        time_list = []
        cycle_count = 0

        for i in range (start_index, end_index + 1):
            #get the time from filename and add the time to time list
            temp_file = ori_files[i]
            name_index = temp_file.index('.LDASOUT_DOMAIN1')
            temp_time = temp_file[name_index-10:name_index]
            time_list.append(temp_time)
            #read the data and add data to data_read array
            if para_name == 'ET':
                temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'QFX')
                data_read = np.r_[data_read,temp_value]
            else:
                temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'SOIL_M')
                if para_name == 'SM1':
                    data_read = np.r_[data_read, temp_value[:, 0]]
                elif para_name == 'SM2':
                    data_read = np.r_[data_read, temp_value[:, 1]]
                elif para_name == 'SM3':
                    data_read = np.r_[data_read, temp_value[:, 2]]
                elif para_name == 'SM4':
                    data_read = np.r_[data_read, temp_value[:, 3]]

            cycle_count = cycle_count + 1

        #convert the array as 2D array
        data_read = data_read.reshape(cycle_count, pixel_number)
        #generate df based on time
        time_x = {'time': time_list}
        df = pd.DataFrame(time_x)

        #add puxel values to the df
        for pixel_index in range(0,pixel_number):
            tmp_pixel_str = 'pixel_' + str(pixel_index + 1)
            df[tmp_pixel_str] = data_read[:,pixel_index]

        return df.to_csv(index = False)
    except:
        return 'error occur'

# HRLDAS_ANA profile all.
@app.route('/profile_hourly_HRLDAS_ANA_all', methods=['GET','POST'])
def get_profile_Hourly_HRLDAS_ANA_all():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        start_time = str(data.starttime.values[0])
        end_time = str(data.endtime.values[0])
        #para_name = data.paraname.values[0]
        pixel_number = len(lons)
        para_list = ['ET', 'SM1','SM2','SM3','SM4']
        time_list = []

        for para in para_list:
            url_in = 'http://geobrain.csiss.gmu.edu/et/profile_Hourly_HRLDAS_ANA'
            json_in = [{"longitude": [str(lons[0])], "latitude": [str(lats[0])], "starttime": start_time, "endtime": end_time, "paraname": para}]
            return_content = requests.get(url=url_in, json=json_in).content
            data_temp = pd.read_csv(io.StringIO(return_content.decode('utf-8')))
            size_time = data_temp['time'].shape[0]
            if len(time_list) == 0:
                #time_list = np.empty([size_time,])
                time_list = data_temp['time'].to_list()
                time_x = {'time': time_list}
                df = pd.DataFrame(time_x)
            #add the column to the df
            df[para] = data_temp['pixel_1']

        #output df as csv
        return df.to_csv(index = False)
    except:
        return 'error occur'

# Hourly_HRLDAS_ANA profile reduced version
@app.route('/profile_Hourly_HRLDAS_ANA_allR', methods=['GET','POST'])
def get_profile_Hourly_HRLDAS_ANA_allR():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        start_time = str(data.starttime.values[0])
        end_time = str(data.endtime.values[0])
        #para_name = data.paraname.values[0]
        para_list = ['ET', 'SM1','SM2','SM3','SM4']

        file_path = '/home/hzhao/data/output/analysis/'
        ori_files = glob.glob(file_path + '*' + '.LDASOUT_DOMAIN1')
        ori_files.sort()
        file_start = file_path + 'M_' + start_time + '.LDASOUT_DOMAIN1'
        file_end = file_path + 'M_' + end_time + '.LDASOUT_DOMAIN1'
        if file_start not in ori_files:
            file_start = ori_files[0]
        if file_end not in ori_files:
            file_end = ori_files[-1]
        start_index = ori_files.index(file_start)
        end_index = ori_files.index(file_end)

        #array to record the output data
        data_ET = []
        data_SM1 = []
        data_SM2 = []
        data_SM3 = []
        data_SM4 = []
        #list to record the time
        time_list = []
        cycle_count = 0

        #get the reduced index of the files
        list_index = list(range(start_index, end_index+1))
        order_index = list(range(0,len(list_index)))
        if len(list_index) < 100:
            fin_index = order_index
        else:
            cycle = int(len(order_index)/100)
            residue = len(order_index) - cycle * 100
            list_p = order_index[0:(cycle + 1) * residue]
            list_q = order_index[(cycle + 1) * residue:len(order_index)]
            if list_p==[]:
                pre_index=[]
            else:
                array_p = np.reshape(list_p, (residue, int(len(list_p) / residue)))
                pre_index = array_p[:, 0]
            array_q = np.reshape(list_q, (100 - residue, int(len(list_q) / (100 - residue))))
            #pre_index = array_p[:,0]
            lat_index = array_q[:,0]
            fin_index = np.r_[pre_index, lat_index]
            if fin_index[len(fin_index)-1] != order_index[len(list_index)-1]:
                fin_index = np.r_[fin_index, order_index[len(list_index)-1]]

        for i in fin_index:
            #get the time from filename and add the time to time list
            file_index = list_index[int(i)]
            temp_file = ori_files[file_index]
            name_index = temp_file.index('.LDASOUT_DOMAIN1')
            temp_time = temp_file[name_index-10:name_index]
            time_list.append(temp_time)
            #read the data and add data to data_read array
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'QFX')
            data_ET = np.r_[data_ET,temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'SOIL_M')
            data_SM1 = np.r_[data_SM1, temp_value[:, 0]]
            data_SM2 = np.r_[data_SM2, temp_value[:, 1]]
            data_SM3 = np.r_[data_SM3, temp_value[:, 2]]
            data_SM4 = np.r_[data_SM4, temp_value[:, 3]]

        # generate df based on time
        time_x = {'time': time_list}
        df = pd.DataFrame(time_x)
        df["ET"] = data_ET
        df["SM1"] = data_SM1
        df["SM2"] = data_SM2
        df["SM3"] = data_SM3
        df["SM4"] = data_SM4

        return df.to_csv(index = False)
    except:
        return 'error occur'

# HRLDAS_ANA profile of certain hour.
@app.route('/profile_Hourly_HRLDAS_ANA_CH', methods=['GET','POST'])
def get_profile_Hourly_HRLDAS_ANA_CH():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        start_time = str(data.starttime.values[0])
        end_time = str(data.endtime.values[0])
        para_list = ['ET', 'SM1', 'SM2', 'SM3', 'SM4']
        para_number = len(para_list)
        hour = str(data.hour.values[0]).zfill(2)
        pixel_number = len(lons)

        file_path = '/home/hzhao/data/output/analysis/'
        #temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        #cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_files = glob.glob(file_path + '*'+ hour + '.LDASOUT_DOMAIN1')
        ori_files.sort()
        file_start = file_path + 'M_' + start_time + hour + '.LDASOUT_DOMAIN1'
        file_end = file_path + 'M_' + end_time+ hour + '.LDASOUT_DOMAIN1'
        if file_start not in ori_files:
            file_start = ori_files[0]
        if file_end not in ori_files:
            file_end = ori_files[-1]
        start_index = ori_files.index(file_start)
        end_index = ori_files.index(file_end)

        #array to record the output data
        data_ET = []
        data_SM1 = []
        data_SM2 = []
        data_SM3 = []
        data_SM4 = []
        #list to record the time
        time_list = []
        cycle_count = 0

        for i in range (start_index, end_index + 1):
            #get the time from filename and add the time to time list
            temp_file = ori_files[i]
            name_index = temp_file.index('.LDASOUT_DOMAIN1')
            temp_time = temp_file[name_index-10:name_index]
            time_list.append(temp_time)
            #read the data and add data to data_read array
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'QFX')
            data_ET = np.r_[data_ET,temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'SOIL_M')
            data_SM1 = np.r_[data_SM1, temp_value[:, 0]]
            data_SM2 = np.r_[data_SM2, temp_value[:, 1]]
            data_SM3 = np.r_[data_SM3, temp_value[:, 2]]
            data_SM4 = np.r_[data_SM4, temp_value[:, 3]]
            cycle_count = cycle_count + 1

        # generate df based on time
        time_x = {'time': time_list}
        df = pd.DataFrame(time_x)
        df["ET"] = data_ET
        df["SM1"] = data_SM1
        df["SM2"] = data_SM2
        df["SM3"] = data_SM3
        df["SM4"] = data_SM4

        return df.to_csv(index = False)
    except:
        return 'error occur'

# hourly statistics of HRLDAS forecast.
@app.route('/polygon_histogram_statistics_Hourly_HRLDAS_FCST', methods=['GET','POST'])
def get_polygon_statistics_Hourly_HRLDAS_FCST():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        folder = str(data.foldername.values[0])
        layer = data.layername.values[0]
        para_name = data.paraname.values[0]
        min_value = float(data.minValue.values[0])
        max_value = float(data.maxValue.values[0])
        step_num = int(data.step_num.values[0])
        crop_only = data.crop_only.values[0]

        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }

        file_path = '/home/hzhao/data/output/forecasting/' + folder + '/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_hourly/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        convert_file = temp_path + str(x) + '_convert.tif'
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'

        if os.path.exists(ori_file):
            #convert the file from nc to netcdf
            img_convert.UCARnc2tif_HRLDAS_ANA(ori_file, para_name, convert_file)
            #clip the image
            imgD_process.img_reproject(inpath=convert_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            # mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)

            #statistics
            m = imgD_process.img_statistics(statis_resample_file, min_value, max_value, step_num)
            pixel_num_list = list(map(int, m["pixels"].values))
            area_list = [i * 61.78 for i in pixel_num_list]
            m["arceage"] = area_list
            #remove the tif files in the temp folder
            tif_names = glob.glob(temp_path + str(x) + '*.tif')
            for file in tif_names:
                os.remove(file)
            return m.to_csv()
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/CountyID_histogram_statistics_Hourly_HRLDAS_FCST', methods=['GET','POST'])
def get_CountyID_statistics_Hourly_HRLDAS_FCST():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])

        folder = str(data.foldername.values[0])
        layer = data.layername.values[0]
        para_name = data.paraname.values[0]
        min_value = float(data.minValue.values[0])
        max_value = float(data.maxValue.values[0])
        step_num = int(data.step_num.values[0])
        crop_only = data.crop_only.values[0]

        #generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)

        file_path = '/home/hzhao/data/output/forecasting/' + folder + '/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_hourly/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        convert_file = temp_path + str(x) + '_convert.tif'
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'

        if os.path.exists(ori_file):
            #convert the file from nc to netcdf
            img_convert.UCARnc2tif_HRLDAS_ANA(ori_file, para_name, convert_file)
            #clip the image
            imgD_process.img_reproject(inpath=convert_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            # mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)

            #statistics
            m = imgD_process.img_statistics(statis_resample_file, min_value, max_value, step_num)
            pixel_num_list = list(map(int, m["pixels"].values))
            area_list = [i * 61.78 for i in pixel_num_list]
            m["arceage"] = area_list
            #remove the tif files in the temp folder
            tif_names = glob.glob(temp_path + str(x) + '*.tif')
            for file in tif_names:
                os.remove(file)
            return m.to_csv()
        else:
            return 'file not exist'
    except:
        return 'error occur'

# hourly statistics of HRLDAS forecast.
@app.route('/polygon_download_Hourly_HRLDAS_FCST', methods=['GET','POST'])
def get_polygon_download_Hourly_HRLDAS_FCST():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        folder = str(data.foldername.values[0])
        layer = data.layername.values[0]
        para_name = data.paraname.values[0]
        crop_only = data.crop_only.values[0]

        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }

        file_path = '/home/hzhao/data/output/forecasting/' + folder + '/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_hourly/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        convert_file = temp_path + str(x) + '_convert.tif'
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'

        if os.path.exists(ori_file):
            #convert the file from nc to netcdf
            img_convert.UCARnc2tif_HRLDAS_ANA(ori_file, para_name, convert_file)
            #clip the image
            imgD_process.img_reproject(inpath=convert_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            # mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)

            #download
            response = make_response(send_file(statis_resample_file))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(statis_resample_file)

            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/CountyID_download_Hourly_HRLDAS_FCST', methods=['GET','POST'])
def get_CountyID_download_Hourly_HRLDAS_FCST():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])

        folder = str(data.foldername.values[0])
        layer = data.layername.values[0]
        para_name = data.paraname.values[0]
        crop_only = data.crop_only.values[0]

        #generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)

        file_path = '/home/hzhao/data/output/forecasting/' + folder + '/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_hourly/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        convert_file = temp_path + str(x) + '_convert.tif'
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'

        if os.path.exists(ori_file):
            #convert the file from nc to netcdf
            img_convert.UCARnc2tif_HRLDAS_ANA(ori_file, para_name, convert_file)
            #clip the image
            imgD_process.img_reproject(inpath=convert_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            # mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)

            #download
            response = make_response(send_file(statis_resample_file))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(statis_resample_file)

            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

# hourly statistics of HRLDAS forecast.
@app.route('/polygon_PDF_Hourly_HRLDAS_FCST', methods=['GET','POST'])
def get_polygon_PDF_Hourly_HRLDAS_FCST():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        folder = str(data.foldername.values[0])
        layer = data.layername.values[0]
        para_name = data.paraname.values[0]
        crop_only = data.crop_only.values[0]
        # get the output title
        if para_name == 'ET':
            para_name_out = 'ET'
        elif para_name == 'SM1':
            para_name_out = 'Soil_Moisture_(0~10cm)'
        elif para_name == 'SM2':
            para_name_out = 'Soil_Moisture_(10~40cm)'
        elif para_name == 'SM3':
            para_name_out = 'Soil_Moisture_(40~100cm)'
        elif para_name == 'SM4':
            para_name_out = 'Soil_Moisture_(100~200cm)'
        time_index = layer.find('M_')
        title_time = layer[time_index + 2: time_index + 12]
        title_str = 'Hourly_HRLDAS_Forecast_' + para_name_out + '_' + title_time + '\n(predicted_at_' + folder + ')'
        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }

        file_path = '/home/hzhao/data/output/forecasting/' + folder + '/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_hourly/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        convert_file = temp_path + str(x) + '_convert.tif'
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        PDF_name = temp_path + str(x) + 'output.pdf'
        if os.path.exists(ori_file):
            #convert the file from nc to netcdf
            img_convert.UCARnc2tif_HRLDAS_ANA(ori_file, para_name, convert_file)
            #clip the image
            imgD_process.img_reproject(inpath=convert_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            # mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file
            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            if 'ET' in para_name:
                PDF_gen.ET_hourly_pdf(statis_resample_file, PDF_name, title_str)
            elif 'SM' in para_name:
                PDF_gen.SM_hourly_pdf(statis_resample_file, PDF_name, title_str)
            #download
            response = make_response(send_file(PDF_name))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(PDF_name)

            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/CountyID_PDF_Hourly_HRLDAS_FCST', methods=['GET','POST'])
def get_CountyID_PDF_Hourly_HRLDAS_FCST():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])

        folder = str(data.foldername.values[0])
        layer = data.layername.values[0]
        para_name = data.paraname.values[0]
        crop_only = data.crop_only.values[0]
        # get the output title
        if para_name == 'ET':
            para_name_out = 'ET'
        elif para_name == 'SM1':
            para_name_out = 'Soil_Moisture_(0~10cm)'
        elif para_name == 'SM2':
            para_name_out = 'Soil_Moisture_(10~40cm)'
        elif para_name == 'SM3':
            para_name_out = 'Soil_Moisture_(40~100cm)'
        elif para_name == 'SM4':
            para_name_out = 'Soil_Moisture_(100~200cm)'
        time_index = layer.find('M_')
        title_time = layer[time_index + 2: time_index + 12]
        title_str = 'Hourly_HRLDAS_Foracast_' + para_name_out + '_' + title_time + '\n(predicted_at_' + folder + ')'
        #generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)

        file_path = '/home/hzhao/data/output/forecasting/' + folder + '/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_hourly/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        convert_file = temp_path + str(x) + '_convert.tif'
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        PDF_name = temp_path + str(x) + 'output.pdf'
        if os.path.exists(ori_file):
            #convert the file from nc to netcdf
            img_convert.UCARnc2tif_HRLDAS_ANA(ori_file, para_name, convert_file)
            #clip the image
            imgD_process.img_reproject(inpath=convert_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            # mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            if 'ET' in para_name:
                PDF_gen.ET_hourly_pdf(statis_resample_file, PDF_name, title_str)
            elif 'SM' in para_name:
                PDF_gen.SM_hourly_pdf(statis_resample_file, PDF_name, title_str)
            #download
            response = make_response(send_file(PDF_name))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(PDF_name)

            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

# HRLDAS_ANA FCST profile.
@app.route('/profile_Hourly_HRLDAS_FCST', methods=['GET','POST'])
def get_profile_Hourly_HRLDAS_FSCT():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        start_time = str(data.starttime.values[0])
        end_time = str(data.endtime.values[0])
        folder_name = str(data.foldername.values[0])
        para_name = data.paraname.values[0]
        pixel_number = len(lons)

        file_path = '/home/hzhao/data/output/forecasting/' + folder_name + '/'
        #temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        #cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_files = glob.glob(file_path + '*')
        ori_files.sort()
        file_start = file_path + 'M_' + start_time + '.LDASOUT_DOMAIN1'
        file_end = file_path + 'M_' + end_time + '.LDASOUT_DOMAIN1'
        if file_start not in ori_files:
            file_start = ori_files[0]
        if file_end not in ori_files:
            file_end = ori_files[-1]
        start_index = ori_files.index(file_start)
        end_index = ori_files.index(file_end)

        #array to record the output data
        data_read = []
        #list to record the time
        time_list = []
        cycle_count = 0

        for i in range (start_index, end_index + 1):
            #get the time from filename and add the time to time list
            temp_file = ori_files[i]
            name_index = temp_file.index('.LDASOUT_DOMAIN1')
            temp_time = temp_file[name_index-10:name_index]
            time_list.append(temp_time)
            #read the data and add data to data_read array
            if para_name == 'ET':
                temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'QFX')
                data_read = np.r_[data_read,temp_value]
            else:
                temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'SOIL_M')
                if para_name == 'SM1':
                    data_read = np.r_[data_read, temp_value[:, 0]]
                elif para_name == 'SM2':
                    data_read = np.r_[data_read, temp_value[:, 1]]
                elif para_name == 'SM3':
                    data_read = np.r_[data_read, temp_value[:, 2]]
                elif para_name == 'SM4':
                    data_read = np.r_[data_read, temp_value[:, 3]]

            cycle_count = cycle_count + 1

        #convert the array as 2D array
        data_read = data_read.reshape(cycle_count, pixel_number)
        #generate df based on time
        time_x = {'time': time_list}
        df = pd.DataFrame(time_x)

        #add puxel values to the df
        for pixel_index in range(0,pixel_number):
            tmp_pixel_str = 'pixel_' + str(pixel_index + 1)
            df[tmp_pixel_str] = data_read[:,pixel_index]

        return df.to_csv(index = False)
    except:
        return 'error occur'

# HRLDAS_ANA FCST profile.
@app.route('/profile_Hourly_HRLDAS_FCST_year', methods=['GET','POST'])
def get_profile_Hourly_HRLDAS_FSCT_year():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        # year = str(data.year.values[0])
        lons = list(map(float, data.longitude.values[0]))
        lats = list(map(float, data.latitude.values[0]))
        start_time = str(data.starttime.values[0])
        end_time = str(data.endtime.values[0])
        hour = str(data.hour.values[0])
        # pixel_number = len(lons)
        file_path = '/home/phao/Watersmart_2020/use/GFS/HRLDAS_ori/'
        # temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        # cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_files = glob.glob(file_path + '*16.LDASOUT*')
        ori_files.sort()
        file_start = file_path + 'M_' + start_time + '16.LDASOUT_DOMAIN1'
        file_end = file_path + 'M_' + end_time + '16.LDASOUT_DOMAIN1'
        if file_start not in ori_files:
            file_start = ori_files[0]
        if file_end not in ori_files:
            file_end = ori_files[-1]
        start_index = ori_files.index(file_start)
        end_index = ori_files.index(file_end)

        # array to record the output data
        ET_read = []
        SM1_read = []
        SM2_read = []
        SM3_read = []
        SM4_read = []
        # list to record the time
        time_list = []
        cycle_count = 0
        for i in range(start_index, end_index + 1):
            # get the time from filename and add the time to time list
            temp_file = ori_files[i]
            name_index = temp_file.index('.LDASOUT_DOMAIN1')
            temp_time = temp_file[name_index - 10:name_index]
            time_list.append(temp_time)
            # read the data and add data to data_read array
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'QFX')
            ET_read = np.r_[ET_read, temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'SOIL_M')
            SM1_read = np.r_[SM1_read, temp_value[:, 0]]
            SM2_read = np.r_[SM2_read, temp_value[:, 1]]
            SM3_read = np.r_[SM3_read, temp_value[:, 2]]
            SM4_read = np.r_[SM4_read, temp_value[:, 3]]
            cycle_count = cycle_count + 1
        # generate df based on time
        time_x = {'time': time_list}
        df = pd.DataFrame(time_x)
        df["ET"] = ET_read
        df["SM1"] = SM1_read
        df["SM2"] = SM2_read
        df["SM3"] = SM3_read
        df["SM4"] = SM4_read
        return df.to_csv(index = False)
    except:
        return 'error occur'

# HRLDAS_ANA profile all.
@app.route('/profile_Hourly_HRLDAS_FCST_all', methods=['GET','POST'])
def get_profile_Hourly_HRLDAS_FCST_all():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        start_time = str(data.starttime.values[0])
        end_time = str(data.endtime.values[0])
        folder_name = str(data.foldername.values[0])
        #para_name = data.paraname.values[0]
        pixel_number = len(lons)
        para_list = ['ET', 'SM1','SM2','SM3','SM4']
        time_list = []

        for para in para_list:
            url_in = 'http://geobrain.csiss.gmu.edu/et/profile_Hourly_HRLDAS_FCST'
            json_in = [{"longitude": [str(lons[0])], "latitude": [str(lats[0])], "starttime": start_time, "endtime": end_time, "paraname": para, "foldername": folder_name}]
            #return_body = requests.post(url = url_in, json = json_in)
            return_content = requests.get(url=url_in, json=json_in).content
            data_temp = pd.read_csv(io.StringIO(return_content.decode('utf-8')))
            size_time = data_temp['time'].shape[0]
            if len(time_list) == 0:
                #time_list = np.empty([size_time,])
                time_list = data_temp['time'].to_list()
                time_x = {'time': time_list}
                df = pd.DataFrame(time_x)
            #add the column to the df
            df[para] = data_temp['pixel_1']
        #output df as csv
        return df.to_csv(index = False)
    except:
        return 'error occur'

# Hourly_HRLDAS_FCST profile reduced version
@app.route('/profile_Hourly_HRLDAS_FCST_allR', methods=['GET','POST'])
def get_profile_Hourly_HRLDAS_FCST_allR():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        start_time = str(data.starttime.values[0])
        end_time = str(data.endtime.values[0])
        folder_name = str(data.foldername.values[0])
        para_list = ['ET', 'SM1','SM2','SM3','SM4']

        file_path = '/home/hzhao/data/output/forecasting/' + folder_name + '/'
        ori_files = glob.glob(file_path + '*' + '.LDASOUT_DOMAIN1')
        ori_files.sort()
        file_start = file_path + 'M_' + start_time + '.LDASOUT_DOMAIN1'
        file_end = file_path + 'M_' + end_time + '.LDASOUT_DOMAIN1'
        if file_start not in ori_files:
            file_start = ori_files[0]
        if file_end not in ori_files:
            file_end = ori_files[-1]
        start_index = ori_files.index(file_start)
        end_index = ori_files.index(file_end)

        #array to record the output data
        data_ET = []
        data_SM1 = []
        data_SM2 = []
        data_SM3 = []
        data_SM4 = []
        #list to record the time
        time_list = []
        cycle_count = 0

        #get the reduced index of the files
        list_index = list(range(start_index, end_index+1))
        order_index = list(range(0,len(list_index)))
        if len(list_index) < 120:
            fin_index = order_index
        else:
            cycle = int(len(order_index)/120)
            residue = len(order_index) - cycle * 120
            list_p = order_index[0:(cycle + 1) * residue]
            list_q = order_index[(cycle + 1) * residue:len(order_index)]
            if list_p==[]:
                pre_index=[]
            else:
                array_p = np.reshape(list_p, (residue, int(len(list_p) / residue)))
                pre_index = array_p[:, 0]
            array_q = np.reshape(list_q, (120 - residue, int(len(list_q) / (120 - residue))))
            #pre_index = array_p[:,0]
            lat_index = array_q[:,0]
            fin_index = np.r_[pre_index, lat_index]
            if fin_index[len(fin_index)-1] != order_index[len(list_index)-1]:
                fin_index = np.r_[fin_index, order_index[len(list_index)-1]]

        for i in fin_index:
            #get the time from filename and add the time to time list
            file_index = list_index[int(i)]
            temp_file = ori_files[file_index]
            name_index = temp_file.index('.LDASOUT_DOMAIN1')
            temp_time = temp_file[name_index-10:name_index]
            time_list.append(temp_time)
            #read the data and add data to data_read array
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'QFX')
            data_ET = np.r_[data_ET,temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'SOIL_M')
            data_SM1 = np.r_[data_SM1, temp_value[:, 0]]
            data_SM2 = np.r_[data_SM2, temp_value[:, 1]]
            data_SM3 = np.r_[data_SM3, temp_value[:, 2]]
            data_SM4 = np.r_[data_SM4, temp_value[:, 3]]

        # generate df based on time
        time_x = {'time': time_list}
        df = pd.DataFrame(time_x)
        df["ET"] = data_ET
        df["SM1"] = data_SM1
        df["SM2"] = data_SM2
        df["SM3"] = data_SM3
        df["SM4"] = data_SM4

        return df.to_csv(index = False)
    except:
        return 'error occur'

# HRLDAS_FCST profile of certain hour.
@app.route('/profile_Hourly_HRLDAS_FCST_CH', methods=['GET','POST'])
def get_profile_Hourly_HRLDAS_FCST_CH():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        start_time = str(data.starttime.values[0])
        end_time = str(data.endtime.values[0])
        folder_name = str(data.foldername.values[0])
        para_list = ['ET', 'SM1', 'SM2', 'SM3', 'SM4']
        para_number = len(para_list)
        hour = str(data.hour.values[0]).zfill(2)
        pixel_number = len(lons)

        file_path = '/home/hzhao/data/output/forecasting/' + folder_name + '/'
        #temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        #cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_files = glob.glob(file_path + '*'+ hour + '.LDASOUT_DOMAIN1')
        ori_files.sort()
        file_start = file_path + 'M_' + start_time + hour + '.LDASOUT_DOMAIN1'
        file_end = file_path + 'M_' + end_time+ hour + '.LDASOUT_DOMAIN1'
        if file_start not in ori_files:
            file_start = ori_files[0]
        if file_end not in ori_files:
            file_end = ori_files[-1]
        start_index = ori_files.index(file_start)
        end_index = ori_files.index(file_end)

        #array to record the output data
        data_ET = []
        data_SM1 = []
        data_SM2 = []
        data_SM3 = []
        data_SM4 = []
        #list to record the time
        time_list = []
        cycle_count = 0

        for i in range (start_index, end_index + 1):
            #get the time from filename and add the time to time list
            temp_file = ori_files[i]
            name_index = temp_file.index('.LDASOUT_DOMAIN1')
            temp_time = temp_file[name_index-10:name_index]
            time_list.append(temp_time)
            #read the data and add data to data_read array
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'QFX')
            data_ET = np.r_[data_ET,temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'SOIL_M')
            data_SM1 = np.r_[data_SM1, temp_value[:, 0]]
            data_SM2 = np.r_[data_SM2, temp_value[:, 1]]
            data_SM3 = np.r_[data_SM3, temp_value[:, 2]]
            data_SM4 = np.r_[data_SM4, temp_value[:, 3]]
            cycle_count = cycle_count + 1

        # generate df based on time
        time_x = {'time': time_list}
        df = pd.DataFrame(time_x)
        df["ET"] = data_ET
        df["SM1"] = data_SM1
        df["SM2"] = data_SM2
        df["SM3"] = data_SM3
        df["SM4"] = data_SM4

        return df.to_csv(index = False)
    except:
        return 'error occur'

# hourly statistics of HRLDAS NWM input.
@app.route('/polygon_histogram_statistics_Hourly_NWM', methods=['GET','POST'])
def get_polygon_statistics_Hourly_NWM():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        layer = data.layername.values[0]
        para_name = data.paraname.values[0]
        min_value = float(data.minValue.values[0])
        max_value = float(data.maxValue.values[0])
        step_num = int(data.step_num.values[0])
        crop_only = data.crop_only.values[0]

        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }

        file_path = '/home/mbarlage/data/LDASIN/analysis/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_hourly/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        # get the folder name from the layername
        #foldername = layername2DOYH(layer)
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        convert_file = temp_path + str(x) + '_convert.tif'
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'

        if os.path.exists(ori_file):
            #convert the file from nc to netcdf
            img_convert.UCARnc2tif_HRLDAS_NWM(ori_file, para_name, convert_file)
            #clip the image
            imgD_process.img_reproject(inpath=convert_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            # mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #statistics
            m = imgD_process.img_statistics(statis_resample_file, min_value, max_value, step_num)
            pixel_num_list = list(map(int, m["pixels"].values))
            area_list = [i * 61.78 for i in pixel_num_list]
            m["arceage"] = area_list
            #remove the tif files in the temp folder
            tif_names = glob.glob(temp_path + str(x) + '*.tif')
            for file in tif_names:
                os.remove(file)
            return m.to_csv()
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/CountyID_histogram_statistics_Hourly_NWM', methods=['GET','POST'])
def get_CountyID_statistics_Hourly_NWM():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])

        layer = data.layername.values[0]
        para_name = data.paraname.values[0]
        min_value = float(data.minValue.values[0])
        max_value = float(data.maxValue.values[0])
        step_num = int(data.step_num.values[0])
        crop_only = data.crop_only.values[0]

        #generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)

        file_path = '/home/mbarlage/data/LDASIN/analysis/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_hourly/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        # get the folder name from the layername
        #foldername = layername2DOYH(layer)
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        convert_file = temp_path + str(x) + '_convert.tif'
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'

        if os.path.exists(ori_file):
            #convert the file from nc to netcdf
            img_convert.UCARnc2tif_HRLDAS_NWM(ori_file, para_name, convert_file)
            #clip the image
            imgD_process.img_reproject(inpath=convert_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            # mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)

            #statistics
            m = imgD_process.img_statistics(statis_resample_file, min_value, max_value, step_num)
            pixel_num_list = list(map(int, m["pixels"].values))
            area_list = [i * 61.78 for i in pixel_num_list]
            m["arceage"] = area_list
            #remove the tif files in the temp folder
            tif_names = glob.glob(temp_path + str(x) + '*.tif')
            for file in tif_names:
                os.remove(file)
            return m.to_csv()
        else:
            return 'file not exist'
    except:
        return 'error occur'

# hourly statistics of HRLDAS NWM input.
@app.route('/polygon_download_Hourly_NWM', methods=['GET','POST'])
def get_polygon_download_Hourly_NWM():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        layer = data.layername.values[0]
        para_name = data.paraname.values[0]
        crop_only = data.crop_only.values[0]

        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }

        file_path = '/home/mbarlage/data/LDASIN/analysis/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_hourly/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        # get the folder name from the layername
        #foldername = layername2DOYH(layer)
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        convert_file = temp_path + str(x) + '_convert.tif'
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'

        if os.path.exists(ori_file):
            #convert the file from nc to netcdf
            img_convert.UCARnc2tif_HRLDAS_NWM(ori_file, para_name, convert_file)
            #clip the image
            imgD_process.img_reproject(inpath=convert_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            # mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)

            #download
            response = make_response(send_file(statis_resample_file))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(statis_resample_file)

            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/CountyID_download_Hourly_NWM', methods=['GET','POST'])
def get_CountyID_download_Hourly_NWM():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])

        layer = data.layername.values[0]
        para_name = data.paraname.values[0]
        crop_only = data.crop_only.values[0]

        #generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)

        file_path = '/home/mbarlage/data/LDASIN/analysis/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_hourly/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        # get the folder name from the layername
        #foldername = layername2DOYH(layer)
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        convert_file = temp_path + str(x) + '_convert.tif'
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'

        if os.path.exists(ori_file):
            #convert the file from nc to netcdf
            img_convert.UCARnc2tif_HRLDAS_NWM(ori_file, para_name, convert_file)
            #clip the image
            imgD_process.img_reproject(inpath=convert_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            # mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)

            #download
            response = make_response(send_file(statis_resample_file))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(statis_resample_file)

            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

# hourly statistics of HRLDAS NWM input.
@app.route('/polygon_PDF_Hourly_NWM', methods=['GET','POST'])
def get_PDF_download_Hourly_NWM():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        layer = data.layername.values[0]
        para_name = data.paraname.values[0]
        crop_only = data.crop_only.values[0]
        # get the output title
        if para_name == 'lwdown_nwm':
            para_name_out = 'Long-wave_Radiation_Flux'
        elif para_name == 'swdown_nwm':
            para_name_out = 'Short-wave_Radiation_Flux'
        elif para_name ==  'psfc_nwm':
            para_name_out = 'Surface_Pressure'
        elif para_name == 'q2d_nwm':
            para_name_out = 'Specific_Humidity'
        elif para_name == 'rainrate_nwm':
            para_name_out = 'Precipitation_Rate'
        elif para_name == 't2d_nwm':
            para_name_out = 'Air_Temperature'
        elif para_name == 'u2d_nwm':
            para_name_out = 'Wind_Speed_(U-component)'
        elif para_name == 'v2d_nwm':
            para_name_out = 'Wind_Speed_(U-component)'
        #time_index = layer.find('M_')
        title_time = layer[0: 10]
        title_str = 'Hourly_NWM_' + para_name_out + '_' + title_time
        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }

        file_path = '/home/mbarlage/data/LDASIN/analysis/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_hourly/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        # get the folder name from the layername
        #foldername = layername2DOYH(layer)
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        convert_file = temp_path + str(x) + '_convert.tif'
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        PDF_name = temp_path + str(x) + 'output.pdf'
        if os.path.exists(ori_file):
            #convert the file from nc to netcdf
            img_convert.UCARnc2tif_HRLDAS_NWM(ori_file, para_name, convert_file)
            #clip the image
            imgD_process.img_reproject(inpath=convert_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            # mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            if 'wdown' in para_name:
                PDF_gen.Radiation_flux_hourly_pdf(statis_resample_file, PDF_name, title_str)
            elif 'u2d' in para_name or 'v2d' in para_name:
                PDF_gen.Wind_speed_hourly_pdf(statis_resample_file, PDF_name, title_str)
            elif 'psfc' in para_name:
                PDF_gen.Surface_Pressure_hourly_pdf(statis_resample_file, PDF_name, title_str)
            elif 'q2d' in para_name:
                PDF_gen.Humidity_hourly_pdf(statis_resample_file, PDF_name, title_str)
            elif 't2d' in para_name:
                PDF_gen.Air_temperature_hourly_pdf(statis_resample_file, PDF_name, title_str)
            elif 'rainrate' in para_name:
                PDF_gen.PREP_hourly_pdf(statis_resample_file, PDF_name, title_str)
            #download
            response = make_response(send_file(PDF_name))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(PDF_name)

            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/CountyID_PDF_Hourly_NWM', methods=['GET','POST'])
def get_CountyID_PDF_Hourly_NWM():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])

        layer = data.layername.values[0]
        para_name = data.paraname.values[0]
        crop_only = data.crop_only.values[0]
        # get the output title
        if para_name == 'lwdown_nwm':
            para_name_out = 'Long-wave_Radiation_Flux'
        elif para_name == 'swdown_nwm':
            para_name_out = 'Short-wave_Radiation_Flux'
        elif para_name == 'psfc_nwm':
            para_name_out = 'Surface_Pressure'
        elif para_name == 'q2d_nwm':
            para_name_out = 'Specific_Humidity'
        elif para_name == 'rainrate_nwm':
            para_name_out = 'Precipitation_ Rate'
        elif para_name == 't2d_nwm':
            para_name_out = 'Air_Temperature'
        elif para_name == 'u2d_nwm':
            para_name_out = 'Wind_Speed_(U-component)'
        elif para_name == 'v2d_nwm':
            para_name_out = 'Wind_Speed_(U-component)'
        # time_index = layer.find('M_')
        title_time = layer[0: 10]
        title_str = 'Hourly_NWM_' + para_name_out + '_' + title_time
        #generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)

        file_path = '/home/mbarlage/data/LDASIN/analysis/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_hourly/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        # get the folder name from the layername
        #foldername = layername2DOYH(layer)
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        convert_file = temp_path + str(x) + '_convert.tif'
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        PDF_name = temp_path + str(x) + 'output.pdf'
        if os.path.exists(ori_file):
            #convert the file from nc to netcdf
            img_convert.UCARnc2tif_HRLDAS_NWM(ori_file, para_name, convert_file)
            #clip the image
            imgD_process.img_reproject(inpath=convert_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            # mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            if 'wdown' in para_name:
                PDF_gen.Radiation_flux_hourly_pdf(statis_resample_file, PDF_name, title_str)
            elif 'u2d' in para_name or 'v2d' in para_name:
                PDF_gen.Wind_speed_hourly_pdf(statis_resample_file, PDF_name, title_str)
            elif 'psfc' in para_name:
                PDF_gen.Surface_Pressure_hourly_pdf(statis_resample_file, PDF_name, title_str)
            elif 'q2d' in para_name:
                PDF_gen.Humidity_hourly_pdf(statis_resample_file, PDF_name, title_str)
            elif 't2d' in para_name:
                PDF_gen.Air_temperature_hourly_pdf(statis_resample_file, PDF_name, title_str)
            elif 'rainrate' in para_name:
                PDF_gen.PREP_hourly_pdf(statis_resample_file, PDF_name, title_str)
            #download
            response = make_response(send_file(PDF_name))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(PDF_name)
            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

# NWM profile.
@app.route('/profile_Hourly_NWM', methods=['GET','POST'])
def get_profile_Hourly_NWM():

    data_json = request.get_json()
    data_str = json.dumps(data_json)
    data = pd.read_json(data_str)

    #year = str(data.year.values[0])
    lons = list(map(float,data.longitude.values[0]))
    lats = list(map(float,data.latitude.values[0]))
    start_time = str(data.starttime.values[0])
    end_time = str(data.endtime.values[0])
    para_name = data.paraname.values[0]
    pixel_number = len(lons)

    file_path = '/home/mbarlage/data/LDASIN/analysis/'
    #temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
    #cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
    ori_files = glob.glob(file_path + '*')
    ori_files.sort()
    file_start = file_path + start_time + '.LDASIN_DOMAIN1'
    file_end = file_path + end_time + '.LDASIN_DOMAIN1'
    if file_start not in ori_files:
        file_start = ori_files[0]
    if file_end not in ori_files:
        file_end = ori_files[-1]
    start_index = ori_files.index(file_start)
    end_index = ori_files.index(file_end)

    #array to record the output data
    data_read = []
    #list to record the time
    time_list = []
    cycle_count = 0

    for i in range (start_index, end_index + 1):
        #get the time from filename and add the time to time list
        temp_file = ori_files[i]
        name_index = temp_file.index('.LDASIN_DOMAIN1')
        temp_time = temp_file[name_index-10:name_index]
        time_list.append(temp_time)
        #read the data and add data to data_read array
        temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, para_name)
        data_read = np.r_[data_read,temp_value]

        cycle_count = cycle_count + 1

    #convert the array as 2D array
    data_read = data_read.reshape(cycle_count, pixel_number)
    #generate df based on time
    time_x = {'time': time_list}
    df = pd.DataFrame(time_x)

    #add puxel values to the df
    for pixel_index in range(0,pixel_number):
        tmp_pixel_str = 'pixel_' + str(pixel_index + 1)
        df[tmp_pixel_str] = data_read[:,pixel_index]

    return df.to_csv(index = False)

# NWM profile all.
@app.route('/profile_hourly_NWM_all', methods=['GET','POST'])
def get_profile_Hourly_NWM_all():

    data_json = request.get_json()
    data_str = json.dumps(data_json)
    data = pd.read_json(data_str)

    #year = str(data.year.values[0])
    lons = list(map(float,data.longitude.values[0]))
    lats = list(map(float,data.latitude.values[0]))
    start_time = str(data.starttime.values[0])
    end_time = str(data.endtime.values[0])
    #para_name = data.paraname.values[0]
    pixel_number = len(lons)
    para_list = ['swdown_nwm', 'lwdown_nwm','psfc_nwm','rainrate_nwm','t2d_nwm','u2d_nwm','v2d_nwm','q2d_nwm']
    time_list = []

    for para in para_list:
        url_in = 'http://geobrain.csiss.gmu.edu/et/profile_Hourly_NWM'
        json_in = [{"longitude":[str(lons[0])],"latitude":[str(lats[0])],"starttime":start_time,"endtime":end_time,"paraname":para}]
        #return_body = requests.post(url = url_in, json = json_in)
        return_content = requests.get(url=url_in, json=json_in).content
        data_temp = pd.read_csv(io.StringIO(return_content.decode('utf-8')))
        size_time = data_temp['time'].shape[0]
        if len(time_list) == 0:
            #time_list = np.empty([size_time,])
            time_list = data_temp['time'].to_list()
            time_x = {'time': time_list}
            df = pd.DataFrame(time_x)
        #add the column to the df
        df[para] = data_temp['pixel_1']
    #output df as csv
    return df.to_csv(index = False)

# NWM profile of certain hour reduced version
@app.route('/profile_hourly_NWM_allR', methods=['GET','POST'])
def get_profile_Hourly_NWM_allR():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        start_time = str(data.starttime.values[0])
        end_time = str(data.endtime.values[0])
        para_list = ['swdown_nwm', 'lwdown_nwm','psfc_nwm','rainrate_nwm','t2d_nwm','u2d_nwm','v2d_nwm','q2d_nwm']
        para_number = len(para_list)
        #hour = str(data.hour.values[0]).zfill(2)
        pixel_number = len(lons)

        file_path = '/home/mbarlage/data/LDASIN/analysis/'
        #temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        #cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_files = glob.glob(file_path + '*' + '.LDASIN_DOMAIN1')
        ori_files.sort()
        file_start = file_path + start_time + '.LDASIN_DOMAIN1'
        file_end = file_path + end_time + '.LDASIN_DOMAIN1'
        if file_start not in ori_files:
            file_start = ori_files[0]
        if file_end not in ori_files:
            file_end = ori_files[-1]
        start_index = ori_files.index(file_start)
        end_index = ori_files.index(file_end)

        #array to record the output data
        data_swdown = []
        data_lwdown = []
        data_psfc = []
        data_rain = []
        data_t2d = []
        data_u2d = []
        data_v2d = []
        data_q2d = []
        #list to record the time
        time_list = []
        cycle_count = 0

        #get the reduced index of the files
        list_index = list(range(start_index, end_index+1))
        order_index = list(range(0,len(list_index)))
        if len(list_index) < 50:
            fin_index = order_index
        else:
            cycle = int(len(order_index)/50)
            residue = len(order_index) - cycle * 50
            list_p = order_index[0:(cycle + 1) * residue]
            list_q = order_index[(cycle + 1) * residue:len(order_index)]
            if list_p==[]:
                pre_index=[]
            else:
                array_p = np.reshape(list_p, (residue, int(len(list_p) / residue)))
                pre_index = array_p[:, 0]
            array_q = np.reshape(list_q, (50 - residue, int(len(list_q) / (50 - residue))))
            #pre_index = array_p[:,0]
            lat_index = array_q[:,0]
            fin_index = np.r_[pre_index, lat_index]
            if fin_index[len(fin_index)-1] != order_index[len(list_index)-1]:
                fin_index = np.r_[fin_index, order_index[len(list_index)-1]]

        for i in fin_index:
            #get the time from filename and add the time to time list
            file_index = list_index[int(i)]
            temp_file = ori_files[file_index]
            name_index = temp_file.index('.LDASIN_DOMAIN1')
            temp_time = temp_file[name_index-10:name_index]
            time_list.append(temp_time)
            #read the data and add data to data_read array
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'swdown_nwm')
            data_swdown = np.r_[data_swdown,temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'lwdown_nwm')
            data_lwdown = np.r_[data_lwdown, temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'psfc_nwm')
            data_psfc = np.r_[data_psfc, temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'rainrate_nwm')
            data_rain = np.r_[data_rain, temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 't2d_nwm')
            data_t2d = np.r_[data_t2d, temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'u2d_nwm')
            data_u2d = np.r_[data_u2d, temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'v2d_nwm')
            data_v2d = np.r_[data_v2d, temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'q2d_nwm')
            data_q2d = np.r_[data_q2d, temp_value]
            cycle_count = cycle_count + 1

        # generate df based on time
        time_x = {'time': time_list}
        df = pd.DataFrame(time_x)
        df["swdown"] = data_swdown
        df["lwdown"] = data_lwdown
        df["psfc"] = data_psfc
        df["rain"] = data_rain
        df["t2d"] = data_t2d
        df["u2d"] = data_u2d
        df["v2d"] = data_v2d
        df["q2d"] = data_q2d

        return df.to_csv(index = False)
    except:
        return 'error occur'

# NWM profile of certain hour.
@app.route('/profile_Hourly_NWM_CH', methods=['GET','POST'])
def get_profile_Hourly_NWM_CH():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        start_time = str(data.starttime.values[0])
        end_time = str(data.endtime.values[0])
        para_list = ['swdown_nwm', 'lwdown_nwm','psfc_nwm','rainrate_nwm','t2d_nwm','u2d_nwm','v2d_nwm','q2d_nwm']
        para_number = len(para_list)
        hour = str(data.hour.values[0]).zfill(2)
        pixel_number = len(lons)

        file_path = '/home/mbarlage/data/LDASIN/analysis/'
        #temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        #cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_files = glob.glob(file_path + '*'+ hour + '.LDASIN_DOMAIN1')
        ori_files.sort()
        file_start = file_path + start_time + hour + '.LDASIN_DOMAIN1'
        file_end = file_path + end_time + hour + '.LDASIN_DOMAIN1'
        if file_start not in ori_files:
            file_start = ori_files[0]
        if file_end not in ori_files:
            file_end = ori_files[-1]
        start_index = ori_files.index(file_start)
        end_index = ori_files.index(file_end)

        #array to record the output data
        data_swdown = []
        data_lwdown = []
        data_psfc = []
        data_rain = []
        data_t2d = []
        data_u2d = []
        data_v2d = []
        data_q2d = []
        #list to record the time
        time_list = []
        cycle_count = 0

        for i in range (start_index, end_index + 1):
            #get the time from filename and add the time to time list
            temp_file = ori_files[i]
            name_index = temp_file.index('.LDASIN_DOMAIN1')
            temp_time = temp_file[name_index-10:name_index]
            time_list.append(temp_time)
            #read the data and add data to data_read array
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'swdown_nwm')
            data_swdown = np.r_[data_swdown,temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'lwdown_nwm')
            data_lwdown = np.r_[data_lwdown, temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'psfc_nwm')
            data_psfc = np.r_[data_psfc, temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'rainrate_nwm')
            data_rain = np.r_[data_rain, temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 't2d_nwm')
            data_t2d = np.r_[data_t2d, temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'u2d_nwm')
            data_u2d = np.r_[data_u2d, temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'v2d_nwm')
            data_v2d = np.r_[data_v2d, temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'q2d_nwm')
            data_q2d = np.r_[data_q2d, temp_value]
            cycle_count = cycle_count + 1

        # generate df based on time
        time_x = {'time': time_list}
        df = pd.DataFrame(time_x)
        df["swdown"] = data_swdown
        df["lwdown"] = data_lwdown
        df["psfc"] = data_psfc
        df["rain"] = data_rain
        df["t2d"] = data_t2d
        df["u2d"] = data_u2d
        df["v2d"] = data_v2d
        df["q2d"] = data_q2d

        return df.to_csv(index = False)
    except:
        return 'error occur'

# NWM profile of certain hour reduced version
@app.route('/profile_Hourly_NWM_CHR', methods=['GET','POST'])
def get_profile_Hourly_NWM_CHR():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        start_time = str(data.starttime.values[0])
        end_time = str(data.endtime.values[0])
        para_list = ['swdown_nwm', 'lwdown_nwm','psfc_nwm','rainrate_nwm','t2d_nwm','u2d_nwm','v2d_nwm','q2d_nwm']
        para_number = len(para_list)
        hour = str(data.hour.values[0]).zfill(2)
        pixel_number = len(lons)

        file_path = '/home/mbarlage/data/LDASIN/analysis/'
        #temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        #cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_files = glob.glob(file_path + '*'+ hour + '.LDASIN_DOMAIN1')
        ori_files.sort()
        file_start = file_path + start_time + hour + '.LDASIN_DOMAIN1'
        file_end = file_path + end_time + hour + '.LDASIN_DOMAIN1'
        if file_start not in ori_files:
            file_start = ori_files[0]
        if file_end not in ori_files:
            file_end = ori_files[-1]
        start_index = ori_files.index(file_start)
        end_index = ori_files.index(file_end)

        #array to record the output data
        data_swdown = []
        data_lwdown = []
        data_psfc = []
        data_rain = []
        data_t2d = []
        data_u2d = []
        data_v2d = []
        data_q2d = []
        #list to record the time
        time_list = []
        cycle_count = 0

        #get the reduced index of the files
        list_index = list(range(start_index, end_index+1))
        order_index = list(range(0,len(list_index)))
        if len(list_index) < 50:
            fin_index = order_index
        else:
            cycle = int(len(order_index)/50)
            residue = len(order_index) - cycle * 50
            list_p = order_index[0:(cycle + 1) * residue]
            list_q = order_index[(cycle + 1) * residue:len(order_index)]
            if list_p==[]:
                pre_index=[]
            else:
                array_p = np.reshape(list_p, (residue, int(len(list_p) / residue)))
                pre_index = array_p[:, 0]
            array_q = np.reshape(list_q, (50 - residue, int(len(list_q) / (50 - residue))))
            #pre_index = array_p[:,0]
            lat_index = array_q[:,0]
            fin_index = np.r_[pre_index, lat_index]
            if fin_index[len(fin_index)-1] != order_index[len(list_index)-1]:
                fin_index = np.r_[fin_index, order_index[len(list_index)-1]]

        for i in fin_index:
            #get the time from filename and add the time to time list
            file_index = list_index[int(i)]
            temp_file = ori_files[file_index]
            name_index = temp_file.index('.LDASIN_DOMAIN1')
            temp_time = temp_file[name_index-10:name_index]
            time_list.append(temp_time)
            #read the data and add data to data_read array
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'swdown_nwm')
            data_swdown = np.r_[data_swdown,temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'lwdown_nwm')
            data_lwdown = np.r_[data_lwdown, temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'psfc_nwm')
            data_psfc = np.r_[data_psfc, temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'rainrate_nwm')
            data_rain = np.r_[data_rain, temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 't2d_nwm')
            data_t2d = np.r_[data_t2d, temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'u2d_nwm')
            data_u2d = np.r_[data_u2d, temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'v2d_nwm')
            data_v2d = np.r_[data_v2d, temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'q2d_nwm')
            data_q2d = np.r_[data_q2d, temp_value]
            cycle_count = cycle_count + 1

        # generate df based on time
        time_x = {'time': time_list}
        df = pd.DataFrame(time_x)
        df["swdown"] = data_swdown
        df["lwdown"] = data_lwdown
        df["psfc"] = data_psfc
        df["rain"] = data_rain
        df["t2d"] = data_t2d
        df["u2d"] = data_u2d
        df["v2d"] = data_v2d
        df["q2d"] = data_q2d

        return df.to_csv(index = False)
    except:
        return 'error occur'

# hourly statistics of HRLDAS GFS input.
@app.route('/polygon_histogram_statistics_Hourly_GFS', methods=['GET','POST'])
def get_polygon_statistics_Hourly_GFS():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        folder = str(data.foldername.values[0])
        layer = data.layername.values[0]
        para_name = data.paraname.values[0]
        min_value = float(data.minValue.values[0])
        max_value = float(data.maxValue.values[0])
        step_num = int(data.step_num.values[0])
        crop_only = data.crop_only.values[0]

        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }

        file_path = '/home/mbarlage/data/LDASIN/GFS/' + folder + '/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_hourly/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        # get the folder name from the layername
        #foldername = layername2DOYH(layer)
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        convert_file = temp_path + str(x) + '_convert.tif'
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'

        if os.path.exists(ori_file):
            #convert the file from nc to netcdf
            img_convert.UCARnc2tif_HRLDAS_GFS(ori_file, para_name, convert_file)
            #clip the image
            imgD_process.img_reproject(inpath=convert_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            # mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)

            #statistics
            m = imgD_process.img_statistics(statis_resample_file, min_value, max_value, step_num)
            pixel_num_list = list(map(int, m["pixels"].values))
            area_list = [i * 61.78 for i in pixel_num_list]
            m["arceage"] = area_list
            #remove the tif files in the temp folder
            tif_names = glob.glob(temp_path + str(x) + '*.tif')
            for file in tif_names:
                os.remove(file)
            return m.to_csv()
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/CountyID_histogram_statistics_Hourly_GFS', methods=['GET','POST'])
def get_CountyID_statistics_Hourly_GFS():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])

        folder = str(data.foldername.values[0])
        layer = data.layername.values[0]
        para_name = data.paraname.values[0]
        min_value = float(data.minValue.values[0])
        max_value = float(data.maxValue.values[0])
        step_num = int(data.step_num.values[0])
        crop_only = data.crop_only.values[0]

        #generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)

        file_path = '/home/mbarlage/data/LDASIN/GFS/' + folder + '/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_hourly/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        # get the folder name from the layername
        #foldername = layername2DOYH(layer)
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        convert_file = temp_path + str(x) + '_convert.tif'
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'

        if os.path.exists(ori_file):
            #convert the file from nc to netcdf
            img_convert.UCARnc2tif_HRLDAS_GFS(ori_file, para_name, convert_file)
            #clip the image
            imgD_process.img_reproject(inpath=convert_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            # mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)

            #statistics
            m = imgD_process.img_statistics(statis_resample_file, min_value, max_value, step_num)
            pixel_num_list = list(map(int, m["pixels"].values))
            area_list = [i * 61.78 for i in pixel_num_list]
            m["arceage"] = area_list
            #remove the tif files in the temp folder
            tif_names = glob.glob(temp_path + str(x) + '*.tif')
            for file in tif_names:
                os.remove(file)
            return m.to_csv()
        else:
            return 'file not exist'
    except:
        return 'error occur'

# hourly statistics of HRLDAS GFS input.
@app.route('/polygon_download_Hourly_GFS', methods=['GET','POST'])
def get_polygon_download_Hourly_GFS():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        folder = str(data.foldername.values[0])
        layer = data.layername.values[0]
        para_name = data.paraname.values[0]
        crop_only = data.crop_only.values[0]

        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }

        file_path = '/home/mbarlage/data/LDASIN/GFS/' + folder + '/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_hourly/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        # get the folder name from the layername
        #foldername = layername2DOYH(layer)
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        convert_file = temp_path + str(x) + '_convert.tif'
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'

        if os.path.exists(ori_file):
            #convert the file from nc to netcdf
            img_convert.UCARnc2tif_HRLDAS_GFS(ori_file, para_name, convert_file)
            #clip the image
            imgD_process.img_reproject(inpath=convert_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            # mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)

            #download
            response = make_response(send_file(statis_resample_file))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(statis_resample_file)

            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/CountyID_download_Hourly_GFS', methods=['GET','POST'])
def get_CountyID_download_Hourly_GFS():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])

        folder = str(data.foldername.values[0])
        layer = data.layername.values[0]
        para_name = data.paraname.values[0]
        crop_only = data.crop_only.values[0]

        #generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)
        file_path = '/home/mbarlage/data/LDASIN/GFS/' + folder + '/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_hourly/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        # get the folder name from the layername
        #foldername = layername2DOYH(layer)
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        convert_file = temp_path + str(x) + '_convert.tif'
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'

        if os.path.exists(ori_file):
            #convert the file from nc to netcdf
            img_convert.UCARnc2tif_HRLDAS_GFS(ori_file, para_name, convert_file)
            #clip the image
            imgD_process.img_reproject(inpath=convert_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            # mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)

            #download
            response = make_response(send_file(statis_resample_file))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(statis_resample_file)

            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/polygon_PDF_Hourly_GFS', methods=['GET','POST'])
def get_polygon_PDF_Hourly_GFS():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        folder = str(data.foldername.values[0])
        layer = data.layername.values[0]
        para_name = data.paraname.values[0]
        crop_only = data.crop_only.values[0]
        # get the output title
        if para_name == 'lwdown_gfs':
            para_name_out = 'Long-wave_Radiation_Flux'
        elif para_name == 'swdown_gfs':
            para_name_out = 'Short-wave_Radiation_Flux'
        elif para_name == 'psfc_gfs':
            para_name_out = 'Surface_Pressure'
        elif para_name == 'q2d_gfs':
            para_name_out = 'Specific_Humidity'
        elif para_name == 'rainrate_gfs':
            para_name_out = 'Precipitation_ Rate'
        elif para_name == 't2d_gfs':
            para_name_out = 'Air_Temperature'
        elif para_name == 'u2d_gfs':
            para_name_out = 'Wind_Speed_(U-component)'
        elif para_name == 'v2d_gfs':
            para_name_out = 'Wind_Speed_(U-component)'
        # time_index = layer.find('M_')
        title_time = layer[0: 10]
        title_str = 'Hourly_GFS_' + para_name_out + '_' + title_time + '\n(predicted_at_' + folder + ')'
        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }

        file_path = '/home/mbarlage/data/LDASIN/GFS/' + folder + '/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_hourly/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        # get the folder name from the layername
        #foldername = layername2DOYH(layer)
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        convert_file = temp_path + str(x) + '_convert.tif'
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        PDF_name = temp_path + str(x) + 'output.pdf'
        if os.path.exists(ori_file):
            #convert the file from nc to netcdf
            img_convert.UCARnc2tif_HRLDAS_GFS(ori_file, para_name, convert_file)
            #clip the image
            imgD_process.img_reproject(inpath=convert_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            # mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            if 'wdown' in para_name:
                PDF_gen.Radiation_flux_hourly_pdf(statis_resample_file, PDF_name, title_str)
            elif 'u2d' in para_name or 'v2d' in para_name:
                PDF_gen.Wind_speed_hourly_pdf(statis_resample_file, PDF_name, title_str)
            elif 'psfc' in para_name:
                PDF_gen.Surface_Pressure_hourly_pdf(statis_resample_file, PDF_name, title_str)
            elif 'q2d' in para_name:
                PDF_gen.Humidity_hourly_pdf(statis_resample_file, PDF_name, title_str)
            elif 't2d' in para_name:
                PDF_gen.Air_temperature_hourly_pdf(statis_resample_file, PDF_name, title_str)
            elif 'rainrate' in para_name:
                PDF_gen.PREP_hourly_pdf(statis_resample_file, PDF_name, title_str)
            #download
            response = make_response(send_file(PDF_name))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(PDF_name)

            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/CountyID_PDF_Hourly_GFS', methods=['GET','POST'])
def get_CountyID_PDF_Hourly_GFS():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])

        folder = str(data.foldername.values[0])
        layer = data.layername.values[0]
        para_name = data.paraname.values[0]
        crop_only = data.crop_only.values[0]
        # get the output title
        if para_name == 'lwdown_gfs':
            para_name_out = 'Long-wave_Radiation_Flux'
        elif para_name == 'swdown_gfs':
            para_name_out = 'Short-wave_Radiation_Flux'
        elif para_name == 'psfc_gfs':
            para_name_out = 'Surface_Pressure'
        elif para_name == 'q2d_gfs':
            para_name_out = 'Specific_Humidity'
        elif para_name == 'rainrate_gfs':
            para_name_out = 'Precipitation_ Rate'
        elif para_name == 't2d_gfs':
            para_name_out = 'Air_Temperature'
        elif para_name == 'u2d_gfs':
            para_name_out = 'Wind_Speed_(U-component)'
        elif para_name == 'v2d_gfs':
            para_name_out = 'Wind_Speed_(U-component)'
        # time_index = layer.find('M_')
        title_time = layer[0: 10]
        title_str = 'Hourly_GFS_' + para_name_out + '_' + title_time + '\n(predicted_at_' + folder + ')'
        #generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)
        file_path = '/home/mbarlage/data/LDASIN/GFS/' + folder + '/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_hourly/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        # get the folder name from the layername
        #foldername = layername2DOYH(layer)
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        convert_file = temp_path + str(x) + '_convert.tif'
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        PDF_name = temp_path + str(x) + 'output.pdf'
        if os.path.exists(ori_file):
            #convert the file from nc to netcdf
            img_convert.UCARnc2tif_HRLDAS_GFS(ori_file, para_name, convert_file)
            #clip the image
            imgD_process.img_reproject(inpath=convert_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            # mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            if 'wdown' in para_name:
                PDF_gen.Radiation_flux_hourly_pdf(statis_resample_file, PDF_name, title_str)
            elif 'u2d' in para_name or 'v2d' in para_name:
                PDF_gen.Wind_speed_hourly_pdf(statis_resample_file, PDF_name, title_str)
            elif 'psfc' in para_name:
                PDF_gen.Surface_Pressure_hourly_pdf(statis_resample_file, PDF_name, title_str)
            elif 'q2d' in para_name:
                PDF_gen.Humidity_hourly_pdf(statis_resample_file, PDF_name, title_str)
            elif 't2d' in para_name:
                PDF_gen.Air_temperature_hourly_pdf(statis_resample_file, PDF_name, title_str)
            elif 'rainrate' in para_name:
                PDF_gen.PREP_hourly_pdf(statis_resample_file, PDF_name, title_str)
            #download
            response = make_response(send_file(PDF_name))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(PDF_name)

            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

# NWM profile.
@app.route('/profile_Hourly_GFS', methods=['GET','POST'])
def get_profile_Hourly_GFS():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        start_time = str(data.starttime.values[0])
        end_time = str(data.endtime.values[0])
        folder_name = str(data.foldername.values[0])
        para_name = data.paraname.values[0]
        pixel_number = len(lons)

        file_path = '/home/mbarlage/data/LDASIN/GFS/' + folder_name + '/'
        #temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        #cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_files = glob.glob(file_path + '*')
        ori_files.sort()
        file_start = file_path + start_time + '.LDASIN_DOMAIN1'
        file_end = file_path + end_time + '.LDASIN_DOMAIN1'
        if file_start not in ori_files:
            file_start = ori_files[0]
        if file_end not in ori_files:
            file_end = ori_files[-1]
        start_index = ori_files.index(file_start)
        end_index = ori_files.index(file_end)

        #array to record the output data
        data_read = []
        #list to record the time
        time_list = []
        cycle_count = 0

        for i in range (start_index, end_index + 1):
            #get the time from filename and add the time to time list
            temp_file = ori_files[i]
            name_index = temp_file.index('.LDASIN_DOMAIN1')
            temp_time = temp_file[name_index-10:name_index]
            time_list.append(temp_time)
            #read the data and add data to data_read array
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, para_name)
            data_read = np.r_[data_read,temp_value]

            cycle_count = cycle_count + 1

        #convert the array as 2D array
        data_read = data_read.reshape(cycle_count, pixel_number)
        #generate df based on time
        time_x = {'time': time_list}
        df = pd.DataFrame(time_x)

        #add puxel values to the df
        for pixel_index in range(0,pixel_number):
            tmp_pixel_str = 'pixel_' + str(pixel_index + 1)
            df[tmp_pixel_str] = data_read[:,pixel_index]

        return df.to_csv(index = False)
    except:
        return 'error occur'

# HRLDAS_ANA profile all.
@app.route('/profile_Hourly_GFS_all', methods=['GET','POST'])
def get_profile_Hourly_GFS_all():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        start_time = str(data.starttime.values[0])
        end_time = str(data.endtime.values[0])
        folder_name = str(data.foldername.values[0])
        #para_name = data.paraname.values[0]
        pixel_number = len(lons)
        para_list = ['swdown_gfs', 'lwdown_gfs','psfc_gfs','rainrate_gfs','t2d_gfs','u2d_gfs','v2d_gfs','q2d_gfs']
        time_list = []

        for para in para_list:
            url_in = 'http://geobrain.csiss.gmu.edu/et/profile_Hourly_GFS'
            json_in = [{"longitude": [str(lons[0])], "latitude": [str(lats[0])], "starttime": start_time, "endtime": end_time, "paraname": para, "foldername": folder_name}]
            #return_body = requests.post(url = url_in, json = json_in)
            return_content = requests.get(url=url_in, json=json_in).content
            data_temp = pd.read_csv(io.StringIO(return_content.decode('utf-8')))
            size_time = data_temp['time'].shape[0]
            if len(time_list) == 0:
                #time_list = np.empty([size_time,])
                time_list = data_temp['time'].to_list()
                time_x = {'time': time_list}
                df = pd.DataFrame(time_x)
            #add the column to the df
            df[para] = data_temp['pixel_1']
        #output df as csv
        return df.to_csv(index = False)
    except:
        return 'error occur'

# GFS profile of certain hour reduced version
@app.route('/profile_hourly_GFS_allR', methods=['GET','POST'])
def get_profile_Hourly_GFS_allR():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        folder_name = str(data.foldername.values[0])
        #para_name = data.paraname.values[0]
        para_list = ['swdown_gfs', 'lwdown_gfs','psfc_gfs','rainrate_gfs','t2d_gfs','u2d_gfs','v2d_gfs','q2d_gfs']
        time_list = []

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        start_time = str(data.starttime.values[0])
        end_time = str(data.endtime.values[0])
        folder_name = str(data.foldername.values[0])
        para_list = ['swdown_gfs', 'lwdown_gfs', 'psfc_gfs', 'rainrate_gfs', 't2d_gfs', 'u2d_gfs', 'v2d_gfs', 'q2d_gfs']
        #hour = str(data.hour.values[0]).zfill(2)

        file_path = '/home/mbarlage/data/LDASIN/GFS/' + folder_name + '/'
        ori_files = glob.glob(file_path + '*')
        ori_files.sort()
        file_start = file_path + start_time + '.LDASIN_DOMAIN1'
        file_end = file_path + end_time + '.LDASIN_DOMAIN1'
        if file_start not in ori_files:
            file_start = ori_files[0]
        if file_end not in ori_files:
            file_end = ori_files[-1]
        start_index = ori_files.index(file_start)
        end_index = ori_files.index(file_end)

        #array to record the output data
        data_swdown = []
        data_lwdown = []
        data_psfc = []
        data_rain = []
        data_t2d = []
        data_u2d = []
        data_v2d = []
        data_q2d = []
        #list to record the time
        time_list = []
        cycle_count = 0

        #get the reduced index of the files
        list_index = list(range(start_index, end_index+1))
        order_index = list(range(0,len(list_index)))
        if len(list_index) < 50:
            fin_index = order_index
        else:
            cycle = int(len(order_index)/50)
            residue = len(order_index) - cycle * 50
            list_p = order_index[0:(cycle + 1) * residue]
            list_q = order_index[(cycle + 1) * residue:len(order_index)]
            if list_p==[]:
                pre_index=[]
            else:
                array_p = np.reshape(list_p, (residue, int(len(list_p) / residue)))
                pre_index = array_p[:, 0]
            array_q = np.reshape(list_q, (50 - residue, int(len(list_q) / (50 - residue))))
            #pre_index = array_p[:,0]
            lat_index = array_q[:,0]
            fin_index = np.r_[pre_index, lat_index]
            if fin_index[len(fin_index)-1] != order_index[len(list_index)-1]:
                fin_index = np.r_[fin_index, order_index[len(list_index)-1]]

        for i in fin_index:
            #get the time from filename and add the time to time list
            file_index = list_index[int(i)]
            temp_file = ori_files[file_index]
            name_index = temp_file.index('.LDASIN_DOMAIN1')
            temp_time = temp_file[name_index-10:name_index]
            time_list.append(temp_time)
            #read the data and add data to data_read array
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'swdown_gfs')
            data_swdown = np.r_[data_swdown,temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'lwdown_gfs')
            data_lwdown = np.r_[data_lwdown, temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'psfc_gfs')
            data_psfc = np.r_[data_psfc, temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'rainrate_gfs')
            data_rain = np.r_[data_rain, temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 't2d_gfs')
            data_t2d = np.r_[data_t2d, temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'u2d_gfs')
            data_u2d = np.r_[data_u2d, temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'v2d_gfs')
            data_v2d = np.r_[data_v2d, temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'q2d_gfs')
            data_q2d = np.r_[data_q2d, temp_value]
            cycle_count = cycle_count + 1

        # generate df based on time
        time_x = {'time': time_list}
        df = pd.DataFrame(time_x)
        df["swdown"] = data_swdown
        df["lwdown"] = data_lwdown
        df["psfc"] = data_psfc
        df["rain"] = data_rain
        df["t2d"] = data_t2d
        df["u2d"] = data_u2d
        df["v2d"] = data_v2d
        df["q2d"] = data_q2d

        return df.to_csv(index = False)
    except:
        return 'error occur'

# GFS profile of certain hour.
@app.route('/profile_Hourly_GFS_CH', methods=['GET','POST'])
def get_profile_Hourly_GFS_CH():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        start_time = str(data.starttime.values[0])
        end_time = str(data.endtime.values[0])
        folder_name = str(data.foldername.values[0])
        para_list = ['swdown_gfs', 'lwdown_gfs','psfc_gfs','rainrate_gfs','t2d_gfs','u2d_gfs','v2d_gfs','q2d_gfs']
        para_number = len(para_list)
        hour = str(data.hour.values[0]).zfill(2)
        pixel_number = len(lons)

        file_path = '/home/mbarlage/data/LDASIN/GFS/' + folder_name + '/'
        #temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        #cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_files = glob.glob(file_path + '*'+ hour + '.LDASIN_DOMAIN1')
        ori_files.sort()
        file_start = file_path + start_time + hour + '.LDASIN_DOMAIN1'
        file_end = file_path + end_time + hour + '.LDASIN_DOMAIN1'
        if file_start not in ori_files:
            file_start = ori_files[0]
        if file_end not in ori_files:
            file_end = ori_files[-1]
        start_index = ori_files.index(file_start)
        end_index = ori_files.index(file_end)

        #array to record the output data
        data_swdown = []
        data_lwdown = []
        data_psfc = []
        data_rain = []
        data_t2d = []
        data_u2d = []
        data_v2d = []
        data_q2d = []
        #list to record the time
        time_list = []
        cycle_count = 0

        for i in range (start_index, end_index + 1):
            #get the time from filename and add the time to time list
            temp_file = ori_files[i]
            name_index = temp_file.index('.LDASIN_DOMAIN1')
            temp_time = temp_file[name_index-10:name_index]
            time_list.append(temp_time)
            #read the data and add data to data_read array
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'swdown_gfs')
            data_swdown = np.r_[data_swdown,temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'lwdown_gfs')
            data_lwdown = np.r_[data_lwdown, temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'psfc_gfs')
            data_psfc = np.r_[data_psfc, temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'rainrate_gfs')
            data_rain = np.r_[data_rain, temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 't2d_gfs')
            data_t2d = np.r_[data_t2d, temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'u2d_gfs')
            data_u2d = np.r_[data_u2d, temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'v2d_gfs')
            data_v2d = np.r_[data_v2d, temp_value]
            temp_value = imgD_process.get_pixel_value_nc(lons, lats, temp_file, 'q2d_gfs')
            data_q2d = np.r_[data_q2d, temp_value]
            cycle_count = cycle_count + 1

        # generate df based on time
        time_x = {'time': time_list}
        df = pd.DataFrame(time_x)
        df["swdown"] = data_swdown
        df["lwdown"] = data_lwdown
        df["psfc"] = data_psfc
        df["rain"] = data_rain
        df["t2d"] = data_t2d
        df["u2d"] = data_u2d
        df["v2d"] = data_v2d
        df["q2d"] = data_q2d

        return df.to_csv(index = False)
    except:
        return 'error occur'

# polygon statistics for hourly AWCH
@app.route('/polygon_histogram_statistics_Hourly_AWCH_ANA', methods=['GET','POST'])
def get_polygon_statistics_Hourly_AWCH_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        layer = data.layername.values[0]
        min_value = float(data.minValue.values[0])
        max_value = float(data.maxValue.values[0])
        step_num = int(data.step_num.values[0])
        crop_only = data.crop_only.values[0]

        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }

        file_path = '/home/hzhao/data/output/WC/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'

        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)

            #statistics
            m = imgD_process.img_statistics(statis_resample_file, min_value, max_value, step_num)
            pixel_num_list = list(map(int, m["pixels"].values))
            area_list = [i * 61.78 for i in pixel_num_list]
            m["arceage"] = area_list
            #remove the tif files in the temp folder
            tif_names = glob.glob(temp_path + str(x) + '*.tif')
            for file in tif_names:
                os.remove(file)
            return m.to_csv()
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/CountyID_histogram_statistics_Hourly_AWCH_ANA', methods=['GET','POST'])
def get_CountyID_statistics_Hourly_AWCH_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])
        layer = data.layername.values[0]
        min_value = float(data.minValue.values[0])
        max_value = float(data.maxValue.values[0])
        step_num = int(data.step_num.values[0])
        crop_only = data.crop_only.values[0]

        #generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)

        file_path = '/home/hzhao/data/output/WC/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'

        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)

            #statistics
            m = imgD_process.img_statistics(statis_resample_file, min_value, max_value, step_num)
            pixel_num_list = list(map(int, m["pixels"].values))
            area_list = [i * 61.78 for i in pixel_num_list]
            m["arceage"] = area_list
            #remove the tif files in the temp folder
            tif_names = glob.glob(temp_path + str(x) + '*.tif')
            for file in tif_names:
                os.remove(file)
            return m.to_csv()
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/polygon_download_Hourly_AWCH_ANA', methods=['GET','POST'])
def download_polygon_Hourly_AWCH_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        layer = data.layername.values[0]
        crop_only = data.crop_only.values[0]

        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }

        file_path = '/home/hzhao/data/output/WC/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'

        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)

            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(statis_resample_file))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(statis_resample_file)

            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

# daily HRLDAS ANA download.
@app.route('/CountyID_download_Hourly_AWCH_ANA', methods=['GET','POST'])
def download_CountyID_Hourly_AWCH_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])
        layer = data.layername.values[0]
        crop_only = data.crop_only.values[0]

        # generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)

        file_path = '/home/hzhao/data/output/WC/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'

        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)

            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(statis_resample_file))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(statis_resample_file)

            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

@app.route('/polygon_PDF_Hourly_AWCH_ANA', methods=['GET','POST'])
def PDF_polygon_Hourly_AWCH_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        layer = data.layername.values[0]
        crop_only = data.crop_only.values[0]
        #get the title name
        # time_index = layer.find('M_')
        title_time = layer[5: 15]
        if 'LY1' in layer:
            layer_name = '\nLayer 1 (0~10cm)'
        elif 'LY2' in layer:
            layer_name = '\nLayer 2 (10~40cm)'
        elif 'LY3' in layer:
            layer_name = '\nLayer 3 (40~100cm)'
        elif 'LY4' in layer:
            layer_name = '\nLayer 4 (100~200cm)'
        elif 'ACM100' in layer:
            layer_name = '\n(0~100cm)'
        title_str = 'Available_Water_Content_' + title_time + layer_name
        #generate the geojson from the lons and lats
        clip_geojson = {
            'type': 'Polygon',
            'coordinates': [[[lon, lat] for lon, lat in zip(lons, lats)]]
        }

        file_path = '/home/hzhao/data/output/WC/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        PDF_name = temp_path + str(x) + 'output.pdf'

        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            #generate PDF
            PDF_gen.AWC_hourly_pdf(statis_resample_file, PDF_name, title_str)

            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(PDF_name))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(PDF_name)

            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

# daily HRLDAS ANA download.
@app.route('/CountyID_PDF_Hourly_AWCH_ANA', methods=['GET','POST'])
def PDF_CountyID_Hourly_AWCH_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        county_ID = int(data.countyID.values[0])
        layer = data.layername.values[0]
        crop_only = data.crop_only.values[0]
        # get the title name
        title_time = layer[5: 15]
        if 'LY1' in layer:
            layer_name = '\nLayer 1 (0~10cm)'
        elif 'LY2' in layer:
            layer_name = '\nLayer 2 (10~40cm)'
        elif 'LY3' in layer:
            layer_name = '\nLayer 3 (40~100cm)'
        elif 'LY4' in layer:
            layer_name = '\nLayer 4 (100~200cm)'
        elif 'ACM100' in layer:
            layer_name = '\n(0~100cm)'
        title_str = 'Available_Water_Content_' + title_time + layer_name
        # generate the geojson from the lons and lats
        clip_geojson = img_convert.get_axis_from_polygon4NE(county_ID)

        file_path = '/home/hzhao/data/output/WC/'
        temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_file = file_path + layer
        ori_cropmask = cropmask_path + 'cropmask.tif'
        x = uuid.uuid4()
        repro_file = temp_path + str(x) + '_repro.tif'
        clip_file = temp_path + str(x) + '_temp.tif'
        clip_mask = temp_path + str(x) + '_cropmask.tif'
        statis_resample_file = temp_path + str(x) + '_statis_resample.tif'
        PDF_name = temp_path + str(x) + 'output.pdf'

        #clip the image
        if os.path.exists(ori_file):
            imgD_process.img_reproject(inpath=ori_file, outpath=repro_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            img_convert.cut_by_geojson(repro_file, clip_file, clip_geojson)
            img_convert.cut_by_geojson(ori_cropmask, clip_mask, clip_geojson)

            #mask the clip file using the crop mask
            if crop_only == 'true':
                statis_file = temp_path + str(x) + '_statis.tif'
                imgD_process.img_mask_raster(clip_file, clip_mask, statis_file)
            else:
                statis_file = clip_file

            #resample
            imgD_process.img_reproject(inpath=statis_file, outpath=statis_resample_file, dst_crs='EPSG:4326', dst_resolution=0.005)
            # generate PDF
            PDF_gen.AWC_hourly_pdf(statis_resample_file, PDF_name, title_str)

            #download
            directory = app.root_path
            #response = make_response(send_from_directory(directory, statis_resample_file, as_attachment=True))
            response = make_response(send_file(PDF_name))
            response.headers["Content-Disposition"] = "attachment; filename = {};".format(PDF_name)

            return response
        else:
            return 'file not exist'
    except:
        return 'error occur'

# daily profile.
@app.route('/profile_Hourly_AWCH_ANA', methods=['GET','POST'])
def get_profile_Hourly_AWCH_ANA():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        start_time = str(data.starttime.values[0])
        end_time = str(data.endtime.values[0])
        layername = data.layer.values[0]
        pixel_number = len(lons)

        file_path = '/home/hzhao/data/output/WC/'
        #temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        #cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_files = glob.glob(file_path + '*' + layername + '.tif')
        ori_files.sort()
        file_start = file_path + 'AWHC_' + start_time + '_' + layername + '.tif'
        file_end = file_path + 'AWHC_' + end_time + '_' + layername + '.tif'
        if file_start not in ori_files:
            file_start = ori_files[0]
        if file_end not in ori_files:
            file_end = ori_files[-1]
        start_index = ori_files.index(file_start)
        end_index = ori_files.index(file_end)

        #array to record the output data
        data_read = []
        #list to record the time
        time_list = []
        cycle_count = 0

        for i in range (start_index, end_index + 1):
            #get the time from filename and add the time to time list
            temp_file = ori_files[i]
            name_index = temp_file.index('.tif')
            temp_time = temp_file[name_index-14:name_index-4]
            time_list.append(temp_time)
            #read the data and add data to data_read array
            temp_value = imgD_process.get_pixel_value_tif(lons, lats, temp_file)
            data_read = np.r_[data_read,temp_value]
            cycle_count = cycle_count + 1

        #convert the array as 2D array
        data_read = data_read.reshape(cycle_count, pixel_number)
        #generate df based on time
        time_x = {'time': time_list}
        df = pd.DataFrame(time_x)

        #add puxel values to the df
        for pixel_index in range(0,pixel_number):
            tmp_pixel_str = 'pixel_' + str(pixel_index + 1)
            df[tmp_pixel_str] = data_read[:,pixel_index]

        return df.to_csv(index = False)
    except:
        return 'error occur'

# Hourly_HRLDAS_ANA profile reduced version
@app.route('/profile_Hourly_AWCH_ANA_allR', methods=['GET','POST'])
def get_profile_Hourly_AWCH_ANA_allR():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        #year = str(data.year.values[0])
        lons = list(map(float,data.longitude.values[0]))
        lats = list(map(float,data.latitude.values[0]))
        start_time = str(data.starttime.values[0])
        end_time = str(data.endtime.values[0])
        #layername = data.layer.values[0]
        #para_list = ['ET', 'PREP']

        file_path = '/home/hzhao/data/output/WC/'
        #temp_path = '/home/phao/Watersmart_2020/statistics_temp_daily/'
        #cropmask_path = '/home/phao/Watersmart_2020/statistics_cropmask/'
        ori_files = glob.glob(file_path + '*' + 'LY1.tif')
        ori_files.sort()
        ori_LY1_files = glob.glob(file_path + '*' + 'LY1.tif')
        ori_LY1_files.sort()
        ori_LY2_files = glob.glob(file_path + '*' + 'LY2.tif')
        ori_LY2_files.sort()
        ori_LY3_files = glob.glob(file_path + '*' + 'LY3.tif')
        ori_LY3_files.sort()
        ori_LY4_files = glob.glob(file_path + '*' + 'LY4.tif')
        ori_LY4_files.sort()
        file_start = file_path + 'AWHC_' + start_time + '_LY1.tif'
        file_end = file_path + 'AWHC_' + end_time + '_LY1.tif'
        if file_start not in ori_files:
            #file_start = ori_files[0]
            return 'file of start time is not exist'
        if file_end not in ori_files:
            #file_end = ori_files[-1]
            return 'file of the end time is not exist'
        start_index = ori_files.index(file_start)
        end_index = ori_files.index(file_end)
        #start_index_ET = ori_ET_files.index(file_path + 'Daily_ET_' + start_time + '.tif')
        #end_index_ET = ori_ET_files.index(file_path + 'Daily_ET_' + end_time + '.tif')

        # array to record the output data
        data_LY1 = []
        data_LY2 = []
        data_LY3 = []
        data_LY4 = []
        # list to record the time
        time_list = []
        cycle_count = 0

        #get the reduced index of the files
        list_index = list(range(start_index, end_index+1))
        order_index = list(range(0,len(list_index)))
        if len(list_index) < 100:
            fin_index = order_index
        else:
            cycle = int(len(order_index)/100)
            residue = len(order_index) - cycle * 100
            list_p = order_index[0:(cycle + 1) * residue]
            list_q = order_index[(cycle + 1) * residue:len(order_index)]
            if list_p==[]:
                pre_index=[]
            else:
                array_p = np.reshape(list_p, (residue, int(len(list_p) / residue)))
                pre_index = array_p[:, 0]
            array_q = np.reshape(list_q, (100 - residue, int(len(list_q) / (100 - residue))))
            #pre_index = array_p[:,0]
            lat_index = array_q[:,0]
            fin_index = np.r_[pre_index, lat_index]
            if fin_index[len(fin_index)-1] != order_index[len(list_index)-1]:
                fin_index = np.r_[fin_index, order_index[len(list_index)-1]]

        for i in fin_index:
            #get the time from filename and add the time to time list
            file_index = list_index[int(i)]
            #read  PREP data
            temp_file_LY1 = ori_LY1_files[file_index]
            temp_file_LY2 = ori_LY2_files[file_index]
            temp_file_LY3 = ori_LY3_files[file_index]
            temp_file_LY4 = ori_LY4_files[file_index]
            name_index = temp_file_LY1.index('.tif')
            temp_time = temp_file_LY1[name_index-14:name_index-4]
            time_list.append(temp_time)
            #read the data and add data to data_read array
            temp_value_LY1 = imgD_process.get_pixel_value_tif(lons, lats, temp_file_LY1)
            temp_value_LY2 = imgD_process.get_pixel_value_tif(lons, lats, temp_file_LY2)
            temp_value_LY3 = imgD_process.get_pixel_value_tif(lons, lats, temp_file_LY3)
            temp_value_LY4 = imgD_process.get_pixel_value_tif(lons, lats, temp_file_LY4)
            data_LY1 = np.r_[data_LY1, temp_value_LY1]
            data_LY2 = np.r_[data_LY2, temp_value_LY2]
            data_LY3 = np.r_[data_LY3, temp_value_LY3]
            data_LY4 = np.r_[data_LY4, temp_value_LY4]

        # generate df based on time
        time_x = {'time': time_list}
        df = pd.DataFrame(time_x)
        df["AWCH(LY1)"] = data_LY1
        df["AWCH(LY2)"] = data_LY2
        df["AWCH(LY3)"] = data_LY3
        df["AWCH(LY4)"] = data_LY4
        #df["PREP"] = data_PREP

        return df.to_csv(index = False)
    except:
        return 'error occur'


# GFS profile of Noah LST at certain hour.
@app.route('/profile_Noah_LST_CH', methods=['GET','POST'])
def profile_Noah_LST_CH():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)

        # year = str(data.year.values[0])
        lons = list(map(float, data.longitude.values[0]))
        lats = list(map(float, data.latitude.values[0]))
        start_time = str(data.starttime.values[0])
        end_time = str(data.endtime.values[0])
        hour = str(data.hour.values[0]).zfill(2)
        pixel_number = len(lons)

        file_path = '/home/phao/Watersmart_2020/Noah/'
        ori_files = glob.glob(file_path + '*' + hour + '00.002*')
        ori_files.sort()
        file_start = file_path + 'NLDAS_NOAH0125_H.A' + start_time + '.' + hour + '00.002.grb.SUB.nc4'
        file_end = file_path + 'NLDAS_NOAH0125_H.A' + end_time + '.' + hour + '00.002.grb.SUB.nc4'
        if file_start not in ori_files:
            file_start = ori_files[0]
        if file_end not in ori_files:
            file_end = ori_files[-1]
        start_index = ori_files.index(file_start)
        end_index = ori_files.index(file_end)

        # array to record the output data
        data_LST = []
        # list to record the time
        time_list = []
        cycle_count = 0

        for i in range(start_index, end_index + 1):
            # get the time from filename and add the time to time list
            temp_file = ori_files[i]
            name_index = temp_file.index('.002.grb')
            temp_time = temp_file[name_index - 13:name_index - 5]
            time_list.append(temp_time)
            # read the data and add data to data_read array
            temp_value = imgD_process.get_NOAH_LST_pixelvalue_nc(lons, lats, temp_file, 'AVSFT')
            data_LST = np.r_[data_LST, temp_value]
            cycle_count = cycle_count + 1

        # generate df based on time
        time_x = {'time': time_list}
        df = pd.DataFrame(time_x)
        df["LST"] = data_LST

        return df.to_csv(index = False)
    except:
        return 'error occur'

# GFS profile of Noah LST at certain hour.
@app.route('/profile_LT', methods=['GET','POST'])
def profile_LT():
    try:
        data_json = request.get_json()
        data_str = json.dumps(data_json)
        data = pd.read_json(data_str)
        # year = str(data.year.values[0])
        lons = list(map(float, data.longitude.values[0]))
        lats = list(map(float, data.latitude.values[0]))
        start_time = str(data.starttime.values[0])
        end_time = str(data.endtime.values[0])
        #hour = str(data.hour.values[0]).zfill(2)
        #pixel_number = len(lons)
        file_path = '/home/phao/Watersmart_2020/30m/Repro/P030R031/'
        year_start = start_time[0:4]
        month_start = start_time[4:6]
        day_start = start_time[6:8]
        year_end = end_time[0:4]
        month_end = end_time[4:6]
        day_end = end_time[6:8]
        doy_start = imgD_process.date2doy(int(year_start), int(month_start), int(day_start))
        doy_end = imgD_process.date2doy(int(year_end), int(month_end), int(day_end))
        ori_files = glob.glob(file_path + '*.tif')
        ori_files.sort()
        file_start = file_path + year_start + str(doy_start) + 'LT_pro.tif'
        file_end = file_path + year_end + str(doy_end) + 'LT_pro.tif'
        if file_start not in ori_files:
            file_start = ori_files[0]
        if file_end not in ori_files:
            file_end = ori_files[-1]
        start_index = ori_files.index(file_start)
        end_index = ori_files.index(file_end)
        time_list = []
        list_output = []
        cycle_count = 0
        array_output = np.empty(shape=(0,4))
        for i in range(start_index, end_index + 1):
            # get the time from filename and add the time to time list
            temp_file = ori_files[i]
            name_index = temp_file.index('_pro.tif')
            temp_time = temp_file[name_index - 9:name_index - 2]
            time_list.append(temp_time)
            # read the data and add data to data_read array
            temp_value = imgD_process.get_pixel_value_tif_LT30(lons, lats, temp_file)
            #data_output = np.r_[data_output, temp_value[0]]
            array_output = np.vstack((array_output, temp_value[0]))
            cycle_count = cycle_count + 1
        #np to dataframe
        df_output = pd.DataFrame(array_output)
        return df_output.to_csv(index = False)
    except:
        return 'error occur'