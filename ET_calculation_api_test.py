import requests
from flask import request
import pandas as pd
import io
#import webbrowser
'''
#server homoe address
url = 'http://127.0.0.1:5000/ET_calculation_home'
webbrowser.open_new(url)
#print(result.text)
'''
# server address
url = 'http://geobrain.csiss.gmu.edu/et/profile_ET_clear'
# contrust the json for the single pixel calculation
request_body = [{"longitude":"-98","latitude":"40","starttime":"20210101","endtime":"20210314","planttime":"20210220","crop_type":"1"}]
request_body = [{"longitude":"-98","latitude":"40","starttime":"20200101","endtime":"20201015","planttime":"20200420","crop_type":"1"}]
request_body = [{"longitude":"-98","latitude":"40","starttime":"20200101","endtime":"20210110","planttime":"20200420","crop_type":"1"}]
# post request
result0 = requests.post(url=url, json=request_body)
ET_json_single = result0.text
print(ET_json_single)

# server address
url = 'http://geobrain.csiss.gmu.edu/et/profile_ET_clear0'
# contrust the json for the single pixel calculation
request_body = [{"longitude":"-98","latitude":"40","starttime":"20200401","endtime":"20201031","planttime":"20200520","crop_type":"1"}]
request_body = [{"longitude":"-98","latitude":"40","starttime":"20200101","endtime":"20201015","planttime":"20200420","crop_type":"1"}]
request_body = [{"longitude":"-98","latitude":"40","starttime":"20200101","endtime":"20210110","planttime":"20200420","crop_type":"1"}]
# post request
result0_0 = requests.post(url=url, json=request_body)
ET_json_single = result0_0.text
df0_0=pd.read_csv(io.StringIO(ET_json_single))
print(df0_0)

# polygon statistics for daily file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_histogram_statistics_MLET_clear_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"ET_clear_20200529.tif","minValue":"0","maxValue":"15","step_num":"10"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result0_2 = requests.post(url=url, json=request_body)
polygon_statistics = result0_2.text
print(polygon_statistics)

# polygon download for daily file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_download_MLET_clear_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"ET_clear_20200529.tif"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result0_3 = requests.post(url=url, json=request_body)
download_x = result0_3.headers
print(download_x)

# PDF for daily file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_PDF_MLET_clear_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"ET_clear_20200529.tif"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result0_4 = requests.post(url=url, json=request_body)
download_x = result0_4.headers
print(download_x)

# CountyID statistics for daily file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_histogram_statistics_MLET_clear_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","layername":"ET_clear_20200529.tif","minValue":"0","maxValue":"15","step_num":"10"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result0_5 = requests.post(url=url, json=request_body)
polygon_statistics = result0_5.text
print(polygon_statistics)

# CountyID dowload for daily file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_download_MLET_clear_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","layername":"ET_clear_20200529.tif"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result0_6 = requests.post(url=url, json=request_body)
download_x = result0_6.headers
print(download_x)

# CountyID PDF for daily file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_PDF_MLET_clear_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","layername":"ET_clear_20200529.tif"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result0_7 = requests.post(url=url, json=request_body)
download_x = result0_7.headers
print(download_x)

url = 'http://geobrain.csiss.gmu.edu/et/profile_ETSM_final'
request_body = [{"longitude":"-97.1","latitude":"41.2","starttime":"20200501","parameter":"ET"}]
# post request
result000 = requests.post(url=url, json=request_body)
ET_json_single = result000.text
print(ET_json_single)

# server address
url = 'http://geobrain.csiss.gmu.edu/et/profile_ET_cloud'
# contrust the json for the single pixel calculation
request_body = [{"longitude":"-97.1","latitude":"41.2","starttime":"20200501","endtime":"20201015","planttime":"20200420","crop_type":"5"}]
request_body = [{"longitude":"-98","latitude":"40","starttime":"20210101","endtime":"20210121","planttime":"20210105","crop_type":"1"}]
request_body = [{"longitude":"-98","latitude":"40","starttime":"20200601","endtime":"20210105","planttime":"20200420","crop_type":"1"}]
# post request
result1 = requests.post(url=url, json=request_body)
ET_json_single = result1.text
print(ET_json_single)

# polygon statistics for daily file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_histogram_statistics_MLET_cloud_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"ET_cloud_20200529.tif","minValue":"0","maxValue":"15","step_num":"10"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result1_2 = requests.post(url=url, json=request_body)
polygon_statistics = result1_2.text
print(polygon_statistics)

# polygon download for daily file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_download_MLET_cloud_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"ET_cloud_20200529.tif"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result1_3 = requests.post(url=url, json=request_body)
download_x = result1_3.headers
print(download_x)

# PDF for daily file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_PDF_MLET_cloud_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"ET_cloud_20200529.tif"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result1_4 = requests.post(url=url, json=request_body)
download_x = result1_4.headers
print(download_x)

# CountyID statistics for daily file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_histogram_statistics_MLET_cloud_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","layername":"ET_cloud_20200529.tif","minValue":"0","maxValue":"15","step_num":"10"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result1_5 = requests.post(url=url, json=request_body)
polygon_statistics = result1_5.text
print(polygon_statistics)

# CountyID dowload for daily file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_download_MLET_cloud_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","layername":"ET_cloud_20200529.tif"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result1_6 = requests.post(url=url, json=request_body)
download_x = result1_6.headers
print(download_x)

# CountyID PDF for daily file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_PDF_MLET_cloud_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","layername":"ET_cloud_20200529.tif"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result1_7 = requests.post(url=url, json=request_body)
download_x = result1_7.headers
print(download_x)

# clear sky SM
url = 'http://geobrain.csiss.gmu.edu/et/profile_SM_clear'
# contrust the json for the single pixel calculation
request_body = [{"longitude":"-98","latitude":"40","starttime":"20200501","endtime":"20201015","planttime":"20200420","crop_type":"1"}]
request_body = [{"longitude":"-98","latitude":"40","starttime":"20200101","endtime":"20201015","planttime":"20200420","crop_type":"1"}]
request_body = [{"longitude":"-98","latitude":"40","starttime":"20200101","endtime":"20210110","planttime":"20200420","crop_type":"1"}]
# post request
result2 = requests.post(url=url, json=request_body)
ET_json_single = result2.text
print(ET_json_single)

# clear sky SM
url = 'http://geobrain.csiss.gmu.edu/et/profile_SM_clear0'
# contrust the json for the single pixel calculation
request_body = [{"longitude":"-98","latitude":"40","starttime":"20200501","endtime":"20201015","planttime":"20200420","crop_type":"1"}]
request_body = [{"longitude":"-98","latitude":"40","starttime":"20200101","endtime":"20201015","planttime":"20200420","crop_type":"1"}]
request_body = [{"longitude":"-98","latitude":"40","starttime":"20200101","endtime":"20210110","planttime":"20200420","crop_type":"1"}]
# post request
result2_0 = requests.post(url=url, json=request_body)
ET_json_single = result2_0.text
df2_0=pd.read_csv(io.StringIO(ET_json_single))
print(ET_json_single)

# polygon statistics for daily file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_histogram_statistics_MLSM_clear_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"SM1_clear_20200529.tif","minValue":"0","maxValue":"1","step_num":"10"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"SM2_clear_20200529.tif","minValue":"0","maxValue":"1","step_num":"10"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"SM3_clear_20200529.tif","minValue":"0","maxValue":"1","step_num":"10"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result2_2 = requests.post(url=url, json=request_body)
polygon_statistics = result2_2.text
print(polygon_statistics)

# polygon download for daily file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_download_MLSM_clear_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"SM1_clear_20200529.tif"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"SM2_clear_20200529.tif"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"SM3_clear_20200529.tif"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result2_3 = requests.post(url=url, json=request_body)
download_x = result2_3.headers
print(download_x)

# polygon download for daily file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_PDF_MLSM_clear_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"SM1_clear_20200529.tif"}]
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"SM2_clear_20200529.tif"}]
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"SM3_clear_20200529.tif"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result2_4 = requests.post(url=url, json=request_body)
download_x = result2_4.headers
print(download_x)

# CountyID statistics for daily file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_histogram_statistics_MLSM_clear_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","layername":"SM1_clear_20200529.tif","minValue":"0","maxValue":"1","step_num":"10"}]
request_body = [{"countyID":"31047","layername":"SM2_clear_20200529.tif","minValue":"0","maxValue":"1","step_num":"10"}]
request_body = [{"countyID":"31047","layername":"SM3_clear_20200529.tif","minValue":"0","maxValue":"1","step_num":"10"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result2_5 = requests.post(url=url, json=request_body)
polygon_statistics = result2_5.text
print(polygon_statistics)

# CountyID dowload for daily file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_download_MLSM_clear_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","layername":"SM1_clear_20200529.tif"}]
request_body = [{"countyID":"31047","layername":"SM2_clear_20200529.tif"}]
request_body = [{"countyID":"31047","layername":"SM3_clear_20200529.tif"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result2_6 = requests.post(url=url, json=request_body)
download_x = result2_6.headers
print(download_x)

# CountyID dowload for daily file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_PDF_MLSM_clear_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","layername":"SM1_clear_20200529.tif"}]
request_body = [{"countyID":"31047","layername":"SM2_clear_20200529.tif"}]
request_body = [{"countyID":"31047","layername":"SM3_clear_20200529.tif"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result2_7 = requests.post(url=url, json=request_body)
download_x = result2_7.headers
print(download_x)

# server address
url = 'http://geobrain.csiss.gmu.edu/et/profile_SM_cloud'
# contrust the json for the single pixel calculation
request_body = [{"longitude":"-96.4766","latitude":"41.1651","starttime":"20190401","endtime":"20191031","planttime":"20190420","crop_type":"1"}]
request_body = [{"longitude":"-96.4701","latitude":"41.1649","starttime":"20190401","endtime":"20191031","planttime":"20190420","crop_type":"1"}]
request_body = [{"longitude":"-96.4397","latitude":"41.1797","starttime":"20190401","endtime":"20191031","planttime":"20190420","crop_type":"1"}]
request_body = [{"longitude":"-96.4766","latitude":"41.1651","starttime":"20200401","endtime":"20201031","planttime":"20200420","crop_type":"1"}]
request_body = [{"longitude":"-96.4701","latitude":"41.1649","starttime":"20200401","endtime":"20201031","planttime":"20200420","crop_type":"2"}]
request_body = [{"longitude":"-96.4397","latitude":"41.1797","starttime":"20200401","endtime":"20201031","planttime":"20200420","crop_type":"2"}]

request_body = [{"longitude":"-98","latitude":"40","starttime":"20210101","endtime":"20210121","planttime":"20210105","crop_type":"1"}]
request_body = [{"longitude":"-98","latitude":"40","starttime":"20190401","endtime":"20191031","planttime":"20190420","crop_type":"1"}]
# post request
result3 = requests.post(url=url, json=request_body)
SM_json_single = result3.text
print(SM_json_single)

# polygon statistics for daily file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_histogram_statistics_MLSM_cloud_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"SM1_cloud_20200529.tif","minValue":"0","maxValue":"1","step_num":"10"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"SM2_cloud_20200529.tif","minValue":"0","maxValue":"1","step_num":"10"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"SM3_cloud_20200529.tif","minValue":"0","maxValue":"1","step_num":"10"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result3_2 = requests.post(url=url, json=request_body)
polygon_statistics = result3_2.text
print(polygon_statistics)

# polygon download for daily file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_download_MLSM_cloud_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"SM1_cloud_20200529.tif"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"SM2_cloud_20200529.tif"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"SM3_cloud_20200529.tif"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result3_3 = requests.post(url=url, json=request_body)
download_x = result3_3.headers
print(download_x)

# polygon download for daily file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_PDF_MLSM_cloud_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"SM1_cloud_20200529.tif"}]
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"SM2_cloud_20200529.tif"}]
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"SM3_cloud_20200529.tif"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result3_4 = requests.post(url=url, json=request_body)
download_x = result3_4.headers
print(download_x)

# CountyID statistics for daily file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_histogram_statistics_MLSM_cloud_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","layername":"SM1_cloud_20200529.tif","minValue":"0","maxValue":"1","step_num":"10"}]
request_body = [{"countyID":"31047","layername":"SM2_cloud_20200529.tif","minValue":"0","maxValue":"1","step_num":"10"}]
request_body = [{"countyID":"31047","layername":"SM3_cloud_20200529.tif","minValue":"0","maxValue":"1","step_num":"10"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result3_5 = requests.post(url=url, json=request_body)
polygon_statistics = result3_5.text
print(polygon_statistics)

# CountyID dowload for daily file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_download_MLSM_cloud_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","layername":"SM1_cloud_20200529.tif"}]
request_body = [{"countyID":"31047","layername":"SM2_cloud_20200529.tif"}]
request_body = [{"countyID":"31047","layername":"SM3_cloud_20200529.tif"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result3_6 = requests.post(url=url, json=request_body)
download_x = result3_6.headers
print(download_x)

# CountyID dowload for daily file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_PDF_MLSM_cloud_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","layername":"SM1_cloud_20200529.tif"}]
request_body = [{"countyID":"31047","layername":"SM2_cloud_20200529.tif"}]
request_body = [{"countyID":"31047","layername":"SM3_cloud_20200529.tif"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result3_7 = requests.post(url=url, json=request_body)
download_x = result3_7.headers
print(download_x)

# server address
url = 'http://geobrain.csiss.gmu.edu/et/profile_ET_fcst'
# contrust the json for the single pixel calculation
request_body = [{"longitude":"-96.4396500","latitude":"41.1796700","starttime":"20190411","endtime":"20191027","planttime":"20190420","crop_type":"1"}]
#request_body = [{"longitude":"-98","latitude":"40","starttime":"20210101","endtime":"20210121","planttime":"20210105","crop_type":"1"}]
#request_body = [{"longitude":"-98","latitude":"40","starttime":"20200601","endtime":"20210105","planttime":"20200420","crop_type":"1"}]
# post request
result4 = requests.post(url=url, json=request_body)
ET_json_single = result4.text
print(ET_json_single)

# polygon statistics for daily file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_histogram_statistics_MLET_FCST'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"ET_forecast_20200529.tif","minValue":"0","maxValue":"15","step_num":"10"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result4_2 = requests.post(url=url, json=request_body)
polygon_statistics = result4_2.text
print(polygon_statistics)

# polygon download for daily file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_download_MLET_FCST'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"ET_forecast_20200529.tif"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result4_3 = requests.post(url=url, json=request_body)
download_x = result4_3.headers
print(download_x)

# PDF for daily file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_PDF_MLET_FCST'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"ET_forecast_20200529.tif"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result4_4 = requests.post(url=url, json=request_body)
download_x = result4_4.headers
print(download_x)

# CountyID statistics for daily file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_histogram_statistics_MLET_FCST'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","layername":"ET_forecast_20200529.tif","minValue":"0","maxValue":"15","step_num":"10"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result4_5 = requests.post(url=url, json=request_body)
polygon_statistics = result4_5.text
print(polygon_statistics)

# CountyID dowload for daily file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_download_MLET_FCST'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","layername":"ET_forecast_20200529.tif"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result4_6 = requests.post(url=url, json=request_body)
download_x = result4_6.headers
print(download_x)

# CountyID PDF for daily file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_PDF_MLET_FCST'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","layername":"ET_forecast_20200529.tif"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result4_7 = requests.post(url=url, json=request_body)
download_x = result4_7.headers
print(download_x)

# server address
url = 'http://geobrain.csiss.gmu.edu/et/profile_SM_fcst'
# contrust the json for the single pixel calculation
request_body = [{"longitude":"-98","latitude":"40","starttime":"20210102","endtime":"20210124","planttime":"20210120","crop_type":"1"}]
#request_body = [{"longitude":"-98","latitude":"40","starttime":"20210101","endtime":"20210121","planttime":"20210105","crop_type":"1"}]
#request_body = [{"longitude":"-98","latitude":"40","starttime":"20200601","endtime":"20210105","planttime":"20200420","crop_type":"1"}]
# post request
result5 = requests.post(url=url, json=request_body)
download_x = result5.text
df0_7=pd.read_csv(io.StringIO(download_x))
print(ET_json_single)

# polygon statistics for daily file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_histogram_statistics_MLSM_FCST'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"SM1_forecast_20200529.tif","minValue":"0","maxValue":"1","step_num":"10"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"SM2_forecast_20200529.tif","minValue":"0","maxValue":"1","step_num":"10"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"SM3_forecast_20200529.tif","minValue":"0","maxValue":"1","step_num":"10"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result5_2 = requests.post(url=url, json=request_body)
polygon_statistics = result5_2.text
print(polygon_statistics)

# polygon download for daily file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_download_MLSM_FCST'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"SM1_forecast_20200529.tif"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"SM2_forecast_20200529.tif"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"SM3_forecast_20200529.tif"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result5_3 = requests.post(url=url, json=request_body)
download_x = result5_3.headers
print(download_x)

# polygon download for daily file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_PDF_MLSM_FCST'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"SM1_forecast_20200529.tif"}]
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"SM2_forecast_20200529.tif"}]
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"SM3_forecast_20200529.tif"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result5_4 = requests.post(url=url, json=request_body)
download_x = result5_4.headers
print(download_x)

# CountyID statistics for daily file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_histogram_statistics_MLSM_FCST'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","layername":"SM1_forecast_20200529.tif","minValue":"0","maxValue":"1","step_num":"10"}]
request_body = [{"countyID":"31047","layername":"SM2_forecast_20200529.tif","minValue":"0","maxValue":"1","step_num":"10"}]
request_body = [{"countyID":"31047","layername":"SM3_forecast_20200529.tif","minValue":"0","maxValue":"1","step_num":"10"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result5_5 = requests.post(url=url, json=request_body)
polygon_statistics = result5_5.text
print(polygon_statistics)

# CountyID dowload for daily file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_download_MLSM_FCST'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","layername":"SM1_forecast_20200529.tif"}]
request_body = [{"countyID":"31047","layername":"SM2_forecast_20200529.tif"}]
request_body = [{"countyID":"31047","layername":"SM3_forecast_20200529.tif"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result5_6 = requests.post(url=url, json=request_body)
download_x = result5_6.headers
print(download_x)

# CountyID dowload for daily file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_PDF_MLSM_FCST'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","layername":"SM1_forecast_20200529.tif"}]
request_body = [{"countyID":"31047","layername":"SM2_forecast_20200529.tif"}]
request_body = [{"countyID":"31047","layername":"SM3_forecast_20200529.tif"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result5_7 = requests.post(url=url, json=request_body)
download_x = result5_7.headers
print(download_x)
'''
# server address
url = 'http://geobrain.csiss.gmu.edu/et/single_pixel_ET_PRE'
# contrust the json for the single pixel calculation
request_body = [{"longitude":"-98","latitude":"40","year":"2020","day":"296","day_planting":"90","crop_type":"1"}]
# post request
result2 = requests.post(url=url, json=request_body)
ET_json_single = result2.text
# print the json
print('the json for the single samples case')
print(ET_json_single)
#print the corresponding dataframe
data_single = pd.read_json(ET_json_single)
print('the dataframe for the single samples case')
print(data_single)

# server address
url = 'http://geobrain.csiss.gmu.edu/et/multiple_pixel_ET'
request_body = [{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"290","day_planting":"100","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"294","day_planting":"105","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"292","day_planting":"106","crop_type":"1"}]
# post request
result3 = requests.post(url=url, json=request_body)
ET_json_multi = result3.text
# print the json
print('the json for the multiple samples case')
print(ET_json_multi)
#print the corresponding dataframe
data_multi = pd.read_json(ET_json_multi)
print('the dataframe for the multiple samples case')
print(data_multi)

# server address
url = 'http://geobrain.csiss.gmu.edu/et/multiple_pixel_ET_NRT'
request_body = [{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"295","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"289","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"294","day_planting":"96","crop_type":"1"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"295","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"289","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"294","day_planting":"96","crop_type":"1"}]'
# post request
result4 = requests.post(url=url, json=request_body)
ET_json_multi = result4.text
# print the json
print('the json for the multiple samples case')
print(ET_json_multi)
#print the corresponding dataframe
data_multi = pd.read_json(ET_json_multi)
print('the dataframe for the multiple samples case')
print(data_multi)

# server address
url = 'http://geobrain.csiss.gmu.edu/et/multiple_pixel_ET_PRE'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"295","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day":"296","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day":"294","day_planting":"96","crop_type":"1"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result5 = requests.post(url=url, json=request_body)
ET_json_multi = result5.text
# print the json
print('the json for the multiple samples case')
print(ET_json_multi)
#print the corresponding dataframe
data_multi = pd.read_json(ET_json_multi)
print('the dataframe for the multiple samples case')
print(data_multi)
'''
# polygon statistics for daily file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_histogram_statistics_Daily_HRLDAS_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"Daily_ET_20210101.tif","minValue":"0","maxValue":"15","step_num":"10","crop_only":"true"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"Daily_ET_20210101.tif","minValue":"0","maxValue":"15","step_num":"10","crop_only":"false"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result6 = requests.post(url=url, json=request_body)
polygon_statistics = result6.text
print(polygon_statistics)

# polygon download for daily file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_download_HRLDAS_ANA_Daily'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"Daily_ET_20200731.tif","crop_only":"true"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"Daily_ET_20200731.tif","crop_only":"false"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result6_1 = requests.post(url=url, json=request_body)
download_x = result6_1.headers
print(download_x)

# polygon download for daily file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_PDF_HRLDAS_ANA_Daily'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"Daily_ET_20200731.tif","crop_only":"true"}]
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"Daily_PREP_20200731.tif","crop_only":"false"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result6_11 = requests.post(url=url, json=request_body)
download_x = result6_11.headers
print(download_x)

# CountyID statistics for daily file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_histogram_statistics_Daily_HRLDAS_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","layername":"Daily_ET_20210101.tif","minValue":"0","maxValue":"15","step_num":"10","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"Daily_ET_20210101.tif","minValue":"0","maxValue":"15","step_num":"10","crop_only":"false"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result6_2 = requests.post(url=url, json=request_body)
polygon_statistics = result6_2.text
print(polygon_statistics)

# CountyID dowload for daily file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_download_HRLDAS_ANA_Daily'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","layername":"Daily_ET_20200731.tif","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"Daily_ET_20200731.tif","crop_only":"false"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result6_3 = requests.post(url=url, json=request_body)
download_x = result6_3.headers
print(download_x)

# CountyID dowload for daily file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_PDF_HRLDAS_ANA_Daily'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","layername":"Daily_ET_20200731.tif","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"Daily_PREP_20200731.tif","crop_only":"false"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result6_31 = requests.post(url=url, json=request_body)
download_x = result6_31.headers
print(download_x)

# profil for daily Daily_HRLDAS_ANA
url = 'http://geobrain.csiss.gmu.edu/et/profile_Daily_HRLDAS_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-103"],"latitude":["42"],"starttime":"20200205","endtime":"20210102","paraname":"ET"}]
request_body = [{"longitude":["-100", "-98"],"latitude":["40", "41"],"starttime":"20201205","endtime":"20201212","paraname":"ET"}]
request_body = [{"longitude":["-98"],"latitude":["41"],"starttime":"20201205","endtime":"20201212","paraname":"PREP"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result6_4 = requests.post(url=url, json=request_body)
polygon_statistics = result6_4.text
print(polygon_statistics)

# profil for daily Daily_HRLDAS_ANA
url = 'http://geobrain.csiss.gmu.edu/et/profile_Daily_HRLDAS_ANA_allR'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-98"],"latitude":["40"],"starttime":"20200205","endtime":"20210102"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result6_5 = requests.post(url=url, json=request_body)
text6_5 = result6_5.text
df6_5=pd.read_csv(io.StringIO(text6_5))
print(df6_5)

# polygon statistics for daily forecast file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_histogram_statistics_Daily_HRLDAS_FORE'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"foldername":"2021021300","layername":"Daily_GFS_PREP_20210217.tif","minValue":"0","maxValue":"1","step_num":"10","crop_only":"true"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"foldername":"2021021300","layername":"Daily_GFS_PREP_20210217.tif","minValue":"0","maxValue":"1","step_num":"10","crop_only":"false"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result6_6 = requests.post(url=url, json=request_body)
polygon_statistics = result6_6.text
print(polygon_statistics)

# polygon download for daily file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_download_HRLDAS_FORE_Daily'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"foldername":"2021021300","layername":"Daily_GFS_PREP_20210217.tif","crop_only":"true"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"foldername":"2021021300","layername":"Daily_GFS_PREP_20210217.tif","crop_only":"false"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result6_7 = requests.post(url=url, json=request_body)
download_x = result6_7.headers
print(download_x)

# polygon download for daily file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_PDF_HRLDAS_FORE_Daily'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"foldername":"2021021300","layername":"Daily_GFS_PREP_20210217.tif","crop_only":"true"}]
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"foldername":"2021021300","layername":"Daily_GFS_PREP_20210217.tif","crop_only":"false"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result6_71 = requests.post(url=url, json=request_body)
download_x = result6_71.headers
print(download_x)

# CountyID statistics for daily file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_histogram_statistics_Daily_HRLDAS_FORE'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","foldername":"2021021300","layername":"Daily_GFS_PREP_20210217.tif","minValue":"0","maxValue":"1","step_num":"10","crop_only":"true"}]
request_body = [{"countyID":"31047","foldername":"2021021300","layername":"Daily_GFS_PREP_20210217.tif","minValue":"0","maxValue":"1","step_num":"10","crop_only":"false"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result6_8 = requests.post(url=url, json=request_body)
polygon_statistics = result6_8.text
print(polygon_statistics)

# CountyID dowload for daily file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_download_HRLDAS_FORE_Daily'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","foldername":"2021021300","layername":"Daily_GFS_PREP_20210217.tif","crop_only":"true"}]
request_body = [{"countyID":"31047","foldername":"2021021300","layername":"Daily_GFS_PREP_20210217.tif","crop_only":"false"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result6_9 = requests.post(url=url, json=request_body)
download_x = result6_9.headers
print(download_x)

# CountyID dowload for daily file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_PDF_HRLDAS_FORE_Daily'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","foldername":"2021021300","layername":"Daily_GFS_PREP_20210217.tif","crop_only":"true"}]
request_body = [{"countyID":"31047","foldername":"2021021300","layername":"Daily_GFS_PREP_20210217.tif","crop_only":"false"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result6_91 = requests.post(url=url, json=request_body)
download_x = result6_91.headers
print(download_x)

# profil for daily Daily_HRLDAS_FORECAST
url = 'http://geobrain.csiss.gmu.edu/et/profile_Daily_HRLDAS_FORE'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
#request_body = [{"longitude":["-103"],"latitude":["42"],"starttime":"20200205","endtime":"20210102","paraname":"ET"}]
#request_body = [{"longitude":["-100", "-98"],"latitude":["40", "41"],"starttime":"20201205","endtime":"20201212","paraname":"ET"}]
request_body = [{"longitude":["-98"],"latitude":["41"],"foldername":"2021021300","starttime":"20210213","endtime":"20210222","paraname":"PREP"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result6_10 = requests.post(url=url, json=request_body)
polygon_statistics = result6_10.text
print(polygon_statistics)

# polygon statistics for daily file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_histogram_statistics_ETSM_ML'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"date":"20210701","paraname": "ET", "minValue":"0","maxValue":"15","step_num":"10","crop_only":"true"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"date":"20210701","paraname": "SM1", "minValue":"0","maxValue":"1","step_num":"10","crop_only":"true"}]
#request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"Daily_ET_20210101.tif","minValue":"0","maxValue":"15","step_num":"10","crop_only":"false"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result666 = requests.post(url=url, json=request_body)
text666 = result666.text
df666=pd.read_csv(io.StringIO(text666))
print(df666)

# polygon download for daily file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_download_ETSM_ML'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"date":"20210701","paraname": "ET","crop_only":"true"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"date":"20210701","paraname": "SM1","crop_only":"true"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result666_1 = requests.post(url=url, json=request_body)
download_x = result666_1.headers
print(download_x)

# polygon download for daily file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_PDF_ETSM_ML'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"date":"20210701","paraname": "ET","crop_only":"true"}]
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"date":"20210701","paraname": "SM1","crop_only":"false"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result666_2 = requests.post(url=url, json=request_body)
download_x = result666_2.headers
print(download_x)

# CountyID statistics for daily file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_histogram_statistics_ETSM_ML'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","date":"20210701","paraname": "ET","minValue":"0","maxValue":"15","step_num":"10","crop_only":"true"}]
request_body = [{"countyID":"31047","date":"20210701","paraname": "SM2","minValue":"0","maxValue":"1","step_num":"10","crop_only":"false"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result666_3 = requests.post(url=url, json=request_body)
text666_3 = result666_3.text
df666_3=pd.read_csv(io.StringIO(text666_3))
print(df666_3)

# CountyID dowload for daily file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_download_ETSM_ML'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","date":"20210701","paraname": "ET","crop_only":"true"}]
request_body = [{"countyID":"31047","date":"20210701","paraname": "SM1","crop_only":"false"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result666_4 = requests.post(url=url, json=request_body)
download_x = result666_4.headers
print(download_x)

# polygon download for daily file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_PDF_ETSM_ML'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","date":"20210701","paraname": "ET","crop_only":"true"}]
request_body = [{"countyID":"31047","date":"20210701","paraname": "SM1","crop_only":"false"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result666_5 = requests.post(url=url, json=request_body)
download_x = result666_5.headers
print(download_x)

# profil for daily Daily_HRLDAS_FORECAST
url = 'http://geobrain.csiss.gmu.edu/et/profile_ETSM_ML'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
#request_body = [{"longitude":["-103"],"latitude":["42"],"starttime":"20200205","endtime":"20210102","paraname":"ET"}]
#request_body = [{"longitude":["-100", "-98"],"latitude":["40", "41"],"starttime":"20201205","endtime":"20201212","paraname":"ET"}]
request_body = [{"longitude":"-96.4767","latitude":"41.1651","starttime":"20200401","endtime":"20201031"}]
request_body = [{"longitude":"-96.4701","latitude":"41.1649","starttime":"20200401","endtime":"20201031"}]
request_body = [{"longitude":"-96.4397","latitude":"41.1797","starttime":"20200401","endtime":"20201031"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result666_6 = requests.post(url=url, json=request_body)
text666_6 = result666_6.text
df666_6=pd.read_csv(io.StringIO(text666_6))
print(df666_6)

# polygon statistics for daily file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_histogram_statistics_ETSM_ML_30'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-99", "-98", "-98", "-99", "-99"],"latitude":["41", "41", "42", "42", "41"],"date":"20180701","paraname": "ET", "minValue":"0","maxValue":"15","step_num":"10","crop_only":"true"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"date":"20180701","paraname": "SM1", "minValue":"0","maxValue":"1","step_num":"10","crop_only":"true"}]
#request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"Daily_ET_20210101.tif","minValue":"0","maxValue":"15","step_num":"10","crop_only":"false"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result666_7 = requests.post(url=url, json=request_body)
text666_7 = result666_7.text
df666_7=pd.read_csv(io.StringIO(text666_7))
print(df666_7)

# polygon statistics for hourly file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_histogram_statistics_Hourly_HRLDAS_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"M_2021010316.LDASOUT_DOMAIN1","paraname":"ET","minValue":"0","maxValue":"1","step_num":"10","crop_only":"true"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"M_2020073016.LDASOUT_DOMAIN1","paraname":"SM1","minValue":"0","maxValue":"1","step_num":"10","crop_only":"true"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"M_2020073016.LDASOUT_DOMAIN1","paraname":"SM2","minValue":"0","maxValue":"1","step_num":"10","crop_only":"true"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"M_2020073016.LDASOUT_DOMAIN1","paraname":"SM3","minValue":"0","maxValue":"1","step_num":"10","crop_only":"true"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"M_2020073016.LDASOUT_DOMAIN1","paraname":"SM4","minValue":"0","maxValue":"1","step_num":"10","crop_only":"true"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"M_2020073016.LDASOUT_DOMAIN1","paraname":"SM4","minValue":"0","maxValue":"1","step_num":"10","crop_only":"false"}]

request_body = [{"longitude":["-100.31242993623378","-99.41949051371522","-99.41949051371522","-100.31242993623378","-100.31242993623378"],"latitude":["41.637398112195164","41.637398112195164","42.58711361388327","42.58711361388327","41.637398112195164"],"layername":"M_2020112411.LDASOUT_DOMAIN1","paraname":"SM1","minValue":"0","maxValue":"0.5","step_num":"10","crop_only":"true"}]
# post request
result7 = requests.post(url=url, json=request_body)
polygon_statistics = result7.text
print(polygon_statistics)

# polygon statistics for hourly file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_download_Hourly_HRLDAS_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"M_2021010316.LDASOUT_DOMAIN1","paraname":"ET","crop_only":"true"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"M_2020073016.LDASOUT_DOMAIN1","paraname":"SM1","crop_only":"true"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"M_2020073016.LDASOUT_DOMAIN1","paraname":"SM2","crop_only":"true"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"M_2020073016.LDASOUT_DOMAIN1","paraname":"SM3","crop_only":"true"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"M_2020073016.LDASOUT_DOMAIN1","paraname":"SM4","crop_only":"true"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"M_2020073016.LDASOUT_DOMAIN1","paraname":"SM4","crop_only":"false"}]

request_body = [{"longitude":["-100.31242993623378","-99.41949051371522","-99.41949051371522","-100.31242993623378","-100.31242993623378"],"latitude":["41.637398112195164","41.637398112195164","42.58711361388327","42.58711361388327","41.637398112195164"],"layername":"M_2020112411.LDASOUT_DOMAIN1","paraname":"SM1","crop_only":"true"}]
# post request
result7_1 = requests.post(url=url, json=request_body)
download_x = result7_1.headers
print(download_x)

# polygon statistics for hourly file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_PDF_Hourly_HRLDAS_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"M_2021010316.LDASOUT_DOMAIN1","paraname":"ET","crop_only":"true"}]
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"M_2020073016.LDASOUT_DOMAIN1","paraname":"SM1","crop_only":"true"}]
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"M_2020073016.LDASOUT_DOMAIN1","paraname":"SM2","crop_only":"true"}]
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"M_2020073016.LDASOUT_DOMAIN1","paraname":"SM3","crop_only":"true"}]
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"M_2020073016.LDASOUT_DOMAIN1","paraname":"SM4","crop_only":"true"}]
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"M_2020073016.LDASOUT_DOMAIN1","paraname":"SM4","crop_only":"false"}]

request_body = [{"longitude":["-100.31242993623378","-99.41949051371522","-99.41949051371522","-100.31242993623378","-100.31242993623378"],"latitude":["41.637398112195164","41.637398112195164","42.58711361388327","42.58711361388327","41.637398112195164"],"layername":"M_2020112411.LDASOUT_DOMAIN1","paraname":"SM1","crop_only":"true"}]
# post request
result7_11 = requests.post(url=url, json=request_body)
download_x = result7_11.headers
print(download_x)

# CountyID statistics for hourly HRLDAS ANA file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_histogram_statistics_Hourly_HRLDAS_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","layername":"M_2021010316.LDASOUT_DOMAIN1","paraname":"ET","minValue":"0","maxValue":"1","step_num":"10","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"M_2020073016.LDASOUT_DOMAIN1","paraname":"SM1","minValue":"0","maxValue":"1","step_num":"10","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"M_2020073016.LDASOUT_DOMAIN1","paraname":"SM2","minValue":"0","maxValue":"1","step_num":"10","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"M_2020073016.LDASOUT_DOMAIN1","paraname":"SM3","minValue":"0","maxValue":"1","step_num":"10","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"M_2020073016.LDASOUT_DOMAIN1","paraname":"SM4","minValue":"0","maxValue":"1","step_num":"10","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"M_2020073016.LDASOUT_DOMAIN1","paraname":"SM4","minValue":"0","maxValue":"1","step_num":"10","crop_only":"false"}]
# post request
result7_2 = requests.post(url=url, json=request_body)
polygon_statistics = result7_2.text
print(polygon_statistics)

# CountyID download for hourly HRLDAS ANA file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_download_Hourly_HRLDAS_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","layername":"M_2020073016.LDASOUT_DOMAIN1","paraname":"ET","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"M_2020073016.LDASOUT_DOMAIN1","paraname":"SM1","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"M_2020073016.LDASOUT_DOMAIN1","paraname":"SM2","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"M_2020073016.LDASOUT_DOMAIN1","paraname":"SM3","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"M_2020073016.LDASOUT_DOMAIN1","paraname":"SM4","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"M_2020073016.LDASOUT_DOMAIN1","paraname":"SM4","crop_only":"false"}]
# post request
result7_3 = requests.post(url=url, json=request_body)
download_x = result7_3.headers
print(download_x)

# CountyID download for hourly HRLDAS ANA file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_PDF_Hourly_HRLDAS_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","layername":"M_2020073016.LDASOUT_DOMAIN1","paraname":"ET","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"M_2020073016.LDASOUT_DOMAIN1","paraname":"SM1","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"M_2020073016.LDASOUT_DOMAIN1","paraname":"SM2","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"M_2020073016.LDASOUT_DOMAIN1","paraname":"SM3","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"M_2020073016.LDASOUT_DOMAIN1","paraname":"SM4","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"M_2020073016.LDASOUT_DOMAIN1","paraname":"SM4","crop_only":"false"}]
# post request
result7_31 = requests.post(url=url, json=request_body)
download_x = result7_31.headers
print(download_x)

# profile statistics for hourly HRLDAS_ANA
url = 'http://geobrain.csiss.gmu.edu/et/profile_Hourly_HRLDAS_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-100", "-98"],"latitude":["41", "41"],"starttime":"2020120500","endtime":"2020121200","paraname":"ET"}]
request_body = [{"longitude":["-100"],"latitude":["41"],"starttime":"2020122800","endtime":"2021010200","paraname":"ET"}]
request_body = [{"longitude":["-100", "-98"],"latitude":["41", "41"],"starttime":"2020120500","endtime":"2020121200","paraname":"SM4"}]
request_body = [{"longitude":["-100"],"latitude":["41"],"starttime":"2020122800","endtime":"2021010200","paraname":"SM4"}]
# post request
result7_4 = requests.post(url=url, json=request_body)
polygon_statistics = result7_4.text
print(polygon_statistics)

# profile statistics for hourly HRLDAS_ANA all
url = 'http://geobrain.csiss.gmu.edu/et/profile_Hourly_HRLDAS_ANA_allR'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-100"],"latitude":["41"],"starttime":"2020022800","endtime":"2021010500"}]
# post request
result7_5 = requests.post(url=url, json=request_body)
text7_5 = result7_5.text
df7_5=pd.read_csv(io.StringIO(text7_5))
print(df7_5)

# profile statistics for hourly HRLDAS_ANA certain hour
url = 'http://geobrain.csiss.gmu.edu/et/profile_Hourly_HRLDAS_ANA_CH'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-100"],"latitude":["41"],"starttime":"20190401","endtime":"20191031","hour":"16"}]
# post request
result7_6 = requests.post(url=url, json=request_body)
text7_6 = result7_6.text
df7_6=pd.read_csv(io.StringIO(text7_6))
print(df7_6)

# polygon statistics for hourly file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_histogram_statistics_Hourly_NWM'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"2021010200.LDASIN_DOMAIN1","paraname":"t2d_nwm","minValue":"250","maxValue":"350","step_num":"10","crop_only":"true"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"2020111600.LDASIN_DOMAIN1","paraname":"psfc_nwm","minValue":"80000","maxValue":"105000","step_num":"10","crop_only":"true"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"2020111600.LDASIN_DOMAIN1","paraname":"rainrate_nwm","minValue":"0","maxValue":"1","step_num":"10","crop_only":"true"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"2020111600.LDASIN_DOMAIN1","paraname":"rainrate_nwm","minValue":"0","maxValue":"1","step_num":"10","crop_only":"false"}]
# post request
result8 = requests.post(url=url, json=request_body)
polygon_statistics = result8.text
print(polygon_statistics)

# polygon download for hourly file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_download_Hourly_NWM'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"2020111600.LDASIN_DOMAIN1","paraname":"t2d_nwm","crop_only":"true"}]
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"2020111600.LDASIN_DOMAIN1","paraname":"psfc_nwm","crop_only":"true"}]
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"2020111600.LDASIN_DOMAIN1","paraname":"rainrate_nwm","crop_only":"true"}]
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"2020111600.LDASIN_DOMAIN1","paraname":"precipitation_nwm","crop_only":"false"}]
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"2020111600.LDASIN_DOMAIN1","paraname":"q2d_nwm","crop_only":"false"}]
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"2020111600.LDASIN_DOMAIN1","paraname":"swdown_nwm","crop_only":"false"}]
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"2020111600.LDASIN_DOMAIN1","paraname":"lwdown_nwm","crop_only":"false"}]
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"2020111600.LDASIN_DOMAIN1","paraname":"u2d_nwm","crop_only":"false"}]
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"2020111600.LDASIN_DOMAIN1","paraname":"v2d_nwm","crop_only":"false"}]
# post request
result8_1 = requests.post(url=url, json=request_body)
download_x = result8_1.headers
print(download_x)

## polygon PDF for hourly hoully NWM data
url = 'http://geobrain.csiss.gmu.edu/et/polygon_PDF_Hourly_NWM'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"2020111600.LDASIN_DOMAIN1","paraname":"t2d_nwm","crop_only":"true"}]
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"2020111600.LDASIN_DOMAIN1","paraname":"psfc_nwm","crop_only":"true"}]
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"2020111600.LDASIN_DOMAIN1","paraname":"rainrate_nwm","crop_only":"true"}]
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"2020111600.LDASIN_DOMAIN1","paraname":"q2d_nwm","crop_only":"false"}]
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"2020111616.LDASIN_DOMAIN1","paraname":"swdown_nwm","crop_only":"false"}]
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"2020111600.LDASIN_DOMAIN1","paraname":"lwdown_nwm","crop_only":"false"}]
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"2020111600.LDASIN_DOMAIN1","paraname":"u2d_nwm","crop_only":"false"}]
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"2020111600.LDASIN_DOMAIN1","paraname":"v2d_nwm","crop_only":"true"}]
# post request
result8_11 = requests.post(url=url, json=request_body)
download_x = result8_11.headers
print(download_x)

# CountyID statistics for hourly NWM file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_histogram_statistics_Hourly_NWM'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","layername":"2021010200.LDASIN_DOMAIN1","paraname":"t2d_nwm","minValue":"250","maxValue":"350","step_num":"10","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"2020111600.LDASIN_DOMAIN1","paraname":"psfc_nwm","minValue":"80000","maxValue":"105000","step_num":"10","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"2020111600.LDASIN_DOMAIN1","paraname":"rainrate_nwm","minValue":"0","maxValue":"1","step_num":"10","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"2020111600.LDASIN_DOMAIN1","paraname":"rainrate_nwm","minValue":"0","maxValue":"1","step_num":"10","crop_only":"false"}]
# post request
result8_2 = requests.post(url=url, json=request_body)
polygon_statistics = result8_2.text
print(polygon_statistics)

# CountyID download for hourly NWN file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_download_Hourly_NWM'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","layername":"2020111600.LDASIN_DOMAIN1","paraname":"t2d_nwm","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"2020111600.LDASIN_DOMAIN1","paraname":"psfc_nwm","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"2020111600.LDASIN_DOMAIN1","paraname":"rainrate_nwm","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"2020111600.LDASIN_DOMAIN1","paraname":"rainrate_nwm","crop_only":"false"}]
# post request
result8_3 = requests.post(url=url, json=request_body)
download_x = result8_3.headers
print(download_x)

# CountyID PDF for hourly NWN file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_PDF_Hourly_NWM'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047", "layername":"2020111600.LDASIN_DOMAIN1","paraname":"t2d_nwm","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"2020111600.LDASIN_DOMAIN1","paraname":"psfc_nwm","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"2020111600.LDASIN_DOMAIN1","paraname":"rainrate_nwm","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"2020111600.LDASIN_DOMAIN1","paraname":"q2d_nwm","crop_only":"false"}]
request_body = [{"countyID":"31047","layername":"2020111616.LDASIN_DOMAIN1","paraname":"swdown_nwm","crop_only":"false"}]
request_body = [{"countyID":"31047","layername":"2020111600.LDASIN_DOMAIN1","paraname":"lwdown_nwm","crop_only":"false"}]
request_body = [{"countyID":"31047","layername":"2020111600.LDASIN_DOMAIN1","paraname":"u2d_nwm","crop_only":"false"}]
request_body = [{"countyID":"31047","layername":"2020111600.LDASIN_DOMAIN1","paraname":"v2d_nwm","crop_only":"false"}]
# post request
result8_31 = requests.post(url=url, json=request_body)
download_x = result8_31.headers
print(download_x)

# profile statistics for Hourly_NWM
url = 'http://geobrain.csiss.gmu.edu/et/profile_Hourly_NWM'
request_body = [{"longitude":["-100", "-98"],"latitude":["41", "41"],"starttime":"2020120500","endtime":"2020121200","paraname":"t2d_nwm"}]
request_body = [{"longitude":["-100"],"latitude":["41"],"starttime":"2020122800","endtime":"2021010200","paraname":"t2d_nwm"}]
request_body = [{"longitude":["-102", "-98"],"latitude":["41", "41"],"starttime":"2020120500","endtime":"2020121200","paraname":"psfc_nwm"}]
request_body = [{"longitude":["-102"],"latitude":["41"],"starttime":"2020120500","endtime":"2020121200","paraname":"psfc_nwm"}]
# post request
result8_4 = requests.get(url=url, json=request_body)
text8_4 = result8_4.text
df8_4=pd.read_csv(io.StringIO(text8_4))
print(df8_4)

# profile statistics for Hourly_NWM
url = 'http://geobrain.csiss.gmu.edu/et/profile_hourly_NWM_allR'
request_body = [{"longitude":["-100"],"latitude":["41"],"starttime":"2020122800","endtime":"2021010200"}]
# post request
result8_5 = requests.post(url=url, json=request_body)
text8_5 = result8_5.text
df8_5=pd.read_csv(io.StringIO(text8_5))
print(df8_5)

# profile statistics for Hourly_NWM
url = 'http://geobrain.csiss.gmu.edu/et/profile_Hourly_NWM_CH'
request_body = [{"longitude":["-100"],"latitude":["41"],"starttime":"20201001","endtime":"20210110","hour":"00"}]
# post request
result8_6 = requests.post(url=url, json=request_body)
text8_6 = result8_6.text
df8_6=pd.read_csv(io.StringIO(text8_6))
print(df8_6)

# profile statistics for Hourly_NWM reduced
url = 'http://geobrain.csiss.gmu.edu/et/profile_Hourly_NWM_CHR'
request_body = [{"longitude":["-100"],"latitude":["41"],"starttime":"20200220","endtime":"20210108","hour":"00"}]
# post request
result8_7 = requests.post(url=url, json=request_body)
text8_7 = result8_7.text
df8_7=pd.read_csv(io.StringIO(text8_7))
print(df8_7)

# polygon statistics for hourly HRLDAS FCST file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_histogram_statistics_Hourly_HRLDAS_FCST'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"M_2021010200.LDASOUT_DOMAIN1","foldername":"2021010100","paraname":"ET","minValue":"0","maxValue":"0.1","step_num":"10","crop_only":"true"}]
# post request
result9 = requests.post(url=url, json=request_body)
polygon_statistics = result9.text
print(polygon_statistics)

# polygon statistics for hourly file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_download_Hourly_HRLDAS_FCST'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"M_2021010200.LDASOUT_DOMAIN1","foldername":"2021010100","paraname":"ET","crop_only":"true"}]
# post request
result9_1 = requests.post(url=url, json=request_body)
download_x = result9_1.headers
print(download_x)

# polygon statistics for hourly file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_PDF_Hourly_HRLDAS_FCST'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"M_2021010200.LDASOUT_DOMAIN1","foldername":"2021010100","paraname":"ET","crop_only":"true"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"M_2021010200.LDASOUT_DOMAIN1","foldername":"2021010100","paraname":"SM2","crop_only":"true"}]
# post request
result9_11 = requests.post(url=url, json=request_body)
download_x = result9_11.headers
print(download_x)

# CountyID statistics for hourly HRLDAS FCST file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_histogram_statistics_Hourly_HRLDAS_FCST'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","layername":"M_2021010200.LDASOUT_DOMAIN1","foldername":"2021010100","paraname":"ET","minValue":"0","maxValue":"0.1","step_num":"10","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"M_2020112100.LDASOUT_DOMAIN1","foldername":"2020111600","paraname":"SM1","minValue":"0","maxValue":"1","step_num":"10","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"M_2020112100.LDASOUT_DOMAIN1","foldername":"2020111600","paraname":"SM2","minValue":"0","maxValue":"1","step_num":"10","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"M_2020112100.LDASOUT_DOMAIN1","foldername":"2020111600","paraname":"SM3","minValue":"0","maxValue":"1","step_num":"10","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"M_2020112100.LDASOUT_DOMAIN1","foldername":"2020111600","paraname":"SM4","minValue":"0","maxValue":"1","step_num":"10","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"M_2020112100.LDASOUT_DOMAIN1","foldername":"2020111600","paraname":"SM4","minValue":"0","maxValue":"1","step_num":"10","crop_only":"false"}]
# post request
result9_2 = requests.post(url=url, json=request_body)
polygon_statistics = result9_2.text
print(polygon_statistics)

# CountyID download for hourly HRLDAS FCST file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_download_Hourly_HRLDAS_FCST'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","layername":"M_2021010200.LDASOUT_DOMAIN1","foldername":"2021010100","paraname":"ET","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"M_2020112100.LDASOUT_DOMAIN1","foldername":"2020111600","paraname":"SM1","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"M_2020112100.LDASOUT_DOMAIN1","foldername":"2020111600","paraname":"SM2","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"M_2020112100.LDASOUT_DOMAIN1","foldername":"2020111600","paraname":"SM3","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"M_2020112100.LDASOUT_DOMAIN1","foldername":"2020111600","paraname":"SM4","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"M_2020112100.LDASOUT_DOMAIN1","foldername":"2020111600","paraname":"SM4","crop_only":"false"}]
# post request
result9_3 = requests.post(url=url, json=request_body)
download_x = result9_3.headers
print(download_x)

# CountyID download for hourly HRLDAS FCST file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_PDF_Hourly_HRLDAS_FCST'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","layername":"M_2021010200.LDASOUT_DOMAIN1","foldername":"2021010100","paraname":"ET","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"M_2020112100.LDASOUT_DOMAIN1","foldername":"2020111600","paraname":"SM1","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"M_2020112100.LDASOUT_DOMAIN1","foldername":"2020111600","paraname":"SM2","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"M_2020112100.LDASOUT_DOMAIN1","foldername":"2020111600","paraname":"SM3","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"M_2020112100.LDASOUT_DOMAIN1","foldername":"2020111600","paraname":"SM4","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"M_2020112100.LDASOUT_DOMAIN1","foldername":"2020111600","paraname":"SM4","crop_only":"false"}]
# post request
result9_31 = requests.post(url=url, json=request_body)
download_x = result9_31.headers
print(download_x)

# profile for hourly HRLDAS_FCST
url = 'http://geobrain.csiss.gmu.edu/et/profile_Hourly_HRLDAS_FCST'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-102", "-98"],"latitude":["40", "40"],"starttime":"2020120501","endtime":"2020121000","foldername":"2020120500","paraname":"ET"}]
request_body = [{"longitude":["-102"],"latitude":["40"],"starttime":"2020123101","endtime":"2021010200","foldername":"2020123000","paraname":"ET"}]
request_body = [{"longitude":["-102", "-98"],"latitude":["40", "40"],"starttime":"2020120501","endtime":"2020121000","foldername":"2020120500","paraname":"SM4"}]
request_body = [{"longitude":["-102"],"latitude":["40"],"starttime":"2020120501","endtime":"2020121000","foldername":"2020120500","paraname":"SM4"}]
# post request
result9_4 = requests.post(url=url, json=request_body)
download_x = result9_4.text
print(download_x)

# profile for hourly HRLDAS_FCST
url = 'http://geobrain.csiss.gmu.edu/et/profile_Hourly_HRLDAS_FCST_allR'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-102"],"latitude":["40"],"starttime":"2020123001","endtime":"2021010323","foldername":"2020123000"}]
# post request
result9_5 = requests.post(url=url, json=request_body)
text9_5 = result9_5.text
df9_5=pd.read_csv(io.StringIO(text9_5))
print(df9_5)

# profile for hourly HRLDAS_FCST
url = 'http://geobrain.csiss.gmu.edu/et/profile_Hourly_HRLDAS_FCST_CH'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-102"],"latitude":["40"],"starttime":"20201231","endtime":"20210104","foldername":"2020123000","hour":"00"}]
# post request
result9_6 = requests.post(url=url, json=request_body)
text9_6 = result9_6.text
df9_6=pd.read_csv(io.StringIO(text9_6))
print(df9_6)

# profile for hourly HRLDAS_FCST
url = 'http://geobrain.csiss.gmu.edu/et/profile_Hourly_HRLDAS_FCST_year'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
#request_body = [{"longitude":["-102", "-98"],"latitude":["40", "40"],"starttime":"2020120501","endtime":"2020121000","foldername":"2020120500","paraname":"ET"}]
request_body = [{"longitude":["-102"],"latitude":["40"],"starttime":"20201231","endtime":"20210102","hour":"16"}]
#request_body = [{"longitude":["-102", "-98"],"latitude":["40", "40"],"starttime":"2020120501","endtime":"2020121000","foldername":"2020120500","paraname":"SM4"}]
request_body = [{"longitude":["-102"],"latitude":["40"],"starttime":"20200401","endtime":"20201030","hour":"16"}]
# post request
result9_7 = requests.post(url=url, json=request_body)
download_x = result9_7.text
df0_7=pd.read_csv(io.StringIO(download_x))
print(df0_7)

# polygon statistics for hourly GFS file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_histogram_statistics_Hourly_GFS'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"2021010200.LDASIN_DOMAIN1","foldername":"2021010100","paraname":"t2d_gfs","minValue":"280","maxValue":"290","step_num":"10","crop_only":"true"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"2020112100.LDASIN_DOMAIN1","foldername":"2020111600","paraname":"rainrate_gfs","minValue":"0","maxValue":"1","step_num":"10","crop_only":"true"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"2020112100.LDASIN_DOMAIN1","foldername":"2020111600","paraname":"rainrate_gfs","minValue":"0","maxValue":"1","step_num":"10","crop_only":"false"}]
# post request
result10 = requests.post(url=url, json=request_body)
polygon_statistics = result10.text
print(polygon_statistics)

# polygon download for hourly file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_download_Hourly_GFS'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"2021010200.LDASIN_DOMAIN1","foldername":"2021010100","paraname":"t2d_gfs","crop_only":"true"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"2020112100.LDASIN_DOMAIN1","foldername":"2020111600","paraname":"rainrate_gfs","crop_only":"true"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"2020112100.LDASIN_DOMAIN1","foldername":"2020111600","paraname":"rainrate_gfs","crop_only":"false"}]
# post request
result10_1 = requests.post(url=url, json=request_body)
download_x = result10_1.headers
print(download_x)

# polygon PDF for hourly GFS file
url = 'http://geobrain.csiss.gmu.edu/et/polygon_PDF_Hourly_GFS'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"2021010200.LDASIN_DOMAIN1","foldername":"2021010100","paraname":"t2d_gfs","crop_only":"true"}]
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"2020112100.LDASIN_DOMAIN1","foldername":"2020111600","paraname":"rainrate_gfs","crop_only":"true"}]
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"2020112100.LDASIN_DOMAIN1","foldername":"2020111600","paraname":"q2d_gfs","crop_only":"false"}]
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"2020112100.LDASIN_DOMAIN1","foldername":"2020111600","paraname":"u2d_gfs","crop_only":"false"}]
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"2020112100.LDASIN_DOMAIN1","foldername":"2020111600","paraname":"lwdown_gfs","crop_only":"false"}]
# post request
result10_11 = requests.post(url=url, json=request_body)
download_x = result10_11.headers
print(download_x)

# CountyID statistics for hourly GFS file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_histogram_statistics_Hourly_GFS'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","layername":"2021010200.LDASIN_DOMAIN1","foldername":"2021010100","paraname":"t2d_gfs","minValue":"280","maxValue":"290","step_num":"10","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"2021010200.LDASIN_DOMAIN1","foldername":"2021010100","paraname":"rainrate_gfs","minValue":"0","maxValue":"1","step_num":"10","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"2021010200.LDASIN_DOMAIN1","foldername":"2021010100","paraname":"rainrate_gfs","minValue":"0","maxValue":"1","step_num":"10","crop_only":"false"}]
# post request
result10_2 = requests.post(url=url, json=request_body)
polygon_statistics = result10_2.text
print(polygon_statistics)

# CountyID download for hourly GFS file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_download_Hourly_GFS'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","layername":"2021010200.LDASIN_DOMAIN1","foldername":"2021010100","paraname":"t2d_gfs","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"2021010200.LDASIN_DOMAIN1","foldername":"2021010100","paraname":"rainrate_gfs","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"2021010200.LDASIN_DOMAIN1","foldername":"2021010100","paraname":"rainrate_gfs","crop_only":"false"}]
# post request
result10_3 = requests.post(url=url, json=request_body)
download_x = result10_3.headers
print(download_x)

# CountyID download for hourly GFS file
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_PDF_Hourly_GFS'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","layername":"2021010200.LDASIN_DOMAIN1","foldername":"2021010100","paraname":"t2d_gfs","crop_only":"false"}]
request_body = [{"countyID":"31047","layername":"2020112100.LDASIN_DOMAIN1","foldername":"2020111600","paraname":"rainrate_gfs","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"2020112100.LDASIN_DOMAIN1","foldername":"2020111600","paraname":"q2d_gfs","crop_only":"false"}]
request_body = [{"countyID":"31047","layername":"2020112100.LDASIN_DOMAIN1","foldername":"2020111600","paraname":"u2d_gfs","crop_only":"false"}]
request_body = [{"countyID":"31047","layername":"2020112100.LDASIN_DOMAIN1","foldername":"2020111600","paraname":"lwdown_gfs","crop_only":"false"}]
# post request
result10_31 = requests.post(url=url, json=request_body)
download_x = result10_31.headers
print(download_x)

# profile download for hourly Hourly_GFS
url = 'http://geobrain.csiss.gmu.edu/et/profile_Hourly_GFS'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-100", "-98"],"latitude":["41", "41"],"starttime":"2020120501","endtime":"2020121000","foldername":"2020120500","paraname":"t2d_gfs"}]
request_body = [{"longitude":["-100"],"latitude":["41"],"starttime":"2020120501","endtime":"2020121000","foldername":"2020120500","paraname":"t2d_gfs"}]
request_body = [{"longitude":["-100"],"latitude":["41"],"starttime":"2020120501","endtime":"2020121000","foldername":"2020120500","paraname":"swdown_gfs"}]
request_body = [{"longitude":["-100", "-98"],"latitude":["41", "41"],"starttime":"2020120501","endtime":"2020121000","foldername":"2020120500","paraname":"rainrate_gfs"}]
request_body = [{"longitude":["-100"],"latitude":["41"],"starttime":"2020120501","endtime":"2020121000","foldername":"2020120500","paraname":"rainrate_gfs"}]
# post request
result10_4 = requests.post(url=url, json=request_body)
download_x = result10_4.text
print(download_x)

# profile download for hourly Hourly_GFS
url = 'http://geobrain.csiss.gmu.edu/et/profile_hourly_GFS_allR'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-100"],"latitude":["41"],"starttime":"2020123101","endtime":"2021010300","foldername":"2020123000"}]
# post request
result10_5 = requests.post(url=url, json=request_body)
text10_5 = result10_5.text
df10_5=pd.read_csv(io.StringIO(text10_5))
print(df10_5)

# profile download for hourly Hourly_GFS
url = 'http://geobrain.csiss.gmu.edu/et/profile_Hourly_GFS_CH'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-100"],"latitude":["41"],"starttime":"20201231","endtime":"20210104","foldername":"2020123000","hour":"00"}]
# post request
result10_6 = requests.post(url=url, json=request_body)
text10_6 = result10_6.text
df10_6=pd.read_csv(io.StringIO(text10_6))
print(df10_6)

# polygon statistics for soil property
url = 'http://geobrain.csiss.gmu.edu/et/polygon_histogram_statistics_soil_property'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"clay.tif","minValue":"0","maxValue":"100","step_num":"10","crop_only":"true"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result11 = requests.post(url=url, json=request_body)
polygon_statistics = result11.text
print(polygon_statistics)

# polygon download for soil property
url = 'http://geobrain.csiss.gmu.edu/et/polygon_download_soil_property'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"clay.tif","crop_only":"true"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"wp_global.tif.tif","crop_only":"true"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result11_1 = requests.post(url=url, json=request_body)
download_x = result11_1.headers
print(download_x)

# CountyID statistics for daily soil property
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_histogram_statistics_soil_property'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","layername":"clay.tif","minValue":"0","maxValue":"100","step_num":"10","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"wp_global.tif","minValue":"0","maxValue":"10","step_num":"10","crop_only":"true"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result11_2 = requests.post(url=url, json=request_body)
polygon_statistics = result11_2.text
print(polygon_statistics)

# CountyID dowload for daily soil property
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_download_soil_property'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","layername":"clay.tif","crop_only":"true"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result11_3 = requests.post(url=url, json=request_body)
download_x = result11_3.headers
print(download_x)

# profile for daily soil property
url = 'http://geobrain.csiss.gmu.edu/et/profile_soil_property'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-100", "-98"],"latitude":["40", "41"]}]
request_body = [{"longitude":["-100"],"latitude":["41"]}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result11_4 = requests.post(url=url, json=request_body)
polygon_statistics = result11_4.text
print(polygon_statistics)

# polygon statistics for hourly AWCH
url = 'http://geobrain.csiss.gmu.edu/et/polygon_histogram_statistics_Hourly_AWCH_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"AWHC_2021041119_LY1.tif","minValue":"0","maxValue":"5","step_num":"10","crop_only":"true"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"AWHC_2021041119_LY4.tif","minValue":"0","maxValue":"5","step_num":"10","crop_only":"false"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result12 = requests.post(url=url, json=request_body)
polygon_statistics = result12.text
print(polygon_statistics)

# polygon download for hourly AWCH
url = 'http://geobrain.csiss.gmu.edu/et/polygon_download_Hourly_AWCH_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"AWHC_2021041119_LY1.tif","crop_only":"true"}]
request_body = [{"longitude":["-102", "-98", "-99", "-101", "-102"],"latitude":["40", "40", "42", "42", "40"],"layername":"AWHC_2021041119_LY4.tif","crop_only":"false"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result12_1 = requests.post(url=url, json=request_body)
download_x = result12_1.headers
print(download_x)

# polygon PDF for hourly AWCH
url = 'http://geobrain.csiss.gmu.edu/et/polygon_PDF_Hourly_AWCH_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"AWHC_2021041119_LY1.tif","crop_only":"true"}]
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"AWHC_2021041119_ACM100.tif","crop_only":"true"}]
request_body = [{"longitude":["-101", "-99", "-99", "-101", "-101"],"latitude":["40", "40", "42", "42", "40"],"layername":"AWHC_2021041119_LY4.tif","crop_only":"false"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result12_11 = requests.post(url=url, json=request_body)
download_x = result12_11.headers
print(download_x)

# CountyID statistics for hourly AWCH
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_histogram_statistics_Hourly_AWCH_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","layername":"AWHC_2021041119_LY1.tif","minValue":"0","maxValue":"5","step_num":"10","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"AWHC_2021041119_LY4.tif","minValue":"0","maxValue":"5","step_num":"10","crop_only":"false"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result12_2 = requests.post(url=url, json=request_body)
polygon_statistics = result12_2.text
print(polygon_statistics)

# CountyID dowload for hourly AWCH
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_download_Hourly_AWCH_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","layername":"AWHC_2021041119_LY1.tif","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"AWHC_2021041119_LY4.tif","crop_only":"false"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result12_3 = requests.post(url=url, json=request_body)
download_x = result12_3.headers
print(download_x)

# CountyID PDF for hourly AWCH
url = 'http://geobrain.csiss.gmu.edu/et/CountyID_PDF_Hourly_AWCH_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"countyID":"31047","layername":"AWHC_2021041119_LY1.tif","crop_only":"true"}]
request_body = [{"countyID":"31047","layername":"AWHC_2021041119_LY4.tif","crop_only":"false"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result12_31 = requests.post(url=url, json=request_body)
download_x = result12_31.headers
print(download_x)

# profil for daily Daily_HRLDAS_ANA
url = 'http://geobrain.csiss.gmu.edu/et/profile_Hourly_AWCH_ANA'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-103"],"latitude":["42"],"starttime":"2020120500","endtime":"2020121200","layer":"LY1"}]
request_body = [{"longitude":["-98"],"latitude":["41"],"starttime":"2020120500","endtime":"2020121200","layer":"LY4"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result12_4 = requests.post(url=url, json=request_body)
polygon_statistics = result12_4.text
print(polygon_statistics)

# profil for daily Daily_HRLDAS_ANA
url = 'http://geobrain.csiss.gmu.edu/et/profile_Hourly_AWCH_ANA_allR'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-98.5"],"latitude":["40"],"starttime":"2020020500","endtime":"2021010200"}]
#request_body = [{"longitude":["-98"],"latitude":["40"],"starttime":"2020020500","endtime":"2021010200","layer":"LY4"}]
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day":"201","day_planting":"90","crop_type":"1"}]'
# post request
result12_5 = requests.post(url=url, json=request_body)
text6_5 = result12_5.text
df6_5=pd.read_csv(io.StringIO(text6_5))
print(df6_5)

# profile download for hourly Hourly_GFS
url = 'http://geobrain.csiss.gmu.edu/et/profile_Noah_LST_CH'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"longitude":["-96.4397"],"latitude":["41.1797"],"starttime":"20030411","endtime":"20121026","hour":"16"}]
# post request
result20_6 = requests.post(url=url, json=request_body)
text10_6 = result20_6.text
df10_6=pd.read_csv(io.StringIO(text10_6))
print(df10_6)
df10_6.to_csv('I:/data_for_paper/LST_effect/Noah_LST/NE01/NE03_Noah_LST.csv')

#profile for 30m data
url = 'http://geobrain.csiss.gmu.edu/et/profile_LT'
request_body = [{"longitude":["-99.121457"],"latitude":["41.612497"],"starttime":"20180701","endtime":"20181028"}]
# post request
result21_6 = requests.post(url=url, json=request_body)
text21_6 = result21_6.text
df21_6=pd.read_csv(io.StringIO(text21_6))
print(df21_6)

# polygon statistics for hourly file
url = 'http://geobrain.csiss.gmu.edu/et/download_test'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"download_file":"abc.txt"}]
# post request
download_x = requests.post(url=url, json=request_body)
polygon_statistics = download_x.text
print(polygon_statistics)

# polygon statistics for hourly file
url = 'http://geobrain.csiss.gmu.edu/et/download_test2'
#request_body = '[{"longitude":"-98.0","latitude":"40.0","year":"2020","day_start":"201","day_end":"280","day_planting":"90","crop_type":"1"},{"longitude":"-98.5","latitude":"40.5","year":"2020","day_start":"203","day_end":"279","day_planting":"95","crop_type":"1"},{"longitude":"-99.0","latitude":"41.0","year":"2020","day_start":"204","day_end":"278","day_planting":"96","crop_type":"1"}]'
request_body = [{"download_file":"abc.txt"}]
# post request
download_x = requests.post(url=url, json=request_body)
polygon_statistics = download_x.text
print(polygon_statistics)