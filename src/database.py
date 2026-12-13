"""Load a dedicated case schema atomically using libpq environment settings."""
import logging
from io import StringIO
import pandas as pd
import psycopg2
from src.data_cleaning import ROOT,OUT


def verify():
    conn = psycopg2.connect('')
    try:
        with conn, conn.cursor() as cur:
            for file in sorted((ROOT/'sql').glob('*.sql')):
                sql = file.read_text(encoding='utf8')
                if file.name.startswith('05'):
                    for i,statement in enumerate(sql.strip().rstrip(';').split(';'),1):
                        cur.execute(statement)
                        logging.info('Question %s returned %s rows',i,cur.rowcount)
                        pd.DataFrame(cur.fetchall(),columns=[c.name for c in cur.description]).to_csv(
                            OUT/f'query_{i:02}.csv',index=False)
                    continue
                cur.execute(sql)
                if file.name.startswith('01'):
                    cur.execute('SELECT * FROM posting LIMIT 0')
                    cols = [c.name for c in cur.description]
                    data = pd.read_csv(OUT/'movements.csv',dtype=str,keep_default_na=False)
                    buf = StringIO()
                    data[cols].to_csv(buf,index=False,header=False)
                    buf.seek(0)
                    cur.copy_expert('COPY posting FROM STDIN WITH CSV',buf)
            cur.execute("SELECT to_char(period,'YYYY-MM'),lines,materials,signed,receipts,stock_proxy,issues FROM kpis ORDER BY period")
            expected = pd.read_csv(OUT/'month.csv').drop(columns=['currency','flags'])
            if cur.fetchall()!=list(expected.itertuples(index=False,name=None)):
                raise ValueError('Monthly totals disagree')
            cur.execute('SELECT material,issues,receipts,days,abc,fsn FROM segments')
            expected = pd.read_csv(OUT/'materials.csv',dtype={'material':str},keep_default_na=False)
            if sorted(cur.fetchall())!=sorted(expected[['material','issues','receipts','days','abc','fsn']].itertuples(index=False,name=None)):
                raise ValueError('Material reconciliation failed')
            logging.info('SQL matched all monthly and material controls')
    finally:
        conn.close()


if __name__=='__main__':
    logging.basicConfig(level=logging.INFO)
    verify()
