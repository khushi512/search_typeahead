import os
import random

# From class notes: sampling gates write pressure.
# Only SAMPLE_RATE fraction of searches trigger frequency updates.
# Trends still hold in an unbiased random sample.
SAMPLE_RATE = float(os.getenv("SAMPLE_RATE", "0.1"))

def should_process() -> bool:
    return random.random() < SAMPLE_RATE
