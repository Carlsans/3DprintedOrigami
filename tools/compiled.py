"""The compiled helpers (tools/foldcore.cpp): built with g++ on first use, or
when the source is newer, into tools/build/. Needs g++ and SuiteSparse
(CHOLMOD) for the fold solver; lib(required=False) returns None instead of
stopping when it can't be built, for callers with a slower fallback."""
import ctypes
import os
import subprocess
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "tools", "foldcore.cpp")
LIB = os.path.join(ROOT, "tools", "build", "libfoldcore.so")
_lib = None
_failed = None


def lib(required=True):
    global _lib, _failed
    if _lib is not None:
        return _lib
    if _failed is None:
        try:
            if not os.path.exists(LIB) or os.path.getmtime(LIB) < os.path.getmtime(SRC):
                os.makedirs(os.path.dirname(LIB), exist_ok=True)
                tmp = LIB + f".{os.getpid()}.tmp"           # several processes may build at once
                cmd = ["g++", "-O3", "-march=native", "-fPIC", "-shared", SRC, "-o", tmp,
                       "-I/usr/include/suitesparse", "-lcholmod"]
                r = subprocess.run(cmd, capture_output=True, text=True)
                if r.returncode:
                    raise RuntimeError(r.stderr)
                os.replace(tmp, LIB)
            _lib = _declare(ctypes.CDLL(LIB))
            return _lib
        except Exception as e:                              # no compiler, no SuiteSparse
            _failed = str(e)
    if required:
        sys.exit("building tools/foldcore.cpp failed (g++ and SuiteSparse are needed):\n" + _failed)
    return None


def _declare(lib):
    I, D, U = (np.ctypeslib.ndpointer(t, flags="C_CONTIGUOUS") for t in (np.int32, np.float64, np.uint8))
    ci, cd = ctypes.c_int, ctypes.c_double
    model = [ci, ci, ci, I, D, D, cd, cd, cd, I, D, D, D, D, D, U, cd, cd, cd]
    lib.fc_energy.argtypes = model + [D, D, cd, cd, D]
    lib.fc_energy.restype = cd
    lib.fc_fold_path.argtypes = model + [cd, cd, cd, D, cd, cd, ci, cd, ci, ci, D, D, D, I]
    lib.fc_fold_path.restype = ci
    lib.fc_raster.argtypes = [ci, ci, D, D, ci, I, I, D, D, D, I]
    lib.fc_raster.restype = None
    return lib
