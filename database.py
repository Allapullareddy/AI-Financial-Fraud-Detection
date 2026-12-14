from config import os,Path
import mysql.connector as mysql
from contextlib import contextmanager
from uuid import uuid4
import pandas as pd
from datetime import datetime

@contextmanager
def connect(admin=False):
    if not os.getenv('DB_PASSWORD'):
        raise RuntimeError('Storage unavailable. Set DB_PASSWORD in .env and restart.')
    try:
        with mysql.connect(host=os.getenv('DB_HOST','127.0.0.1'),port=int(os.getenv('DB_PORT','3306')),
                user=os.getenv('DB_USER','fraud_app'),password=os.environ['DB_PASSWORD'],
                database=None if admin else 'financial_fraud_db',connection_timeout=4) as db:
            with db.cursor() as cur:
                cur.execute("SET time_zone = '+00:00'")
                yield cur
                db.commit()
    except mysql.Error as e:
        raise RuntimeError(f'MySQL {e.errno}. Check service, credentials, grants and schema. Operation failed. {e.msg}') from e

def save(df,source):
    ids=[str(uuid4()) for _ in range(len(df))]
    with connect() as c:
        c.executemany('INSERT INTO transactions(transaction_id,amount,transaction_time,actual,source) VALUES(%s,%s,%s,%s,%s)',
            [(i,r.Amount,r.Time,getattr(r,'Class',None),source) for i,r in zip(ids,df.itertuples())])
        c.executemany('INSERT INTO fraud_predictions(transaction_id,predicted,probability,risk,model,version) VALUES(%s,%s,%s,%s,%s,%s)',
            [(i,r.Predicted,r.Probability,r.Risk,r.Model,r.Version) for i,r in zip(ids,df.itertuples())])
    return ids

def register():
    with connect() as c:
        for r in pd.read_csv('reports/model_metrics.csv').query("split=='test'").itertuples():
            c.execute('INSERT INTO model_performance VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s) ON DUPLICATE KEY UPDATE version=version',
                (r.model,r.version,r.accuracy,r.precision,r.recall,r.f1,r.roc_auc,r.average_precision,
                 datetime.strptime(r.version,'%Y%m%dT%H%M%S%fZ')))

def query(sql,args=()):
    with connect() as c:
        c.execute(sql,args)
        return pd.DataFrame(c.fetchall(),columns=c.column_names)

def history(start,end,key='',flag='All',band='All',actual='All'):
    sql="""SELECT transaction_id,amount,transaction_time,source,actual,predicted,probability,risk,
    model,version,predicted_at FROM transactions JOIN fraud_predictions USING(transaction_id)
    WHERE predicted_at >= %s AND predicted_at < DATE_ADD(%s,INTERVAL 1 DAY)
    AND LOCATE(%s,transaction_id)>0"""
    args=[start,end,key]
    for col,val in [('predicted',flag),('risk',band),('actual',actual)]:
        if val!='All':
            sql+=' AND '+col+'=%s'
            args.append(val)
    return query(sql+' ORDER BY predicted_at DESC LIMIT 10000',tuple(args))

if __name__=='__main__':
    import sys
    if '--init' in sys.argv:
        with connect(True) as c:
            for sql in Path('sql/schema.sql').read_text().split(';'):
                if sql.strip():
                    c.execute(sql)
    register()
    print('MySQL connected. Test metrics registered.')
