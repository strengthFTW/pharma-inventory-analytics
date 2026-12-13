import logging
import sys
import yaml
from src.data_cleaning import ROOT, OUT, load
from src.feature_engineering import enrich, segment
from src.inventory_analysis import analyze
from src.data_validation import validate


def main():
    logging.basicConfig(level=logging.INFO)
    OUT.mkdir(parents=True,exist_ok=True)
    logging.info('Reading full workbook')
    d,n = load()
    m = segment(enrich(d),yaml.safe_load((ROOT/'config/settings.yaml').read_text()))
    analyze(d,m,n)
    validate(d,m)
    logging.info('Validated %d lines and %d material groups',len(d),len(m))
    from src.visualization import plot
    plot(d,m)
    if '--postgres' in sys.argv:
        from src.database import verify
        verify()


if __name__=='__main__':
    main()
