"""Metrics aggregated by time step; absent classes are explicitly undefined."""
import numpy as np
from sklearn.metrics import average_precision_score

def per_time_step(y, score, steps):
    y, score, steps = np.asarray(y), np.asarray(score), np.asarray(steps)
    if not (len(y) == len(score) == len(steps)):
        raise ValueError('Inputs must have equal length')
    output = []
    for step in sorted(np.unique(steps)):
        mask = steps == step; labels = y[mask]
        positives = int((labels == 1).sum())
        output.append({'time_step':int(step),'count':int(mask.sum()),'positives':positives,
                       'average_precision':float(average_precision_score(labels,score[mask])) if len(np.unique(labels)) == 2 else None})
    return output

