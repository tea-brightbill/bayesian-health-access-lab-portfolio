SEED=9012026
LABEL="SYNTHETIC_DEMO"
N=240
GROUP_SIZES=[8,12,16,20,24,28,32,36]
METRICS=("intercept","exposure_log_or","group_log_or","probability_x0","probability_x1","PD","PR")
MODELS={"U":(False,1.0),"W":(True,1.0),"U_tight":(False,0.5),"U_wide":(False,2.0)}
GRID=(41,81,161,241,321)
