# AI-Powered Analog Communication Toolbox

An interactive, high-fidelity Python-based engineering dashboard built with **Streamlit** and **Plotly** to simulate, visualize, and analyze analog modulation techniques, including **Amplitude Modulation (AM)**, **Frequency Modulation (FM)**, and **Phase Modulation (PM)**.

---

## Features

1. **Message & Carrier Signal Generation:** Generate sinusoidal message and carrier signals. Configure amplitudes, frequencies, durations, and sampling rates in real-time.
2. **Frequency Analysis (FFT):** Calculates and displays the single-sided FFT amplitude spectrum for all signals, with accurate scaling representing peak time-domain amplitude.
3. **Modulation Visualizations:**
   - **AM:** Standard Double Sideband Large Carrier (DSB-LC) with user-controlled modulation index $m$. Features envelope tracing overlay.
   - **FM:** Single-tone frequency modulation with modulation index $\beta$, calculated frequency deviation, and Carson's Bandwidth.
   - **PM:** Phase modulation with phase sensitivity $k_p$ and calculated peak phase deviation.
4. **Signal Diagnostics:** Real-time Nyquist-Shannon sampling rate diagnostics to avoid aliasing and ensure visualization resolution.
5. **Detailed Signal Characterization:** Calculates Signal Power, RMS value, Peak Amplitude, and Crest Factor for all signals.
6. **Data Export:** Download computed statistical characteristics of all signals as a CSV file.
7. **Premium Engineering Theme:** Dark-mode friendly, premium aesthetic charts featuring interactive hover, zoom, and SVG/PNG plot export.

---

## Mathematical Formulation

### 1. Message Signal
$$m(t) = A_m \cos(2\pi f_m t)$$

### 2. Carrier Signal
$$c(t) = A_c \cos(2\pi f_c t)$$

### 3. Amplitude Modulation (AM)
$$s_{\text{AM}}(t) = A_c \left[ 1 + m \cos(2\pi f_m t) \right] \cos(2\pi f_c t)$$

### 4. Frequency Modulation (FM)
$$s_{\text{FM}}(t) = A_c \cos\left( 2\pi f_c t + \beta \sin(2\pi f_m t) \right)$$

### 5. Phase Modulation (PM)
$$s_{\text{PM}}(t) = A_c \cos\left( 2\pi f_c t + k_p m(t) \right)$$

---

## Project Structure

```text
Analog_Communication_Toolbox/
│
├── app.py                  # Main Streamlit dashboard interface
├── requirements.txt        # Python dependency specifications
├── README.md               # User guide & instructions
│
├── modules/                # Signal processing algorithms
│   ├── __init__.py         # Module package indicator
│   ├── signal_generator.py # Sine wave generation
│   ├── modulation.py       # AM, FM, PM formulas
│   ├── fft_analysis.py     # FFT calculation and scaling
│   └── analysis.py         # Signal power, RMS, crest factor calculation
│
└── assets/                 # Storage for generated reports or media
```

---

## Getting Started in VS Code

Follow these steps to run the simulation project on your local machine.

### Prerequisites
Make sure you have **Python 3.8+** installed.

### 1. Open the Project Folder
Open Visual Studio Code, select **File > Open Folder...**, and select the project directory:
`C:\Users\Nabin\.gemini\antigravity\scratch\Analog_Communication_Toolbox`

### 2. Set Up a Virtual Environment (Optional but Recommended)
Open the VS Code Terminal (`Ctrl + Shift + ~` or **Terminal > New Terminal**) and run:
```bash
# Create a virtual environment
python -m venv venv

# Activate the virtual environment
# On Windows (Command Prompt):
venv\Scripts\activate.bat
# On Windows (PowerShell):
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies
Run the following command to install required libraries:
```bash
pip install -r requirements.txt
```

### 4. Run the Streamlit Application
Start the dashboard locally:
```bash
streamlit run app.py
```
A browser tab should open automatically at `http://localhost:8501`. If it does not, copy and paste the network URL shown in the terminal.

---

## Interactive Plot Operations
- **Hover:** Hover your mouse cursor over lines to read specific time, amplitude, and frequency values.
- **Zoom/Pan:** Click and drag on any graph to zoom in on specific cycles or spectral sidebands. Double-click to reset view.
- **Export Figure:** Hover over the top-right of any Plotly plot and click the **camera icon** to download the chart as a high-quality PNG image.
