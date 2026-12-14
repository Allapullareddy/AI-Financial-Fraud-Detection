import numpy as np
import pandas as pd
from config import FEATURES

def read_csv(path, training=False):
    try:
        df = pd.read_csv(path, nrows=None if training else 10001)
    except FileNotFoundError as e:
        raise ValueError('Missing data/creditcard.csv. Run python download.py') from e
    except Exception as e:
        raise ValueError('Expected a UTF-8 comma-separated CSV with headers') from e
    if not training and len(df)>10000:
        raise ValueError('Split uploads into at most 10,000 rows.')
    return validate(df, training)

def validate(df, training=False):
    columns = FEATURES + (['Class'] if training or 'Class' in df else [])
    missing = set(columns)-set(df)
    if missing or df.empty:
        raise ValueError(f'Empty data or missing columns {sorted(missing)}')
    x = df[columns].apply(pd.to_numeric,errors='raise').astype(float)
    if not np.isfinite(x.values).all() or (x.abs()>1e12).any().any():
        raise ValueError('Correct missing, infinite or extreme values before scoring.')
    if (x[['Amount','Time']]<0).any().any():
        raise ValueError('Amount and Time must be nonnegative.')
    if 'Class' in x:
        if not x.Class.isin([0,1]).all():
            raise ValueError('Class must be 0 or 1.')
        x['Class']=x.Class.astype(int)
    return x.reset_index(drop=True)
