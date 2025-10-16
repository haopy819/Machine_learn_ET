import numpy as np
import math
# calculate degree fahrenheit
def fah(tc):
    return 9*(tc-273.15)/5+32

def gdd(tmax, tmin):
    # threshold for GDD calculation
    if tmax > 86:
        tmax = 86
    if tmax < 50:
        tmax = 50
    if tmin > 86:
        tmin = 86
    if tmin < 50:
        tmin = 50

    # calculate GDD
    gdd_f = (tmax+tmin)/2 - 50
    return gdd_f

def agdd(pre_agdd, gdd_v):
    # @ pre_agdd end to the previous day
    # @ gdd_v gdd of the day
    agdd_v = pre_agdd + gdd_v
    return agdd_v

def vegetation_height(agdd, vege_type):
    # @ agdd accumulated growing degree day
    # @ vege_type corn 1 soybean 5
    height = 0.01
    if vege_type == 0:
        height = 0.01
    elif vege_type == 1:
        if agdd < 155:
            height = 0.01
        elif agdd < 315:
            height = 0.1
        elif agdd < 395:
            height = 0.26
        elif agdd < 475:
            height = 0.4
        elif agdd < 555:
            height = 0.53
        elif agdd < 635:
            height = 0.66
        elif agdd < 715:
            height = 0.79
        elif agdd < 795:
            height = 0.92
        elif agdd < 845:
            height = 1.05
        elif agdd < 895:
            height = 1.2
        elif agdd < 945:
            height = 1.3
        elif agdd < 995:
            height = 1.4
        elif agdd < 1045:
            height = 1.5
        elif agdd < 1095:
            height = 1.6
        elif agdd < 1140:
            height = 1.7
        elif agdd < 1180:
            height = 1.8
        elif agdd < 1220:
            height = 1.9
        else:
            height =2
    elif vege_type == 5:
        if agdd < 413:
            height = 0.2
        elif agdd < 733:
            height = 0.23
        elif agdd < 820:
            height = 8.28
        elif agdd < 1001:
            height = 0.3
        elif agdd < 1001:
            height = 0.36
        elif agdd < 1162:
            height = 0.45
        elif agdd < 1519:
            height = 0.55
        elif agdd < 1719:
            height = 0.8
        elif agdd < 2322:
            height = 1
        elif agdd < 2622:
            height = 1.1
        else:
            height = 1.2
    else:
        height = 0.5
    return height

def psy_cons(t):
    # calculate psychrometric constant from temperature
    # @ t tempoerature
    t_ave = t - 273.15
    psy = 1/(15.22517 - 0.014425 * t_ave)
    return psy

def swvp(t):
    #calculate saturated water vapor pressure
    # @average temperature, unit K
    # swvp unit: hPa
    t_ave = t - 273.15
    swvp_v = 6.112 * math.exp(17.67*t_ave/(t_ave + 243.5))
    return swvp_v

def sswvp(t):
    # calculate slope saturated water vapor pressure
    # @average temperature, unit: K
    # slope of swvp: kPa/K
    t_ave = t - 273.15
    sswvp_v = 4098 * 0.6108 * math.exp(17.27 * t_ave / (t_ave + 237.3)) / pow(t_ave + 237.3, 2)
    return sswvp_v

def wvp(swvp_v, rh):
    # @t: daily average temperature, unit K
    # @rh: daily average relarive humidity, unit: hPa
    # Wvp unit hPa
    wvp_v = rh * swvp_v / 100
    return wvp_v

def windspeed2(wspd, height):
    # @wspd: wind speed
    # @height: height for the wind speed measurement
    #http://www.fao.org/3/X0490E/x0490e07.htm#wind%20speed
    wspd2 = 4.87 * wspd/np.log(67.8 * height - 5.42)
    return wspd2

def emis_air(t, wvp_v):
    # @t average temperature unit K
    # @ wvp_v water vapor pressure unit hPa
    w = 46.5 * wvp_v / t
    #print(w)
    emis_air = 1 - (1 + w) * math.exp((-1)*pow(1.2 + 3 * w, 0.5))
    return emis_air

def Lsky(t, emis_v):
    # @t average temperature unit K
    # @emis_v emis of air, calculated from function emis_air
    L_v = emis_v * 5.67 * pow(10, -8) * pow(t, 4)
    return L_v

def Lv(t):
    # @ t: vegetation temperature, equal to air temperature unit K
    L_v = 0.985 * 5.67 * pow(10, -8) * pow(t, 4)
    return L_v

def albedo_MODIS(sr1, sr2, sr3, sr4, sr5, sr6, sr7):
    #@ sr 1~7, surface reflectance of the seven bands
    alb = 0.215 * float (sr1) + 0.215 * sr2 + 0.242 * sr3 + 0.129 * sr4 + 0.101 * sr5 + 0.062 * sr6 + 0.036 * sr7
    return alb

def albedo_LT05(sr1, sr2, sr3, sr4, sr5, sr7):
    #@ sr bands, surface reflectance of the six VNIR bands of Landsat 4, 5 and 7
    #Liang, S. 2000. “Narrowband to broadband conversions of land surface albedo I algorithms.” Remote Sensing of Environment 76, 213-238.
    alb =(0.356 * sr1 + 0.13 * sr3 + 0.373 * sr4 + 0.085 * sr5 + 0.072 * sr7 - 0.0018)/(0.356 + 0.13 + 0.373 + 0.085 + 0.072)
    return alb

def albedo_LC08(sr1, sr2, sr3, sr4, sr5, sr6, sr7):
    #@ sr bands, surface reflectance of the seven VNIR bands of Landsat 8
    #Liang, S. 2000. “Narrowband to broadband conversions of land surface albedo I algorithms.” Remote Sensing of Environment 76, 213-238.
    alb =(0.356 * sr2 + 0.13 * sr4 + 0.373 * sr5 + 0.085 * sr6 + 0.072 * sr7 - 0.0018)/(0.356 + 0.13 + 0.373 + 0.085 + 0.072)
    return alb

def NDVI(sr_red, sr_NIR):
    # @ sr_NIR: surface reflectance of NIR band
    # @ sr_red: surface reflectance of red band
    if sr_red == 0 :
        NDVI_v = 0
    else:
        NDVI_v = float(sr_NIR - sr_red)/(sr_NIR + sr_red)
        valid = math.isnan(NDVI_v)
        if valid:
            NDVI_v = 0

    return NDVI_v

def EVI2(sr_red, sr_NIR):
    # @ sr_NIR: surface reflectance of NIR band
    # @ sr_red: surface reflectance of red band
    if sr_red == 0 :
        EVI2_v = 0
    else:
        EVI_v = 2.5 * (sr_NIR - sr_red)/(sr_NIR + sr_red + 1)
        valid = math.isnan(EVI_v)
        if valid:
            EVI_v = 0

    return EVI_v

def LAI_EVI2(evi2):
    #@ evi2: input EVI2 for LAI calculation
    #Assessment of vegetation indices for regional crop green LAI estimation from Landsat images over multiple growing seasons
    LAI_v = (-1) * (1/0.245) * np.log(1.027 * (1 - 0.819 * evi2))
    valid = math.isnan(LAI_v)
    if valid:
        LAI_v = 0

    return LAI_v

def ndvi_fv(ndvi):
    # @ ndvi: NDVI used to calculate fv
    if ndvi < 0.2:
        fv_v = 0
    elif ndvi >0.86:
        fv_v = 1
    else:
        fv_v = pow(( ndvi - 0.2 ) / ( 0.86 -0.2 ), 2)
    return fv_v

def albedo_soil (albedo, fv):
    # calculate albedo of soil
    # @ albedo: albedo of the pixel
    # @ fv: vegetation fraction of he pixel
    if fv >= 0.95:
        albedo_s = (albedo + 0.18) / 2
    else:
        albedo_s = (albedo - fv * 0.18) / (1 - fv)

    if albedo_s > 1:
        albedo_s = albedo
    elif albedo_s < 0:
        albedo_s = albedo
    return albedo_s

def emis_soil (emis, fv):
    # calculate the emis of soil
    # @ emis: emis of the pixel
    # @ fv: vegetation fraction of the pixel
    #print (emis)
    if fv >= 0.95:
        emis_s = emis
    else:
        emis_s = (emis - fv * 0.985) / (1 - fv)
    if emis_s < 0.5:
        emis_s = emis
    elif emis_s > 1:
        emis_s = 0.99
    return emis_s

def TS_trans (TR, Tx, fv):
    # calculate the soil temperature
    # @ Tr: day temperature of the pixel unit K
    # # Tv: vegetation temperature, ave temperature of Tmax and Tmin from the mete data unit K
    # fv: vegetation fraction of the pixel
    # TS_soil unit: K
    #if Tr < Tv:
    #    Tr = Tv
    if fv >= 0.95:
        TS_s = TR
    else:
        TS_s = pow((pow(TR, 4) - fv * pow (Tx, 4)) / (1 - fv), 1/4)

    if TS_s > 350:
        TS_s = 350
    return TS_s

def TS_intrans (TR, Tx, fv):
    # calculate the soil temperature
    # @ Tr: day temperature of the pixel unit K
    # # Tv: vegetation temperature, ave temperature of Tmax and Tmin from the mete data unit K
    # fv: vegetation fraction of the pixel
    # TS_soil unit: K
    #if Tr < Tv:
    #    Tr = Tv
    if fv <= 0.05:
        TS_s = TR
    else:
        TS_s = pow((pow(TR, 4) - (1 - fv) * pow (Tx, 4)) / fv, 1/4)

    if TS_s > 350:
        TS_s = 350
    return TS_s

def Ls(emis_soil, ts):
    # @ emis_soil, soil emis calculated from pixel emis and vegetation emis
    # @ t: soil temperature, calculated from the air temperature and vegetation temperature
    L_soil = emis_soil * 5.67 * pow(10, -8) * pow(ts, 4)
    return L_soil

def Rns(albedo_soil_v, Rg, LAI_v, Lsky_v, Lv_v, Ls_v):
    # @ albedo_soil: albodo of soil
    # @ Rg: shortwave rediation
    # @ LAI_v: LAI
    # @ Lsky_v: longwave radiation
    # @ Lv_v: longwave vegetation rediation
    # @ Ls_v: longwave soil radiation

    ks = 0.62
    kl = 0.95
    Transw = math.exp((-1) * ks * LAI_v)
    Tranlg = math.exp((-1) * kl * LAI_v)
    Rns_v = Transw * ( 1 - albedo_soil_v) * Rg + Tranlg * Lsky_v + (1 - Tranlg) * Lv_v - Ls_v
    #Rns_v = Transw * (1 - albedo_soil_v) * Rg + Tranlg * Lsky_v + (1 - Tranlg) * Lv_v
    if Rns_v < 0:
        Rns_v = (-1) * Rns_v
    return Rns_v

def R_net_radiation_cloud(albedo_v, Rg, fv):
    # @ albedo__v: albodo of soil
    # @ Rg: shortwave rediation
    # @ fv: vegetation fraction
    Rn_short = (1-albedo_v) * Rg
    Rn_long = -0.204 * Rn_short + 1.
    Rn_cloud = Rn_short + Rn_short
    G = (0.4 + (1 - fv) * (0.4 - 0.05)) * Rn_cloud
    return Rn_short, Rn_long, Rn_cloud, G

def Rnv(Rg, LAI_v, Lsky_v, Lv_v, Ls_v):
    # @ albedo_veg: albodo of vegetation
    # @ Rg: shortwave rediation
    # @ LAI_v: LAI
    # @ Lsky_v: longwave radiation
    # @ Lv_v: longwave vegetation rediation
    # @ Ls_v: longwave soil radiation

    #ks = 0.62
    ks = 0.45
    kl = 0.95
    albedo_veg_v = 0.15
    Transw = math.exp((-1) * ks * LAI_v)
    Tranlg = math.exp((-1) * kl * LAI_v)
    Rnv = (1 - Transw) * (1 - albedo_veg_v) * Rg + (1 - Tranlg) * (Lsky_v + Ls_v - 2 * Lv_v)
    #Rnv = (1 - Transw) * (1 - albedo_veg_v) * Rg + (1 - Tranlg) * (Lsky_v - 2 * Lv_v)
    return abs(Rnv)

def G_soil(Rns_v):
    # @ Rns_v: Rn_soil
    G_v = 0.296 * Rns_v
    return G_v

def r_as(wspd, PSIm, PSIh):
    # @ wspd wind speed m/s
    if wspd == 0 :
        r_asv = 0
    else:
        r_asv = (np.log(10 / 0.005) + PSIm) * (np.log(2 / 0.0005) + PSIh) / 0.4 / 0.4 / wspd
    return r_asv

def r_av(veghgt, wspd, PSIm, PSIh):
    # @ veghgt vegetation height m
    # @ wspd wind speed m/s
    if wspd == 0:
        r_avv = 0
    elif veghgt == 0 :
        r_avv = (np.log(10 / 0.005) + PSIm) * (np.log(2 / 0.0005) + PSIh) / 0.4 / 0.4 / wspd
    else:
        r_avv = (np.log((10 - 0.67 * veghgt)/ 0.1 / veghgt) + PSIm) * (np.log((2 - 0.67 * veghgt)/ 0.01 / veghgt) + PSIh) / 0.4 / 0.4 / wspd
    return r_avv

def resis_cloud(veghgt, wspd):
    # @ veghgt vegetation height m
    # @ wspd wind speed m/s
    # Source approach for estimating soil and vegetation
    # energy fluxes in observations of directional
    # radiometric surface temperature
    if wspd == 0:
        r_av = 0
        r_sv = 0
        us = 1
    elif veghgt == 0 :
        r_av = np.log(10 / 0.005) * np.log(2 / 0.0005) / 0.4 / 0.4 / wspd
        uc = wspd * np.log((0.005 / 0.005)) / np.log((10 - 0.005) / 0.005)
        us = uc * np.exp(-2.55 * (1 - 0.05 / 0.05))
    else:
        r_av = np.log((10 - 0.67 * veghgt)/ 0.1 / veghgt) * np.log((2 - 0.67 * veghgt)/ 0.01 / veghgt) / 0.4 / 0.4 / wspd
        uc = wspd * np.log((veghgt - 0.67 * veghgt) / 0.1 / veghgt) / np.log((10 - 0.67 * veghgt) / 0.1 / veghgt)
        us = uc * np.exp(-2.55 * (1 - 0.05 / veghgt))
    r_sv = 1 / (0.004 + 0.012 * us)
    return r_av, r_sv

def Tsd(r_asv, Rns_v, Gs, Ta):
    # @ r_asv: aerodynamic resistance at the soil
    # @ Rns: soil net rediation
    # @ Gs:
    # @ Ta: air temperature
    Tsd_v = r_asv * (Rns_v - Gs) / (1.21 * 1004) + Ta
    return Tsd_v

def Tvd (r_avv, r_vdv, Rnv_v, vpd, Ta, psy_cons, sswvp_v):
    # @ r_avv aerodynamic resistance at the vegetation
    # @ r_vdv canopy resistances at the vegetation with zero soil water availability
    # @ Rnv_v canopy net radiations
    # @ vpd vapor pressure deficit
    # @ Ta air temperature
    # @ psy_cons psy constant
    # @ sswvp slope of swvp: kPa/K
    if r_avv == 0:
        Tvd_v = 0
    else:
        Tvd_v = r_avv * Rnv_v/(1.21 * 1004) * psy_cons *(1 + r_vdv / r_avv) / (sswvp_v + psy_cons * (1 + r_vdv / r_avv)) - vpd / (sswvp_v + psy_cons * (1 + r_vdv / r_avv)) + Ta
    return Tvd_v

def Tsw (r_asv, Rns_v, Gs, vpd, Ta, psy_cons, sswvp_v):
    # @ r_asv aerodynamic resistance at the soil
    # @ Rnv_v canopy net radiations
    # @ vpd vapor pressure deficit
    # @ Ta air temperature
    # @ psy_cons psy constant
    # @ sswvp slope of swvp: kPa/K
    Tsw_v = r_asv * (Rns_v - Gs) / (1.21 * 1004) * psy_cons / (psy_cons + sswvp_v) - vpd / (psy_cons + sswvp_v) + Ta
    return Tsw_v

def Tvw (r_avv, r_vwv, Rnv_v, vpd, Ta, psy_cons, sswvp_v):
    # @ r_avv aerodynamic resistance at the vegetation
    # @ r_vdv canopy resistances at the vegetation with zero soil water availability
    # @ Rnv_v canopy net radiations
    # @ vpd vapor pressure deficit
    # @ Ta air temperature
    # @ psy_cons psy constant
    # @ sswvp slope of swvp: kPa/K
    Tvd_v = r_avv * Rnv_v/(1.21 * 1004) *psy_cons *(1 + r_vwv / r_avv) / (sswvp_v + psy_cons * (1 + r_vwv / r_avv)) - vpd / (sswvp_v + psy_cons * (1 + r_vwv / r_avv)) + Ta
    return Tvd_v

def end_mem_LE(scale, Rnn, vpdn, slo):
    # four parts of the ET calculation
    LE_v = scale * (Rnn + vpdn) / slo
    return LE_v

def Sens_HE(lst, Tav, r_avv, LAI_v):
    # calculating sensible heat flux
    # @ lst LST acquired by remote sensing
    # @ Tav: air temperature
    # @ r_avv: aerodynamic resistence
    # @ LAI_v: LAI
    #Td = (lst - Tav)/(math.exp(1.5/(1.5 - LAI_v))-1)
    Td = lst - Tav
    HE_v = 1.21 * 1004 * Td / r_avv
    return HE_v

def friction_velocity(windspeed, veghgt, PSIm):
    # to calculate the friction velocity
    # @ windspeed: windspeed measured by the mete site
    # @ behght: vegetation height
    # @ PSIm: stability correction functions for momentum
    ux = windspeed * 0.41 /(np.log((10 - 0.67 * veghgt) / 0.1 / veghgt) + PSIm)
    return ux

def L_cons(Ta, ux, HE):
    # calculate Monin-Obukhov (L)
    # Ta: air temperature
    # ux: friction velocity
    # HE: sensible heat flux
    Lc = 1.21 * 1004 * Ta * pow(ux, 3) / (0.41 * 9.81 * HE)
    return Lc

def PSI(veghgt, Lc):
    # calculate PSIm and PSIh
    # @ veghgt : vegetation height, used to calculate d
    # @ Lc: Monin-Obukhov (L)
    KSI = (10 - 0.67 * veghgt) / Lc
    #x = pow((1 - 16 * KSI), 1/4)
    #PSIm_v = 2 * np.log((1 + x) / 2) + np.log((1 + x * x) / 2) - 2 * math.atan(x) + math.pi/2
    # https://escomp.github.io/ctsm-docs/doc/build/html/tech_note/Fluxes/CLM50_Tech_Note_Fluxes.html#equation-5-44
    # eq. 2.5.34
    PSIm_v = 5 * (KSI - 0.1 * veghgt / Lc)
    #PSIh_v = 2 * np.log((1 + x * x) / 2)
    # https://escomp.github.io/ctsm-docs/doc/build/html/tech_note/Fluxes/CLM50_Tech_Note_Fluxes.html#equation-5-44
    # eq. 2.5.39
    PSIh_v = 5 * (KSI - 0.01 * veghgt / Lc)
    return PSIm_v, PSIh_v

def LE_cal(fv, LSTday, Rns, Rnv, Gs, ta, vpd, psy, sswvp, r_as, r_av, r_vd, r_vw):
    Tsdv = Tsd(r_as, Rns, Gs, ta)
    Tvdv = Tvd(r_av, r_vd, Rnv, vpd, ta, psy, sswvp)
    Tswv = Tsw(r_as, Rns, Gs, vpd, ta, psy, sswvp)
    Tvwv = Tvw(r_av, r_vw, Rnv, vpd, ta, psy, sswvp)

    # calculate the edge of vegetation water stressed
    Tx = pow(pow(Tsdv, 4) * (1 - fv) + pow(Tvwv, 4) * fv, 1 / 4)

    scale_v = 1
    Rnn_v = sswvp * Rnv
    vpdn_v = 1.21 * 1004 * vpd / r_av
    slo_v = sswvp + psy * (1 + r_vw / r_av)
    PLEv = end_mem_LE(scale_v, Rnn_v, vpdn_v, slo_v)

    scale_v = 1
    Rnn_v = sswvp * (Rns - Gs)
    vpdn_v = 1.21 * 1004 * vpd / r_as
    slo_v = sswvp + psy
    PLEs = end_mem_LE(scale_v, Rnn_v, vpdn_v, slo_v)

    if LSTday <= Tx:
        Tv = Tvwv
        Ts = TS_trans(LSTday, Tv, fv)

        scale_v = 1
        Rnn_v = sswvp * Rnv
        vpdn_v = 1.21 * 1004 * vpd / r_av
        slo_v = sswvp + psy * (1 + r_vw / r_av)
        LEv = end_mem_LE(scale_v, Rnn_v, vpdn_v, slo_v)

        scale_v = (Tsdv - Ts) / (Tsdv - Tswv)
        if scale_v > 1:
            scale_v = 1
        elif scale_v < -1:
            scale_v=-1

        Rnn_v = sswvp * (Rns - Gs)
        vpdn_v = 1.21 * 1004 * vpd / r_as
        slo_v = sswvp + psy
        LEs = end_mem_LE(abs(scale_v), Rnn_v, vpdn_v, slo_v)
    else:
        Ts = Tsdv
        Tv = TS_intrans(LSTday, Ts, fv)

        scale_v = (Tvdv - Tv) / (Tvdv - Tvwv)
        if scale_v > 1:
            scale_v = 1
        elif scale_v < -1:
            scale_v= -1
        Rnn_v = sswvp * Rnv
        vpdn_v = 1.21 * 1004 * vpd / r_av
        slo_v = sswvp + psy * (1 + r_vw / r_av)
        LEv = end_mem_LE(abs(scale_v), Rnn_v, vpdn_v, slo_v)
        LEs = 0

    LEa = LEs + LEv
    return Tsdv, Tswv, Tvdv, Tvwv, PLEs, PLEv, LEs, LEv, LEa

def PLE_cloud(Rn, Gs, sswvp, swvp, wvp, psy, Ta, wspd2):
    PLE_v = (0.408 * (Rn - Gs) + 900 * psy * wspd2 * (swvp - wvp) / Ta) / (sswvp + psy * (1 + 0.34 * wspd2))
    return PLE_v

def LE_cloud(Rn, Gs, sswvp, vpd, psy, rs, ra):
    LE_v = (sswvp * (Rn - Gs) + 1.21 * 1004 * vpd / ra) / (sswvp + psy * (1 + rs / ra))
    return LE_v