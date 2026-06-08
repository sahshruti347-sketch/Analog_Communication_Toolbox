"""
AI-Powered Analog Communication Toolbox
=======================================
A GUI-based Streamlit application for simulating and analyzing analog modulation schemes (AM, FM, PM).
"""

import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os

# Import custom modules
from modules.signal_generator import generate_time_vector, generate_sinusoidal_signal
from modules.modulation import amplitude_modulation, frequency_modulation, phase_modulation
from modules.fft_analysis import compute_fft
from modules.analysis import generate_analysis_table

# ----------------------------------------------------
# Page Configuration & Styling
# ----------------------------------------------------
st.set_page_config(
    page_title="AI-Powered Analog Communication Toolbox",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS injection for dark mode engineering dashboard appearance
st.markdown(
    """
    <style>
    /* Styling the main title */
    .main-title {
        font-size: 2.2rem;
        font-weight: 800;
        background: linear-gradient(135deg, #00D4FF 0%, #FF5E62 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
        text-align: center;
    }
    .subtitle {
        font-size: 1.1rem;
        color: #A0AEC0;
        text-align: center;
        margin-bottom: 2rem;
    }
    /* Card headers */
    .section-header {
        font-size: 1.4rem;
        font-weight: 700;
        color: #E2E8F0;
        border-bottom: 2px solid #4A5568;
        padding-bottom: 0.3rem;
        margin-top: 1.5rem;
        margin-bottom: 1rem;
    }
    /* Formula boxes */
    .formula-box {
        background-color: #1A202C;
        border-left: 4px solid #00D4FF;
        padding: 0.8rem;
        border-radius: 4px;
        margin-bottom: 1.5rem;
        color: #E2E8F0;
        font-family: 'Courier New', Courier, monospace;
    }
    /* Custom container padding */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# Title & Description
st.markdown('<div class="main-title">AI-Powered Analog Communication Toolbox</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">An interactive, high-fidelity engineering workstation for simulating and analyzing Amplitude (AM), Frequency (FM), and Phase (PM) Modulation.</div>', unsafe_allow_html=True)

# ----------------------------------------------------
# Sidebar Parameter Controls
# ----------------------------------------------------
st.sidebar.image("https://img.icons8.com/nolan/128/sine-wave.png", width=90)
st.sidebar.title("🎛️ Toolbox Control Panel")

# Section: Time base & Sampling
st.sidebar.markdown("### ⏲️ Time & Sampling")
Fs = st.sidebar.slider(
    "Sampling Frequency (Fs) [Hz]", 
    min_value=100.0, 
    max_value=5000.0, 
    value=1000.0, 
    step=100.0,
    help="Higher sampling rates improve wave resolution and prevent frequency aliasing."
)
duration = st.sidebar.slider(
    "Simulation Duration (T) [s]", 
    min_value=0.05, 
    max_value=2.00, 
    value=0.50, 
    step=0.05,
    help="Total length of the time domain signal."
)

# Section: Message Signal Parameters
st.sidebar.markdown("### 💬 Message Signal (Baseband)")
Am = st.sidebar.slider(
    "Message Amplitude (Am) [V]", 
    min_value=0.1, 
    max_value=10.0, 
    value=1.0, 
    step=0.1,
    help="Peak voltage of the baseband message signal."
)
fm = st.sidebar.slider(
    "Message Frequency (fm) [Hz]", 
    min_value=1.0, 
    max_value=50.0, 
    value=5.0, 
    step=1.0,
    help="Frequency of the baseband message sine wave."
)

# Section: Carrier Signal Parameters
st.sidebar.markdown("### ⚡ Carrier Signal (RF)")
Ac = st.sidebar.slider(
    "Carrier Amplitude (Ac) [V]", 
    min_value=0.1, 
    max_value=10.0, 
    value=1.0, 
    step=0.1,
    help="Peak voltage of the high-frequency carrier signal."
)
fc = st.sidebar.slider(
    "Carrier Frequency (fc) [Hz]", 
    min_value=5.0, 
    max_value=200.0, 
    value=50.0, 
    step=5.0,
    help="Frequency of the radio carrier wave. Should be much larger than message frequency."
)

# Section: Modulation Parameters
st.sidebar.markdown("### 🎚️ Modulation Parameters")
m_index = st.sidebar.slider(
    "AM Index (m)", 
    min_value=0.0, 
    max_value=2.0, 
    value=0.8, 
    step=0.1,
    help="Modulation index for AM. m < 1.0 (under-modulation), m = 1.0 (critical), m > 1.0 (over-modulation)."
)
beta = st.sidebar.slider(
    "FM Index (β)", 
    min_value=0.0, 
    max_value=15.0, 
    value=5.0, 
    step=0.5,
    help="Modulation index for FM. Defines peak phase deviation from frequency variations."
)
kp = st.sidebar.slider(
    "PM Sensitivity (kp) [rad/V]", 
    min_value=0.0, 
    max_value=5.0, 
    value=1.5, 
    step=0.1,
    help="Phase sensitivity constant for PM. Defines phase deviation per volt of message."
)

# Nyquist Shannon Theorem Checking & Visual Warnings
st.sidebar.markdown("### 🔍 Diagnostics")
highest_freq = max(fm, fc)
nyquist_rate = 2 * highest_freq

if Fs < nyquist_rate:
    st.sidebar.error(
        f"⚠️ **Aliasing Alert!**\n\n"
        f"Sampling frequency Fs ({Fs} Hz) is less than the Nyquist rate ({nyquist_rate} Hz) "
        f"for the carrier frequency ({fc} Hz). The digital representation will suffer from aliasing. "
        f"Please increase Fs or decrease fc."
    )
elif Fs < 10 * fc:
    st.sidebar.warning(
        f"⚠️ **Low Visualization Quality**\n\n"
        f"Fs is {Fs} Hz. While above the Nyquist rate, you need at least 10x the carrier frequency "
        f"({10 * fc} Hz) for a smooth time-domain plot. Increase Fs for better plotting."
    )
else:
    st.sidebar.success("✅ **Sampling Parameters Optimal**")

# ----------------------------------------------------
# Signal Calculations & Operations
# ----------------------------------------------------
try:
    # 1. Generate Time and Base Signals
    t = generate_time_vector(Fs, duration)
    message = generate_sinusoidal_signal(t, Am, fm)
    carrier = generate_sinusoidal_signal(t, Ac, fc)
    
    # 2. Generate Modulated Signals
    am_signal = amplitude_modulation(t, Ac, fc, m_index, fm)
    fm_signal = frequency_modulation(t, Ac, fc, beta, fm)
    pm_signal = phase_modulation(t, message, Ac, fc, kp)
    
    # 3. Compute FFT Spectra
    freq_msg, fft_msg = compute_fft(message, Fs)
    freq_car, fft_car = compute_fft(carrier, Fs)
    freq_am, fft_am = compute_fft(am_signal, Fs)
    freq_fm, fft_fm = compute_fft(fm_signal, Fs)
    freq_pm, fft_pm = compute_fft(pm_signal, Fs)

except Exception as e:
    st.error(f"Error executing signal simulation: {str(e)}")
    st.stop()

# Helper function to crop the frequency axis for better visual display of sidebands
def get_cropped_fft_data(freq, fft, max_display_freq):
    mask = freq <= max_display_freq
    return freq[mask], fft[mask]

# Limit frequency charts to 2.5x the carrier frequency so we zoom on sidebands instead of empty space
max_display_freq = 2.5 * fc

# ----------------------------------------------------
# Plotly Drawing Helper Function
# ----------------------------------------------------
def create_domain_plots(time_x, time_y, time_title, time_ylabel, time_color,
                        freq_x, freq_y, freq_title, freq_ylabel, freq_color,
                        time_overlay_y=None, time_overlay_label=None, time_overlay_color=None):
    """
    Creates a dual-subplot Plotly figure displaying both Time Domain and Frequency Domain.
    """
    fig = make_subplots(
        rows=1, cols=2, 
        subplot_titles=("🕰️ Time Domain Waveform", "📊 Single-Sided FFT Spectrum"),
        horizontal_spacing=0.08
    )
    
    # Time domain trace
    fig.add_trace(
        go.Scatter(
            x=time_x, y=time_y, 
            name="Signal", 
            line=dict(color=time_color, width=2.5),
            hovertemplate="Time: %{x:.4f} s<br>Value: %{y:.3f} V"
        ),
        row=1, col=1
    )
    
    # Optional overlay trace (e.g. envelope in AM)
    if time_overlay_y is not None:
        fig.add_trace(
            go.Scatter(
                x=time_x, y=time_overlay_y, 
                name=time_overlay_label, 
                line=dict(color=time_overlay_color, width=1.5, dash='dash'),
                hovertemplate="Envelope: %{y:.3f} V"
            ),
            row=1, col=1
        )
        # Add a lower boundary envelope for symmetric standard AM
        if time_overlay_label == "Upper Envelope":
            fig.add_trace(
                go.Scatter(
                    x=time_x, y=-time_overlay_y, 
                    name="Lower Envelope", 
                    line=dict(color=time_overlay_color, width=1.5, dash='dash'),
                    showlegend=False,
                    hovertemplate="Envelope: %{y:.3f} V"
                ),
                row=1, col=1
            )
            
    # Frequency domain trace
    crop_fx, crop_fy = get_cropped_fft_data(freq_x, freq_y, max_display_freq)
    fig.add_trace(
        go.Scatter(
            x=crop_fx, y=crop_fy, 
            name="Spectrum", 
            line=dict(color=freq_color, width=2.0),
            fill='tozeroy',
            fillcolor=freq_color.replace('1)', '0.15)'),  # Adds translucent fill under peak
            hovertemplate="Freq: %{x:.1f} Hz<br>Amp: %{y:.3f} V"
        ),
        row=1, col=2
    )
    
    # Layout styles
    fig.update_layout(
        template="plotly_dark",
        height=480,
        margin=dict(l=40, r=40, t=50, b=40),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        plot_bgcolor='#11151c',
        paper_bgcolor='#11151c',
    )
    
    # Axes titles and grid config
    fig.update_xaxes(title_text="Time (s)", gridcolor='#1e293b', row=1, col=1)
    fig.update_yaxes(title_text=time_ylabel, gridcolor='#1e293b', row=1, col=1)
    
    fig.update_xaxes(title_text="Frequency (Hz)", gridcolor='#1e293b', row=1, col=2)
    fig.update_yaxes(title_text=freq_ylabel, gridcolor='#1e293b', row=1, col=2)
    
    return fig

# ----------------------------------------------------
# Dashboard Tabs Definition
# ----------------------------------------------------
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "💬 Message Signal", 
    "⚡ Carrier Signal", 
    "📈 Amplitude Modulation", 
    "🔊 Frequency Modulation", 
    "🌀 Phase Modulation", 
    "📊 Signal Analysis"
])

# ----------------------------------------------------
# TAB 1: Message Signal
# ----------------------------------------------------
with tab1:
    st.markdown('<div class="section-header">Message Signal (Baseband)</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="formula-box">Mathematical Expression: '
        'm(t) = A<sub>m</sub> &bull; cos(2&pi;f<sub>m</sub>t)</div>', 
        unsafe_allow_html=True
    )
    
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Amplitude (Am)", f"{Am:.1f} V")
    col2.metric("Frequency (fm)", f"{fm:.1f} Hz")
    col3.metric("Cycle Period (Tm)", f"{1/fm:.3f} s")
    col4.metric("Samples per cycle", f"{Fs/fm:.1f}")
    
    fig_msg = create_domain_plots(
        t, message, "Time Domain", "Amplitude (V)", "rgba(0, 212, 255, 1)",
        freq_msg, fft_msg, "Spectrum", "Amplitude (V)", "rgba(0, 212, 255, 1)"
    )
    st.plotly_chart(fig_msg, use_container_width=True)

# ----------------------------------------------------
# TAB 2: Carrier Signal
# ----------------------------------------------------
with tab2:
    st.markdown('<div class="section-header">Carrier Signal (Radio Frequency)</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="formula-box">Mathematical Expression: '
        'c(t) = A<sub>c</sub> &bull; cos(2&pi;f<sub>c</sub>t)</div>', 
        unsafe_allow_html=True
    )
    
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Amplitude (Ac)", f"{Ac:.1f} V")
    col2.metric("Frequency (fc)", f"{fc:.1f} Hz")
    col3.metric("Cycle Period (Tc)", f"{1/fc:.4f} s")
    col4.metric("Samples per cycle", f"{Fs/fc:.1f}")
    
    fig_car = create_domain_plots(
        t, carrier, "Time Domain", "Amplitude (V)", "rgba(255, 94, 98, 1)",
        freq_car, fft_car, "Spectrum", "Amplitude (V)", "rgba(255, 94, 98, 1)"
    )
    st.plotly_chart(fig_car, use_container_width=True)

# ----------------------------------------------------
# TAB 3: Amplitude Modulation (AM)
# ----------------------------------------------------
with tab3:
    st.markdown('<div class="section-header">Standard Amplitude Modulation (AM)</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="formula-box">Mathematical Expression: '
        's<sub>AM</sub>(t) = A<sub>c</sub> &bull; [1 + m &bull; cos(2&pi;f<sub>m</sub>t)] &bull; cos(2&pi;f<sub>c</sub>t)</div>', 
        unsafe_allow_html=True
    )
    
    # Calculate modulation details
    mod_percentage = m_index * 100
    if m_index < 1.0:
        am_status = "Under-modulation (Sufficient envelope representation)"
        status_color = "green"
    elif m_index == 1.0:
        am_status = "Critical modulation (100% capacity)"
        status_color = "orange"
    else:
        am_status = "Over-modulation (Phase reversal & envelope distortion)"
        status_color = "red"
        
    col1, col2, col3 = st.columns(3)
    col1.metric("Modulation Index (m)", f"{m_index:.2f}")
    col2.metric("Modulation Percentage", f"{mod_percentage:.1f}%")
    col3.markdown(f"**Modulation State:** <span style='color:{status_color}; font-weight:bold;'>{am_status}</span>", unsafe_allow_html=True)
    
    # Calculate standard envelope to display alongside the modulated carrier
    envelope = Ac * (1.0 + m_index * np.cos(2 * np.pi * fm * t))
    
    fig_am = create_domain_plots(
        t, am_signal, "Time Domain", "Amplitude (V)", "rgba(46, 229, 157, 1)",
        freq_am, fft_am, "Spectrum", "Amplitude (V)", "rgba(46, 229, 157, 1)",
        time_overlay_y=envelope, time_overlay_label="Upper Envelope", time_overlay_color="rgba(255, 153, 0, 0.85)"
    )
    st.plotly_chart(fig_am, use_container_width=True)
    
    st.markdown(
        "💡 **Engineering Note on AM Spectrum:** Standard AM produces three spectral lines. "
        "The carrier component at $f_c$ carries no information, while two symmetric sidebands at "
        "$f_c - f_m$ and $f_c + f_m$ carry the duplicate information. Peak sideband amplitude is $\\frac{m A_c}{2}$."
    )

# ----------------------------------------------------
# TAB 4: Frequency Modulation (FM)
# ----------------------------------------------------
with tab4:
    st.markdown('<div class="section-header">Frequency Modulation (FM)</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="formula-box">Mathematical Expression: '
        's<sub>FM</sub>(t) = A<sub>c</sub> &bull; cos(2&pi;f<sub>c</sub>t + &beta; &bull; sin(2&pi;f<sub>m</sub>t))</div>', 
        unsafe_allow_html=True
    )
    
    # Peak Frequency Deviation and Carson's Bandwidth
    delta_f = beta * fm
    carsons_bw = 2 * (delta_f + fm)
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Modulation Index (β)", f"{beta:.2f}")
    col2.metric("Peak Frequency Deviation (Δf)", f"{delta_f:.1f} Hz")
    col3.metric("Carson's Bandwidth Estimate", f"{carsons_bw:.1f} Hz")
    
    fig_fm = create_domain_plots(
        t, fm_signal, "Time Domain", "Amplitude (V)", "rgba(224, 64, 251, 1)",
        freq_fm, fft_fm, "Spectrum", "Amplitude (V)", "rgba(224, 64, 251, 1)"
    )
    st.plotly_chart(fig_fm, use_container_width=True)
    
    st.markdown(
        "💡 **Engineering Note on FM Spectrum:** Unlike AM, FM is a non-linear process resulting "
        "in an infinite number of sidebands spaced at intervals of $f_m$ around the carrier $f_c$. "
        "The sideband amplitudes are governed by Bessel functions of the first kind $J_n(\\beta)$. "
        "Carson's Rule approximates the bandwidth containing 98% of the total signal power."
    )

# ----------------------------------------------------
# TAB 5: Phase Modulation (PM)
# ----------------------------------------------------
with tab5:
    st.markdown('<div class="section-header">Phase Modulation (PM)</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="formula-box">Mathematical Expression: '
        's<sub>PM</sub>(t) = A<sub>c</sub> &bull; cos(2&pi;f<sub>c</sub>t + k<sub>p</sub> &bull; m(t))</div>', 
        unsafe_allow_html=True
    )
    
    # Peak Phase Deviation
    delta_theta = kp * Am
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Phase Sensitivity (kp)", f"{kp:.2f} rad/V")
    col2.metric("Peak Phase Deviation (Δθ)", f"{delta_theta:.2f} rad")
    col3.metric("Peak Deviation in Degrees", f"{np.degrees(delta_theta):.1f}°")
    
    fig_pm = create_domain_plots(
        t, pm_signal, "Time Domain", "Amplitude (V)", "rgba(255, 215, 0, 1)",
        freq_pm, fft_pm, "Spectrum", "Amplitude (V)", "rgba(255, 215, 0, 1)"
    )
    st.plotly_chart(fig_pm, use_container_width=True)
    
    st.markdown(
        "💡 **Engineering Note on PM vs FM:** Phase modulation is closely related to frequency modulation. "
        "In PM, the instantaneous phase deviation is proportional to the message signal $m(t)$, "
        "whereas in FM, the instantaneous frequency deviation is proportional to the message signal $m(t)$ "
        "(meaning phase deviation is proportional to the integral of the message signal $\\int m(\\tau)d\\tau$)."
    )

# ----------------------------------------------------
# TAB 6: Signal Analysis & Data Export
# ----------------------------------------------------
with tab6:
    st.markdown('<div class="section-header">Comprehensive Signal Characterization</div>', unsafe_allow_html=True)
    
    # Define dictionary of all generated signals
    signals_dict = {
        "Message Signal": message,
        "Carrier Signal": carrier,
        "AM Signal": am_signal,
        "FM Signal": fm_signal,
        "PM Signal": pm_signal
    }
    
    # Generate statistics table
    try:
        analysis_df = generate_analysis_table(signals_dict)
        
        # Display table using Streamlit dataframe styled container
        st.dataframe(
            analysis_df.style.format({
                "Power (W)": "{:.4f}",
                "RMS Value (V)": "{:.4f}",
                "Peak Amplitude (V)": "{:.4f}",
                "Crest Factor": "{:.4f}"
            }),
            use_container_width=True
        )
        
        # Export as CSV download button
        csv_data = analysis_df.to_csv(index=False).encode('utf-8')
        
        st.download_button(
            label="📥 Export Analysis Metrics as CSV",
            data=csv_data,
            file_name="analog_communication_analysis.csv",
            mime="text/csv",
            help="Downloads the statistical metrics table as a CSV file for lab reporting."
        )
        
    except Exception as e:
        st.error(f"Failed to generate analysis table: {str(e)}")
        
    # Educational guide card
    st.markdown("---")
    st.markdown("### 📘 Signal Parameters Definitions")
    
    guide_col1, guide_col2 = st.columns(2)
    with guide_col1:
        st.markdown(
            "* **Signal Power ($P$):** The average electrical power dissipated by the signal across a $1\\,\\Omega$ resistor. "
            "For digital signals, it is computed as the mean of the squared samples: $P = \\frac{1}{N} \\sum s[n]^2$.\n"
            "* **RMS Value ($V_{RMS}$):** The Root Mean Square voltage, representing the equivalent DC voltage that would "
            "deliver the same average power: $V_{RMS} = \\sqrt{P}$."
        )
    with guide_col2:
        st.markdown(
            "* **Peak Amplitude ($V_{peak}$):** The maximum absolute voltage level reached by the signal: $V_{peak} = \\max(|s(t)|)$.\n"
            "* **Crest Factor ($C$):** The ratio of the peak amplitude to the RMS value: $C = \\frac{V_{peak}}{V_{RMS}}$. "
            "It measures the 'peakiness' of a waveform. A pure sine wave has a Crest Factor of $\\sqrt{2} \\approx 1.414$."
        )

# ----------------------------------------------------
# Footer
# ----------------------------------------------------
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #718096; font-size: 0.85rem;'>"
    "AI-Powered Analog Communication Toolbox &bull; Designed for Engineering Education & Labs"
    "</div>", 
    unsafe_allow_html=True
)
