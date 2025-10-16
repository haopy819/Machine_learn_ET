import imgD_process
year = 2021
for doy in range(192,193):
    timex = str(year) + str(doy).zfill(3)
    imgD_process.calculate_ETSM_ANA_IMG(timex)
 