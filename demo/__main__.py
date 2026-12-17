import os
for key in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):os.environ[key]="1"
import argparse,pathlib
p=argparse.ArgumentParser(description="Run only the built-in fictional dataset; no external input.")
p.add_argument("--output",required=True,type=pathlib.Path)
a=p.parse_args()
from .pipeline import run
run(a.output)
