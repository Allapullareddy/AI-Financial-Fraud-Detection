import numpy as np
import os
import config

def risk(scores):
    m,h=float(os.getenv('MEDIUM','.30')),float(os.getenv('HIGH','.70'))
    if not 0<m<h<1:
        raise ValueError('Require 0 < MEDIUM < HIGH < 1 in .env')
    s=np.asarray(scores)
    return np.select([s>=h,s>=m],['High','Medium'],default='Low')
