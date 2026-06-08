"""
Analysis Module
===============
This module calculates signal metrics such as Power, RMS value, Peak value, 
and Crest Factor. It also organizes them into structured pandas DataFrames.
"""

import numpy as np
import pandas as pd
from typing import Dict, Any

def calculate_metrics(signal: np.ndarray) -> Dict[str, float]:
    """
    Calculates statistical parameters for a given time-domain signal.
    
    Metrics:
        - Signal Power (P): Mean of the squared signal.
        - RMS Value (Root Mean Square): Square root of the signal power.
        - Peak Amplitude: Maximum absolute value of the signal.
        - Crest Factor: Ratio of peak amplitude to RMS value.
        
    Parameters:
        signal (np.ndarray): Input signal array.
        
    Returns:
        dict: A dictionary containing the computed metrics.
    """
    if len(signal) == 0:
        raise ValueError("Cannot calculate metrics on an empty signal.")
        
    # Signal Power
    power = float(np.mean(signal ** 2))
    
    # RMS Value
    rms = float(np.sqrt(power))
    
    # Peak Amplitude
    peak = float(np.max(np.abs(signal)))
    
    # Crest Factor (Peak / RMS)
    if rms > 1e-12:
        crest_factor = float(peak / rms)
    else:
        crest_factor = 0.0 # Guard against division by zero for zero signals
        
    return {
        "Power (W)": power,
        "RMS Value (V)": rms,
        "Peak Amplitude (V)": peak,
        "Crest Factor": crest_factor
    }

def generate_analysis_table(signals_dict: Dict[str, np.ndarray]) -> pd.DataFrame:
    """
    Aggregates metrics for multiple signals into a single structured pandas DataFrame.
    
    Parameters:
        signals_dict (dict): A dictionary where keys are signal names (e.g., 'Message')
                             and values are the numpy signal arrays.
                             
    Returns:
        pd.DataFrame: A comparative summary table of all signals.
    """
    data = []
    for name, sig in signals_dict.items():
        metrics = calculate_metrics(sig)
        metrics["Signal Name"] = name
        data.append(metrics)
        
    # Reorder columns to put Signal Name first
    df = pd.DataFrame(data)
    cols = ["Signal Name", "Power (W)", "RMS Value (V)", "Peak Amplitude (V)", "Crest Factor"]
    df = df[cols]
    return df
