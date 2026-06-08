"""
Modulation Module
=================
This module implements the mathematical functions for Amplitude Modulation (AM),
Frequency Modulation (FM), and Phase Modulation (PM).
"""

import numpy as np

def amplitude_modulation(t: np.ndarray, Ac: float, fc: float, m: float, fm: float) -> np.ndarray:
    """
    Computes standard Amplitude Modulation (AM):
    s(t) = Ac * [1 + m * cos(2 * pi * fm * t)] * cos(2 * pi * fc * t)
    
    Parameters:
        t (np.ndarray): Time vector.
        Ac (float): Carrier amplitude.
        fc (float): Carrier frequency in Hz.
        m (float): Modulation index (typically between 0 and 1, but can exceed 1 for overmodulation).
        fm (float): Message frequency in Hz.
        
    Returns:
        np.ndarray: Amplitude-modulated signal.
    """
    if Ac < 0 or fc < 0 or fm < 0 or m < 0:
        raise ValueError("All physical parameters (Ac, fc, fm, m) must be non-negative.")
        
    # Implement standard AM formula
    envelope = 1.0 + m * np.cos(2.0 * np.pi * fm * t)
    carrier = np.cos(2.0 * np.pi * fc * t)
    return Ac * envelope * carrier

def frequency_modulation(t: np.ndarray, Ac: float, fc: float, beta: float, fm: float) -> np.ndarray:
    """
    Computes Frequency Modulation (FM):
    s(t) = Ac * cos(2 * pi * fc * t + beta * sin(2 * pi * fm * t))
    
    Parameters:
        t (np.ndarray): Time vector.
        Ac (float): Carrier amplitude.
        fc (float): Carrier frequency in Hz.
        beta (float): Frequency modulation index.
        fm (float): Message frequency in Hz.
        
    Returns:
        np.ndarray: Frequency-modulated signal.
    """
    if Ac < 0 or fc < 0 or fm < 0 or beta < 0:
        raise ValueError("All physical parameters (Ac, fc, fm, beta) must be non-negative.")
        
    # Implement FM formula
    phase = 2.0 * np.pi * fc * t + beta * np.sin(2.0 * np.pi * fm * t)
    return Ac * np.cos(phase)

def phase_modulation(t: np.ndarray, message: np.ndarray, Ac: float, fc: float, kp: float) -> np.ndarray:
    """
    Computes Phase Modulation (PM):
    s(t) = Ac * cos(2 * pi * fc * t + kp * m(t))
    
    Parameters:
        t (np.ndarray): Time vector.
        message (np.ndarray): Message signal m(t).
        Ac (float): Carrier amplitude.
        fc (float): Carrier frequency in Hz.
        kp (float): Phase sensitivity constant in rad/V.
        
    Returns:
        np.ndarray: Phase-modulated signal.
    """
    if Ac < 0 or fc < 0 or kp < 0:
        raise ValueError("Parameters (Ac, fc, kp) must be non-negative.")
    if len(t) != len(message):
        raise ValueError("Time vector t and message signal must have the same length.")
        
    # Implement PM formula
    phase = 2.0 * np.pi * fc * t + kp * message
    return Ac * np.cos(phase)
