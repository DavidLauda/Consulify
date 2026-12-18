"""QA harness only: add 2 seconds to simulation to inspect the loading UI.

Run with Streamlit on a separate local port. Never use its timing as a
performance measurement. Production app/app.py does not import this harness.
"""
from pathlib import Path
import runpy
import sys
import time

APP_DIR = Path(__file__).resolve().parents[1] / "app"
sys.path.insert(0, str(APP_DIR))
import pipeline_dummy

if not hasattr(pipeline_dummy, "_qa_original_analyze"):
    pipeline_dummy._qa_original_analyze = pipeline_dummy.analyze


def delayed_simulation(*args, **kwargs):
    time.sleep(2)
    return pipeline_dummy._qa_original_analyze(*args, **kwargs)


pipeline_dummy.analyze = delayed_simulation
runpy.run_path(str(APP_DIR / "app.py"), run_name="__main__")
