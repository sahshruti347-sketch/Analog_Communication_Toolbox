"""
Signal Generator Module
========================
This module generates basic time-domain signals (time vector, message signal, and carrier signal)
with error handling and validation.
"""

import numpy as np

def generate_time_vector(Fs: float, duration: float) -> np.ndarray:
    """
    Generates a time vector starting from 0 up to duration, with sampling frequency Fs.
    
    Parameters:
        Fs (float): Sampling frequency in Hz.
        duration (float): Duration of the signal in seconds.
        
    Returns:
        np.ndarray: Generated time vector.
    """
    if Fs <= 0:
        raise ValueError("Sampling frequency (Fs) must be strictly positive.")
    if duration <= 0:
        raise ValueError("Duration must be strictly positive.")
        
    # Generate time vector
    t = np.arange(0, duration, 1.0 / Fs)
    return t

def generate_sinusoidal_signal(t: np.ndarray, amplitude: float, frequency: float) -> np.ndarray:
    """
    Generates a sinusoidal (cosine) signal: y = A * cos(2 * pi * f * t).
    
    Parameters:
        t (np.ndarray): Time vector.
        amplitude (float): Amplitude of the signal (Am or Ac).
        frequency (float): Frequency of the signal in Hz (fm or fc).
        
    Returns:
        np.ndarray: Generated sinusoidal signal.
    """
    if amplitude < 0:
        raise ValueError("Signal amplitude must be non-negative.")
    if frequency < 0:
        raise ValueError("Signal frequency must be non-negative.")
    if len(t) == 0:
        raise ValueError("Time vector t cannot be empty.")
        
    # Standard cosine waveform is typically used for modulation simulations
    return amplitude * np.cos(2 * np.pi * frequency * t)
