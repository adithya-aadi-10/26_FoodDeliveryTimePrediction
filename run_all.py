"""Reproduce the synthetic-data demonstration from the repository root."""
import argparse
import subprocess
import sys

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--rows",type=int,default=500000)
    a=p.parse_args()
    for args in [["data/generate.py","--rows",str(a.rows)],["-m","ml.train"],["-m","ml.explain"],["-m","pytest","-q"]]:
        subprocess.run([sys.executable,*args],check=True)

if __name__=="__main__":
    main()
