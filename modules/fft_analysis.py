"""
FFT Analysis Module
===================
This module calculates the Fast Fourier Transform (FFT) of a given signal
and returns the single-sided amplitude spectrum with physical peak-amplitude scaling.
"""

import numpy as np
from typing import Tuple

def compute_fft(signal: np.ndarray, Fs: float) -> Tuple[np.ndarray, np.ndarray]:
    """
    Computes the Fast Fourier Transform (FFT) and returns the single-sided spectrum.
    Amplitudes are scaled such that the peak in the frequency domain corresponds to 
    the amplitude of the sinusoidal components in the time domain.
    
    Parameters:
        signal (np.ndarray): The input signal in the time domain.
        Fs (float): The sampling frequency in Hz.
        
    Returns:
        frequencies (np.ndarray): Positive frequency bins.
        amplitudes (np.ndarray): Scaled single-sided amplitude spectrum.
    """
    if Fs <= 0:
        raise ValueError("Sampling frequency (Fs) must be strictly positive.")
    if len(signal) == 0:
        raise ValueError("Input signal cannot be empty.")
        
    N = len(signal)
    
    # Calculate FFT and normalize by the number of samples
    fft_val = np.fft.fft(signal) / N
    
    # Extract the single-sided spectrum
    half_N = N // 2
    
    # Generate positive frequency bins
    frequencies = np.fft.fftfreq(N, d=1/Fs)[:half_N]
    
    # Take the magnitude of the positive frequencies
    amplitudes = np.abs(fft_val[:half_N])
    
    # Scale positive frequencies by 2 (excluding DC component and Nyquist frequency if N is even)
    if N % 2 == 0:
        # Nyquist frequency is at index half_N - 1 in the half-spectrum
        amplitudes[1:-1] = 2.0 * amplitudes[1:-1]
        amplitudes[1] = 2.0 * amplitudes[1] # standard correction
    else:
        amplitudes[1:] = 2.0 * amplitudes[1:]
        
    return frequencies, amplitudes
