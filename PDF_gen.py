import os
import sys
import numpy as np
from osgeo import gdal
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.colors as colors
import matplotlib.ticker as ticker
#import matplotlib.ticker as mtick
from matplotlib.pyplot import MultipleLocator
from matplotlib.ticker import FuncFormatter
from matplotlib_scalebar.scalebar import ScaleBar
from PIL import Image
from matplotlib import cm
import imgD_process
#os.environ['PROJ_LIB'] ='C:/Users/Administrator/Anaconda3/envs/WS/Lib/site-packages/osgeo/data/proj'#only for PC

ULX=0
ULY=0
BRX=0
BRY=0
RX=0
RY=0

cmaps = [('Perceptually Uniform Sequential',
          ['viridis', 'inferno', 'plasma', 'magma']),
         ('Sequential', ['Blues', 'BuGn', 'BuPu',
                         'GnBu', 'Greens', 'Greys', 'Oranges', 'OrRd',
                         'PuBu', 'PuBuGn', 'PuRd', 'Purples', 'RdPu',
                         'Reds', 'YlGn', 'YlGnBu', 'YlOrBr', 'YlOrRd']),
         ('Sequential (2)', ['afmhot', 'autumn', 'bone', 'cool',
                             'copper', 'gist_heat', 'gray', 'hot',
                             'pink', 'spring', 'summer', 'winter']),
         ('Diverging', ['BrBG', 'bwr', 'coolwarm', 'PiYG', 'PRGn', 'PuOr',
                        'RdBu', 'RdGy', 'RdYlBu', 'RdYlGn', 'Spectral',
                        'seismic']),
         ('Qualitative', ['Accent', 'Dark2', 'Paired', 'Pastel1',
                          'Pastel2', 'Set1', 'Set2', 'Set3']),
         ('Miscellaneous', ['gist_earth', 'terrain', 'ocean', 'gist_stern',
                            'brg', 'CMRmap', 'cubehelix',
                            'gnuplot', 'gnuplot2', 'gist_ncar',
                            'nipy_spectral', 'jet', 'rainbow',
                            'gist_rainbow', 'hsv', 'flag', 'prism'])]

def get_jet():
    colormap_int = np.zeros((256, 3), np.uint8)
    colormap_float = np.zeros((256, 3), np.float)
    for i in range(0, 256, 1):
        colormap_float[i, 0] = cm.jet(i)[0]
        colormap_float[i, 1] = cm.jet(i)[1]
        colormap_float[i, 2] = cm.jet(i)[2]
        colormap_int[i, 0] = np.int_(np.round(cm.jet(i)[0] * 255.0))
        colormap_int[i, 1] = np.int_(np.round(cm.jet(i)[1] * 255.0))
        colormap_int[i, 2] = np.int_(np.round(cm.jet(i)[2] * 255.0))
    np.savetxt("jet_float.txt", colormap_float, fmt="%f", delimiter=' ', newline='\n')
    np.savetxt("jet_int.txt", colormap_int, fmt="%d", delimiter=' ', newline='\n')
    print
    colormap_int
    return

def get_BrBG_16():
    colormap_int = np.zeros((22, 3), np.uint8)
    color_temp=[]
    #colormap_float = np.zeros((256, 3), np.float)
    for i in range(0, 22, 1):
        #colormap_float[i, 0] = cm.jet(i)[0]
        #colormap_float[i, 1] = cm.jet(i)[1]
        #colormap_float[i, 2] = cm.jet(i)[2]
        colormap_int[i, 0] = np.int_(np.round(cm.BrBG(int(256/22*i))[0] * 255.0))
        colormap_int[i, 1] = np.int_(np.round(cm.BrBG(int(256/22*i))[1] * 255.0))
        colormap_int[i, 2] = np.int_(np.round(cm.BrBG(int(256/22*i))[2] * 255.0))
        r = ["%02X" % colormap_int[i, 0]]
        g = ["%02X" % colormap_int[i, 1]]
        b = ["%02X" % colormap_int[i, 2]]
        color_temp.append(r[0]+g[0]+b[0])
    #np.savetxt("jet_float.txt", colormap_float, fmt="%f", delimiter=' ', newline='\n')
    fh = open ("BrBG_int_16_22.txt", 'w')
    fh.write(str(color_temp))
    fh.close()
    return

def get_summer():
    colormap_int = np.zeros((256, 3), np.uint8)
    colormap_float = np.zeros((256, 3), np.float)
    for i in range(0, 256, 1):
        colormap_float[i, 0] = cm.summer(i)[0]
        colormap_float[i, 1] = cm.summer(i)[1]
        colormap_float[i, 2] = cm.summer(i)[2]
        colormap_int[i, 0] = np.int_(np.round(cm.summer(i)[0] * 255.0))
        colormap_int[i, 1] = np.int_(np.round(cm.summer(i)[1] * 255.0))
        colormap_int[i, 2] = np.int_(np.round(cm.summer(i)[2] * 255.0))
    np.savetxt("summer_float.txt", colormap_float, fmt="%f", delimiter=' ', newline='\n')
    np.savetxt("summer_int.txt", colormap_int, fmt="%d", delimiter=' ', newline='\n')
    print
    colormap_int
    return

def gray2color(gray_array, color_map):
    rows, cols = gray_array.shape
    color_array = np.zeros((rows, cols, 3), np.uint8)
    for i in range(0, rows):
        for j in range(0, cols):
            color_array[i, j] = color_map[gray_array[i, j]]
    # color_image = Image.fromarray(color_array)
    return color_array

def ET_scale(array_in):
    rows, cols = array_in.shape
    array_out = np.zeros((rows, cols), np.uint8)
    max_ET = 15
    min_ET =  0
    for i in range(0, rows):
        for j in range(0, cols):
            array_out[i, j] = (array_in[i, j] - min_ET) / (max_ET - min_ET) * 256
    array_out = array_out.astype(int)
    return array_out

def ET_tif2colorpng(filename, colormap_file, outname):
    file = gdal.Open(filename)
    data = file.GetRasterBand(1)
    tif_array = data.ReadAsArray()
    tif_scale_array = ET_scale(tif_array)
    ET_color_map = np.loadtxt(colormap_file)
    color_array = gray2color(tif_scale_array,ET_color_map)
    im = Image.fromarray(color_array)
    if im.mode == 'F':
        im = im.convert('RGB')
    im.save(outname)

def add_north(ax, labelsize=18, loc_x=0.95, loc_y=0.85, width=0.04, height=0.13, pad=0.14):
    """
    :param ax: plt.gca()
    :param labelsize: size of'N'
    :param loc_x:
    :param loc_y:
    :param width:
    :param height:
    :param pad:
    :return: None
    """
    minx, maxx = ax.get_xlim()
    miny, maxy = ax.get_ylim()
    ylen = maxy - miny
    xlen = maxx - minx
    left = [minx + xlen*(loc_x - width*.5), miny + ylen*(loc_y - pad)]
    right = [minx + xlen*(loc_x + width*.5), miny + ylen*(loc_y - pad)]
    top = [minx + xlen*loc_x, miny + ylen*(loc_y - pad + height)]
    center = [minx + xlen*loc_x, left[1] + (top[1] - left[1])*.4]
    triangle = mpatches.Polygon([left, top, right, center], color='k')
    ax.text(s='N',
            x=minx + xlen*loc_x,
            y=miny + ylen*(loc_y - pad + height),
            fontsize=labelsize,
            horizontalalignment='center',
            verticalalignment='bottom')
    ax.add_patch(triangle)

def changex(temp, position):
    return round(temp * RX + ULX, 2)

def changey(temp, position):
    return round(temp * RY + BRY, 2)

def ET_daily_pdf(filename, outname, title):
    #get the numpy array
    file = gdal.Open(filename)
    data = file.GetRasterBand(1)
    tif_array = data.ReadAsArray()
    rows, cols = rows, cols = tif_array.shape
    #get projection information
    trans = file.GetGeoTransform()
    ulx = trans[0]
    uly = trans[3]
    rx = trans[1]
    ry = trans[5]
    brx = ulx + cols * rx
    bry = uly + rows * ry
    #change the global variables
    global ULX
    ULX = ulx
    global ULY
    ULY = uly
    global BRX
    BRX = brx
    global BRY
    BRY = bry
    global RX
    RX = rx
    global RY
    RY = ry
    #create fig
    fig = plt.figure()
    #output image location
    ax1 = plt.axes([0.10,0.05,0.90,0.85])
    #plot image
    #cax = ax1.imshow(tif_array, cm.YlGnBu)
    #ax1.set_title(title)
    #legend
    #cbar = fig.colorbar(cax, ax=ax1, orientation='vertical', ticks=[0, np.max(tif_array)], shrink=0.6)
    #cbar.set_label('ET (Unit: mm)', rotation=270)

    cmap = colors.ListedColormap(['#fcffdb', '#fcd163', '#99b718', '#66a000', '#3e8601', '#207401', '#056201', '#004c00', '#034003', '#011301'])
    boundaries = [0, 1.5, 3, 4.5, 6, 7.5, 9, 10.5, 12, 13.5, 15]
    norm = colors.BoundaryNorm(boundaries, cmap.N, clip=True)
    ax1.set_title(title)
    cax = ax1.imshow(tif_array, cmap=cmap, norm=norm)
    cbar = fig.colorbar(cax, ax=ax1, orientation='vertical', shrink=0.6)
    cbar.set_label('Daily ET (Unit: mm)', rotation=270, labelpad = 10)
    #scalebar
    scalebar_use = ScaleBar(0.5, 'km', location='lower right', length_fraction=0.25)
    ax1.add_artist(scalebar_use)
    add_north(ax1)
    # set the lon and lat
    plt.gca().xaxis.set_major_formatter(FuncFormatter(changex))
    plt.gca().yaxis.set_major_formatter(FuncFormatter(changey))

    #output to pdf
    plt.savefig(outname)
    return 0

def PREP_daily_pdf(filename, outname, title):
    #get the numpy array
    file = gdal.Open(filename)
    data = file.GetRasterBand(1)
    tif_array = data.ReadAsArray()
    rows, cols = rows, cols = tif_array.shape
    #get projection information
    trans = file.GetGeoTransform()
    ulx = trans[0]
    uly = trans[3]
    rx = trans[1]
    ry = trans[5]
    brx = ulx + cols * rx
    bry = uly + rows * ry
    #change the global variables
    global ULX
    ULX = ulx
    global ULY
    ULY = uly
    global BRX
    BRX = brx
    global BRY
    BRY = bry
    global RX
    RX = rx
    global RY
    RY = ry
    #create fig
    fig = plt.figure()
    #output image location
    ax1 = plt.axes([0.10,0.05,0.90,0.85])
    #plot image
    #cax = ax1.imshow(tif_array, cm.YlGnBu)
    #ax1.set_title(title)
    #legend
    #cbar = fig.colorbar(cax, ax=ax1, orientation='vertical', ticks=[0, np.max(tif_array)], shrink=0.6)
    #cbar.set_label('ET (Unit: mm)', rotation=270)

    cmap = colors.ListedColormap(['#fcffdb', '#fcd163', '#99b718', '#66a000', '#3e8601', '#207401', '#056201', '#004c00', '#034003', '#011301'])
    boundaries = [0, 1.5, 3, 4.5, 6, 7.5, 9, 10.5, 12, 13.5, 15]
    norm = colors.BoundaryNorm(boundaries, cmap.N, clip=True)
    ax1.set_title(title)
    cax = ax1.imshow(tif_array, cmap=cmap, norm=norm)
    cbar = fig.colorbar(cax, ax=ax1, orientation='vertical', shrink=0.6)
    cbar.set_label('Daily Precipitation (Unit: mm)', rotation=270, labelpad = 10)
    #scalebar
    scalebar_use = ScaleBar(0.5, 'km', location='lower right', length_fraction=0.25)
    ax1.add_artist(scalebar_use)
    add_north(ax1)
    # set the lon and lat
    plt.gca().xaxis.set_major_formatter(FuncFormatter(changex))
    plt.gca().yaxis.set_major_formatter(FuncFormatter(changey))

    #output to pdf
    plt.savefig(outname)
    return 0

def ET_hourly_pdf(filename, outname, title):
    #get the numpy array
    file = gdal.Open(filename)
    data = file.GetRasterBand(1)
    tif_array = data.ReadAsArray()
    rows, cols = rows, cols = tif_array.shape
    #get projection information
    trans = file.GetGeoTransform()
    ulx = trans[0]
    uly = trans[3]
    rx = trans[1]
    ry = trans[5]
    brx = ulx + cols * rx
    bry = uly + rows * ry
    #change the global variables
    global ULX
    ULX = ulx
    global ULY
    ULY = uly
    global BRX
    BRX = brx
    global BRY
    BRY = bry
    global RX
    RX = rx
    global RY
    RY = ry
    #create fig
    fig = plt.figure()
    #output image location
    ax1 = plt.axes([0.10,0.05,0.90,0.85])
    #plot image
    #cax = ax1.imshow(tif_array, cm.YlGnBu)
    if np.all(tif_array == 0):
        pass
    else:
        tif_array[tif_array < 0] = np.nan
        tif_array[tif_array == 0] = np.nan
    cax = ax1.imshow(tif_array, cm.get_cmap('YlGnBu'), interpolation = 'none')
    ax1.set_title(title)
    #legend
    min_label_value = float(format(np.nanmin(tif_array), '.4f'))
    max_label_value = float(format(np.nanmax(tif_array), '.4f'))
    if min_label_value < np.nanmin(tif_array):
        min_label_value = min_label_value + 0.0001
    if max_label_value > np.nanmax(tif_array):
        max_label_value = max_label_value - 0.0001
    cbar = fig.colorbar(cax, ax=ax1, orientation='vertical', ticks=[min_label_value, max_label_value], shrink=0.6)
    cbar.set_label('Hourly ET Rate (Unit: mm/s)', rotation=270, labelpad = -5)

    #cmap = colors.ListedColormap(['#fcffdb', '#fcd163', '#99b718', '#66a000', '#3e8601', '#207401', '#056201', '#004c00', '#034003', '#011301'])
    #boundaries = [0, 1.5, 3, 4.5, 6, 7.5, 9, 10.5, 12, 13.5, 15]
    #norm = colors.BoundaryNorm(boundaries, cmap.N, clip=True)
    #ax1.set_title(title)
    #cax = ax1.imshow(tif_array, cmap=cmap, norm=norm)
    #cbar = fig.colorbar(cax, ax=ax1, orientation='vertical', shrink=0.6)
    #cbar.set_label('Daily ET (Unit: mm)', rotation=270)
    #scalebar
    scalebar_use = ScaleBar(0.5, 'km', location='lower right', length_fraction=0.25)
    ax1.add_artist(scalebar_use)
    add_north(ax1)
    # set the lon and lat
    plt.gca().xaxis.set_major_formatter(FuncFormatter(changex))
    plt.gca().yaxis.set_major_formatter(FuncFormatter(changey))

    #output to pdf
    plt.savefig(outname)
    return 0

def SM_hourly_pdf(filename, outname, title):
    #get the numpy array
    file = gdal.Open(filename)
    data = file.GetRasterBand(1)
    tif_array = data.ReadAsArray()
    rows, cols = rows, cols = tif_array.shape
    #get projection information
    trans = file.GetGeoTransform()
    ulx = trans[0]
    uly = trans[3]
    rx = trans[1]
    ry = trans[5]
    brx = ulx + cols * rx
    bry = uly + rows * ry
    #change the global variables
    global ULX
    ULX = ulx
    global ULY
    ULY = uly
    global BRX
    BRX = brx
    global BRY
    BRY = bry
    global RX
    RX = rx
    global RY
    RY = ry
    #create fig
    fig = plt.figure()
    #output image location
    ax1 = plt.axes([0.10,0.05,0.90,0.85])
    #plot image
    #cax = ax1.imshow(tif_array, cm.YlGnBu)
    if np.all(tif_array == 0):
        pass
    else:
        tif_array[tif_array < 0] = np.nan
        tif_array[tif_array == 0] = np.nan
    cax = ax1.imshow(tif_array, cm.get_cmap('YlGnBu'), interpolation = 'none')
    ax1.set_title(title)
    #legend
    min_label_value = float(format(np.nanmin(tif_array),'.2f'))
    max_label_value = float(format(np.nanmax(tif_array),'.2f'))
    if min_label_value < np.nanmin(tif_array):
        min_label_value = min_label_value + 0.01
    if max_label_value > np.nanmax(tif_array):
        max_label_value = max_label_value - 0.01
    cbar = fig.colorbar(cax, ax=ax1, orientation='vertical', ticks=[min_label_value, max_label_value], shrink=0.6)
    cbar.set_label('Soil Moisture (Unit: m/m)', rotation=270, labelpad = 10)

    #cmap = colors.ListedColormap(['#fcffdb', '#fcd163', '#99b718', '#66a000', '#3e8601', '#207401', '#056201', '#004c00', '#034003', '#011301'])
    #boundaries = [0, 1.5, 3, 4.5, 6, 7.5, 9, 10.5, 12, 13.5, 15]
    #norm = colors.BoundaryNorm(boundaries, cmap.N, clip=True)
    #ax1.set_title(title)
    #cax = ax1.imshow(tif_array, cmap=cmap, norm=norm)
    #cbar = fig.colorbar(cax, ax=ax1, orientation='vertical', shrink=0.6)
    #cbar.set_label('Daily ET (Unit: mm)', rotation=270)
    #scalebar
    scalebar_use = ScaleBar(0.5, 'km', location='lower right', length_fraction=0.25)
    ax1.add_artist(scalebar_use)
    add_north(ax1)
    # set the lon and lat
    plt.gca().xaxis.set_major_formatter(FuncFormatter(changex))
    plt.gca().yaxis.set_major_formatter(FuncFormatter(changey))

    #output to pdf
    plt.savefig(outname)
    return 0

def Air_temperature_hourly_pdf(filename, outname, title):
    #get the numpy array
    file = gdal.Open(filename)
    data = file.GetRasterBand(1)
    tif_array = data.ReadAsArray()
    rows, cols = rows, cols = tif_array.shape
    #get projection information
    trans = file.GetGeoTransform()
    ulx = trans[0]
    uly = trans[3]
    rx = trans[1]
    ry = trans[5]
    brx = ulx + cols * rx
    bry = uly + rows * ry
    #change the global variables
    global ULX
    ULX = ulx
    global ULY
    ULY = uly
    global BRX
    BRX = brx
    global BRY
    BRY = bry
    global RX
    RX = rx
    global RY
    RY = ry
    #create fig
    fig = plt.figure()
    #output image location
    ax1 = plt.axes([0.10,0.05,0.90,0.85])
    #plot image
    #cax = ax1.imshow(tif_array, cm.YlGnBu)
    if np.all(tif_array == 0):
        pass
    else:
        tif_array[tif_array < 0] = np.nan
        tif_array[tif_array == 0] = np.nan
    cax = ax1.imshow(tif_array, cm.get_cmap('jet'), interpolation = 'none')
    ax1.set_title(title)
    #legend
    min_label_value = float(format(np.nanmin(tif_array),'.2f'))
    max_label_value = float(format(np.nanmax(tif_array),'.2f'))
    if min_label_value < np.nanmin(tif_array):
        min_label_value = min_label_value + 0.01
    if max_label_value > np.nanmax(tif_array):
        max_label_value = max_label_value - 0.01
    cbar = fig.colorbar(cax, ax=ax1, orientation='vertical', ticks=[min_label_value, max_label_value], shrink=0.6)
    cbar.set_label('Air Temperature (Unit: K)', rotation=270, labelpad = 10)
    #cmap = colors.ListedColormap(['#fcffdb', '#fcd163', '#99b718', '#66a000', '#3e8601', '#207401', '#056201', '#004c00', '#034003', '#011301'])
    #boundaries = [0, 1.5, 3, 4.5, 6, 7.5, 9, 10.5, 12, 13.5, 15]
    #norm = colors.BoundaryNorm(boundaries, cmap.N, clip=True)
    #ax1.set_title(title)
    #cax = ax1.imshow(tif_array, cmap=cmap, norm=norm)
    #cbar = fig.colorbar(cax, ax=ax1, orientation='vertical', shrink=0.6)
    #cbar.set_label('Daily ET (Unit: mm)', rotation=270)
    #scalebar
    scalebar_use = ScaleBar(0.5, 'km', location='lower right', length_fraction=0.25)
    ax1.add_artist(scalebar_use)
    add_north(ax1)
    # set the lon and lat
    plt.gca().xaxis.set_major_formatter(FuncFormatter(changex))
    plt.gca().yaxis.set_major_formatter(FuncFormatter(changey))
    #output to pdf
    plt.savefig(outname)
    return 0

def Radiation_flux_hourly_pdf(filename, outname, title):
    #get the numpy array
    file = gdal.Open(filename)
    data = file.GetRasterBand(1)
    tif_array = data.ReadAsArray()
    rows, cols = rows, cols = tif_array.shape
    #get projection information
    trans = file.GetGeoTransform()
    ulx = trans[0]
    uly = trans[3]
    rx = trans[1]
    ry = trans[5]
    brx = ulx + cols * rx
    bry = uly + rows * ry
    #change the global variables
    global ULX
    ULX = ulx
    global ULY
    ULY = uly
    global BRX
    BRX = brx
    global BRY
    BRY = bry
    global RX
    RX = rx
    global RY
    RY = ry
    #create fig
    fig = plt.figure()
    #output image location
    ax1 = plt.axes([0.10,0.05,0.90,0.85])
    #plot image
    #cax = ax1.imshow(tif_array, cm.YlGnBu)
    if np.all(tif_array == 0):
        pass
    else:
        tif_array[tif_array == 0] = np.nan
    cax = ax1.imshow(tif_array, cm.get_cmap('Reds'), interpolation = 'none')
    ax1.set_title(title)
    #legend
    min_label_value = float(format(np.nanmin(tif_array), '.2f'))
    max_label_value = float(format(np.nanmax(tif_array), '.2f'))
    if min_label_value < np.nanmin(tif_array):
        min_label_value = min_label_value + 0.01
    if max_label_value > np.nanmax(tif_array):
        max_label_value = max_label_value - 0.01
    cbar = fig.colorbar(cax, ax=ax1, orientation='vertical', ticks=[min_label_value, max_label_value], shrink=0.6)
    cbar.set_label(r'Radiation Flux $(Unit: W/m^2)$', rotation=270, labelpad = -5)

    #cmap = colors.ListedColormap(['#fcffdb', '#fcd163', '#99b718', '#66a000', '#3e8601', '#207401', '#056201', '#004c00', '#034003', '#011301'])
    #boundaries = [0, 1.5, 3, 4.5, 6, 7.5, 9, 10.5, 12, 13.5, 15]
    #norm = colors.BoundaryNorm(boundaries, cmap.N, clip=True)
    #ax1.set_title(title)
    #cax = ax1.imshow(tif_array, cmap=cmap, norm=norm)
    #cbar = fig.colorbar(cax, ax=ax1, orientation='vertical', shrink=0.6)
    #cbar.set_label('Daily ET (Unit: mm)', rotation=270)
    #scalebar
    scalebar_use = ScaleBar(0.5, 'km', location='lower right', length_fraction=0.25)
    ax1.add_artist(scalebar_use)
    add_north(ax1)
    # set the lon and lat
    plt.gca().xaxis.set_major_formatter(FuncFormatter(changex))
    plt.gca().yaxis.set_major_formatter(FuncFormatter(changey))

    #output to pdf
    plt.savefig(outname)
    return 0

def Wind_speed_hourly_pdf(filename, outname, title):
    #get the numpy array
    file = gdal.Open(filename)
    data = file.GetRasterBand(1)
    tif_array = data.ReadAsArray()
    rows, cols = rows, cols = tif_array.shape
    #get projection information
    trans = file.GetGeoTransform()
    ulx = trans[0]
    uly = trans[3]
    rx = trans[1]
    ry = trans[5]
    brx = ulx + cols * rx
    bry = uly + rows * ry
    #change the global variables
    global ULX
    ULX = ulx
    global ULY
    ULY = uly
    global BRX
    BRX = brx
    global BRY
    BRY = bry
    global RX
    RX = rx
    global RY
    RY = ry
    #create fig
    fig = plt.figure()
    #output image location
    ax1 = plt.axes([0.10,0.05,0.90,0.85])
    #plot image
    #cax = ax1.imshow(tif_array, cm.YlGnBu)
    #if np.all(tif_array == 0):
    #    pass
    #else:
    #    tif_array[tif_array == 0] = np.nan
    #cax = ax1.imshow(tif_array, cm.get_cmap('BuGn'), interpolation = 'none')
    #ax1.set_title(title)
    #legend
    #min_label_value = float(format(np.nanmin(tif_array), '.2f'))
    #max_label_value = float(format(np.nanmax(tif_array), '.2f'))
    #if min_label_value < np.nanmin(tif_array):
    #    min_label_value = min_label_value + 0.01
    #if max_label_value > np.nanmax(tif_array):
    #    max_label_value = max_label_value - 0.01
    #cbar = fig.colorbar(cax, ax=ax1, orientation='vertical', ticks=[min_label_value, max_label_value], shrink=0.6)
    #cbar.set_label('Wind Speed (Unit: m/s)', rotation=270, labelpad = 5)

    cmap = colors.ListedColormap(['#bb0000', '#cc0000', '#dd0000','#ee0000', '#ff0000', '#ff3333', '#ff6666', '#ff9999', '#ffcccc','#ffeeee','#ffffff','#eeeeff', '#ccccff','#9999ff', '#6666ff','#3333ff', '#0000ff', '#0000ee', '#0000dd', '#0000cc', '#0000bb'])
    boundaries = [-28.4, -24.4, -20.7, -17.1, -13.8, -10.7, -7.9, -5.4, -3.3, -1.5, -0.2, 0.2, 1.5, 3.3, 5.4, 7.9, 10.7, 13.8, 17.1, 20.7, 24.4, 28.4]
    norm = colors.BoundaryNorm(boundaries, cmap.N, clip=True)
    ax1.set_title(title)
    cax = ax1.imshow(tif_array, interpolation = 'none', cmap=cmap, norm=norm)
    cbar = fig.colorbar(cax, ax=ax1, orientation='vertical', shrink=0.6)
    cbar.set_label('Wind Speed (Unit: m/s)', rotation=270, labelpad = 10)
    tick_locator = ticker.MaxNLocator(nbins=10)
    cbar.locator = tick_locator
    cbar.update_ticks()
    #scalebar
    scalebar_use = ScaleBar(0.5, 'km', location='lower right', length_fraction=0.25)
    ax1.add_artist(scalebar_use)
    add_north(ax1)
    # set the lon and lat
    plt.gca().xaxis.set_major_formatter(FuncFormatter(changex))
    plt.gca().yaxis.set_major_formatter(FuncFormatter(changey))

    #output to pdf
    plt.savefig(outname)
    return 0

def Surface_Pressure_hourly_pdf(filename, outname, title):
    #get the numpy array
    file = gdal.Open(filename)
    data = file.GetRasterBand(1)
    tif_array = data.ReadAsArray()
    rows, cols = rows, cols = tif_array.shape
    #get projection information
    trans = file.GetGeoTransform()
    ulx = trans[0]
    uly = trans[3]
    rx = trans[1]
    ry = trans[5]
    brx = ulx + cols * rx
    bry = uly + rows * ry
    #change the global variables
    global ULX
    ULX = ulx
    global ULY
    ULY = uly
    global BRX
    BRX = brx
    global BRY
    BRY = bry
    global RX
    RX = rx
    global RY
    RY = ry
    #create fig
    fig = plt.figure()
    #output image location
    ax1 = plt.axes([0.10,0.05,0.90,0.85])
    #plot image
    #cax = ax1.imshow(tif_array, cm.YlGnBu)
    if np.all(tif_array == 0):
        pass
    else:
        tif_array[tif_array == 0] = np.nan
    cax = ax1.imshow(tif_array, cm.get_cmap('BuGn'), interpolation = 'none')
    ax1.set_title(title)
    #legend
    min_label_value = float(format(np.nanmin(tif_array), '.2f'))
    max_label_value = float(format(np.nanmax(tif_array), '.2f'))
    if min_label_value < np.nanmin(tif_array):
        min_label_value = min_label_value + 0.01
    if max_label_value > np.nanmax(tif_array):
        max_label_value = max_label_value - 0.01
    cbar = fig.colorbar(cax, ax=ax1, orientation='vertical', ticks=[min_label_value, max_label_value], shrink=0.6)
    cbar.set_label('Surface Pressure (Unit: Pa)', rotation=270, labelpad = -5)

    #cmap = colors.ListedColormap(['#fcffdb', '#fcd163', '#99b718', '#66a000', '#3e8601', '#207401', '#056201', '#004c00', '#034003', '#011301'])
    #boundaries = [0, 1.5, 3, 4.5, 6, 7.5, 9, 10.5, 12, 13.5, 15]
    #norm = colors.BoundaryNorm(boundaries, cmap.N, clip=True)
    #ax1.set_title(title)
    #cax = ax1.imshow(tif_array, cmap=cmap, norm=norm)
    #cbar = fig.colorbar(cax, ax=ax1, orientation='vertical', shrink=0.6)
    #cbar.set_label('Daily ET (Unit: mm)', rotation=270)
    #scalebar
    scalebar_use = ScaleBar(0.5, 'km', location='lower right', length_fraction=0.25)
    ax1.add_artist(scalebar_use)
    add_north(ax1)
    # set the lon and lat
    plt.gca().xaxis.set_major_formatter(FuncFormatter(changex))
    plt.gca().yaxis.set_major_formatter(FuncFormatter(changey))

    #output to pdf
    plt.savefig(outname)
    return 0

def Humidity_hourly_pdf(filename, outname, title):
    #get the numpy array
    file = gdal.Open(filename)
    data = file.GetRasterBand(1)
    tif_array = data.ReadAsArray()
    rows, cols = rows, cols = tif_array.shape
    #get projection information
    trans = file.GetGeoTransform()
    ulx = trans[0]
    uly = trans[3]
    rx = trans[1]
    ry = trans[5]
    brx = ulx + cols * rx
    bry = uly + rows * ry
    #change the global variables
    global ULX
    ULX = ulx
    global ULY
    ULY = uly
    global BRX
    BRX = brx
    global BRY
    BRY = bry
    global RX
    RX = rx
    global RY
    RY = ry
    #create fig
    fig = plt.figure()
    #output image location
    ax1 = plt.axes([0.10,0.05,0.90,0.85])
    #plot image
    #cax = ax1.imshow(tif_array, cm.YlGnBu)
    if np.all(tif_array == 0):
        pass
    else:
        tif_array[tif_array == 0] = np.nan
    cax = ax1.imshow(tif_array, cm.get_cmap('YlGnBu'), interpolation = 'none')
    ax1.set_title(title)
    #legend
    min_label_value = float(format(np.nanmin(tif_array), '.4f'))
    max_label_value = float(format(np.nanmax(tif_array), '.4f'))
    if min_label_value < np.nanmin(tif_array):
        min_label_value = min_label_value + 0.0001
    if max_label_value > np.nanmax(tif_array):
        max_label_value = max_label_value - 0.0001
    cbar = fig.colorbar(cax, ax=ax1, orientation='vertical', ticks=[min_label_value, max_label_value], shrink=0.6)
    cbar.set_label('Humidity (Unit: kg/kg)', rotation=270, labelpad = -5)

    #cmap = colors.ListedColormap(['#fcffdb', '#fcd163', '#99b718', '#66a000', '#3e8601', '#207401', '#056201', '#004c00', '#034003', '#011301'])
    #boundaries = [0, 1.5, 3, 4.5, 6, 7.5, 9, 10.5, 12, 13.5, 15]
    #norm = colors.BoundaryNorm(boundaries, cmap.N, clip=True)
    #ax1.set_title(title)
    #cax = ax1.imshow(tif_array, cmap=cmap, norm=norm)
    #cbar = fig.colorbar(cax, ax=ax1, orientation='vertical', shrink=0.6)
    #cbar.set_label('Daily ET (Unit: mm)', rotation=270)
    #scalebar
    scalebar_use = ScaleBar(0.5, 'km', location='lower right', length_fraction=0.25)
    ax1.add_artist(scalebar_use)
    add_north(ax1)
    # set the lon and lat
    plt.gca().xaxis.set_major_formatter(FuncFormatter(changex))
    plt.gca().yaxis.set_major_formatter(FuncFormatter(changey))

    #output to pdf
    plt.savefig(outname)
    return 0

def PREP_hourly_pdf(filename, outname, title):
    #get the numpy array
    file = gdal.Open(filename)
    data = file.GetRasterBand(1)
    tif_array = data.ReadAsArray()
    rows, cols = rows, cols = tif_array.shape
    #get projection information
    trans = file.GetGeoTransform()
    ulx = trans[0]
    uly = trans[3]
    rx = trans[1]
    ry = trans[5]
    brx = ulx + cols * rx
    bry = uly + rows * ry
    #change the global variables
    global ULX
    ULX = ulx
    global ULY
    ULY = uly
    global BRX
    BRX = brx
    global BRY
    BRY = bry
    global RX
    RX = rx
    global RY
    RY = ry
    #create fig
    fig = plt.figure()
    #output image location
    ax1 = plt.axes([0.10,0.05,0.90,0.85])
    #plot image
    #cax = ax1.imshow(tif_array, cm.YlGnBu)
    if np.all(tif_array == 0):
        pass
    else:
        tif_array[tif_array == 0] = np.nan
    cax = ax1.imshow(tif_array, cm.get_cmap('YlGnBu'), interpolation = 'none')
    ax1.set_title(title)
    #legend
    min_label_value = float(format(np.nanmin(tif_array), '.4f'))
    max_label_value = float(format(np.nanmax(tif_array), '.4f'))
    if min_label_value < np.nanmin(tif_array):
        min_label_value = min_label_value + 0.0001
    if max_label_value > np.nanmax(tif_array):
        max_label_value = max_label_value - 0.0001
    cbar = fig.colorbar(cax, ax=ax1, orientation='vertical', ticks=[min_label_value, max_label_value], shrink=0.6)
    if np.all(tif_array == 0):
        cbar.set_label('Precipitation (Unit: mm/s)', rotation=270, labelpad=10)
    else:
        cbar.set_label('Precipitation (Unit: mm/s)', rotation=270, labelpad = -5)

    #cmap = colors.ListedColormap(['#fcffdb', '#fcd163', '#99b718', '#66a000', '#3e8601', '#207401', '#056201', '#004c00', '#034003', '#011301'])
    #boundaries = [0, 1.5, 3, 4.5, 6, 7.5, 9, 10.5, 12, 13.5, 15]
    #norm = colors.BoundaryNorm(boundaries, cmap.N, clip=True)
    #ax1.set_title(title)
    #cax = ax1.imshow(tif_array, cmap=cmap, norm=norm)
    #cbar = fig.colorbar(cax, ax=ax1, orientation='vertical', shrink=0.6)
    #cbar.set_label('Daily ET (Unit: mm)', rotation=270)
    #scalebar
    scalebar_use = ScaleBar(0.5, 'km', location='lower right', length_fraction=0.25)
    ax1.add_artist(scalebar_use)
    add_north(ax1)
    # set the lon and lat
    plt.gca().xaxis.set_major_formatter(FuncFormatter(changex))
    plt.gca().yaxis.set_major_formatter(FuncFormatter(changey))

    #output to pdf
    plt.savefig(outname)
    return 0

def AWC_hourly_pdf(filename, outname, title):
    #get the numpy array
    file = gdal.Open(filename)
    data = file.GetRasterBand(1)
    tif_array = data.ReadAsArray()
    rows, cols = rows, cols = tif_array.shape
    #get projection information
    trans = file.GetGeoTransform()
    ulx = trans[0]
    uly = trans[3]
    rx = trans[1]
    ry = trans[5]
    brx = ulx + cols * rx
    bry = uly + rows * ry
    #change the global variables
    global ULX
    ULX = ulx
    global ULY
    ULY = uly
    global BRX
    BRX = brx
    global BRY
    BRY = bry
    global RX
    RX = rx
    global RY
    RY = ry
    #create fig
    fig = plt.figure()
    #output image location
    ax1 = plt.axes([0.10,0.05,0.90,0.85])
    #plot image
    #cax = ax1.imshow(tif_array, cm.YlGnBu)
    if np.all(tif_array == 0):
        pass
    else:
        tif_array[tif_array == 0] = np.nan

    cmap = colors.ListedColormap(['#543005', '#6C3E07', '#874E0A', '#9D6116', '#B57826', '#C89343', '#D6AF65', '#E3C989', '#EEDBAA', '#F6E9C7', '#F5EFDE', '#F4F5F5', '#E0F0EE', '#CBEBE6', '#AEE0D8', '#8DD2C7', '#6ABDB2', '#4AA69D', '#2B8D85', '#12766E', '#016259', '#004E44'])
    boundaries = [-55, -50, -45, -40, -35, -30, -25, -20, -15, -10, -5, 0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55]
    norm = colors.BoundaryNorm(boundaries, cmap.N, clip=True)
    #ax1.set_title(title)
    #cax = ax1.imshow(tif_array, cm.get_cmap('YlOrBr'), interpolation = 'none')
    ax1.set_title(title)
    cax = ax1.imshow(tif_array, interpolation='none', cmap=cmap, norm=norm)
    cbar = fig.colorbar(cax, ax=ax1, orientation='vertical', shrink=0.6)
    cbar.set_label('Available Water Content (Unit: mm/foot)', rotation=270, labelpad=10)
    tick_locator = ticker.MaxNLocator(nbins=10)
    cbar.locator = tick_locator
    cbar.update_ticks()

    #cmap = colors.ListedColormap(['#fcffdb', '#fcd163', '#99b718', '#66a000', '#3e8601', '#207401', '#056201', '#004c00', '#034003', '#011301'])
    #boundaries = [0, 1.5, 3, 4.5, 6, 7.5, 9, 10.5, 12, 13.5, 15]
    #norm = colors.BoundaryNorm(boundaries, cmap.N, clip=True)
    #ax1.set_title(title)
    #cax = ax1.imshow(tif_array, cmap=cmap, norm=norm)
    #cbar = fig.colorbar(cax, ax=ax1, orientation='vertical', shrink=0.6)
    #cbar.set_label('Daily ET (Unit: mm)', rotation=270)
    #scalebar
    scalebar_use = ScaleBar(0.5, 'km', location='lower right', length_fraction=0.25)
    ax1.add_artist(scalebar_use)
    add_north(ax1)
    # set the lon and lat
    plt.gca().xaxis.set_major_formatter(FuncFormatter(changex))
    plt.gca().yaxis.set_major_formatter(FuncFormatter(changey))

    #output to pdf
    plt.savefig(outname)
    return 0