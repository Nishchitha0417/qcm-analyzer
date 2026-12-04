# QCM Multi-File Overlay & Dynamic Selection Analyzer

An interactive Streamlit web application for overlaying multiple Quartz Crystal Microbalance (QCM) frequency time-series datasets, inspecting normalized frequency shifts across harmonics, and computing window-specific signal metrics.

**Live App:** [https://qcm-analyzer-cs7mp5zufu2gjpbxfzctnc.streamlit.app/](https://qcm-analyzer-cs7mp5zufu2gjpbxfzctnc.streamlit.app/)

---

## Key Features

* **Multi-File & Multi-Harmonic Overlay:** Upload one or more QCM CSV files and choose which traces to plot on a single interactive graph, defaulting to `n=1` so users can add higher harmonics on demand.
* **Normalized Frequency Shift ($\Delta f / n$):** Automatically computes harmonic-normalized frequency shift relative to each trace's initial reference point:

$$\Delta f_n(t) = \frac{f_n(t) - f_{0,n}}{n}$$


* **Dynamic Time-Window Selection:** Box-select or lasso-select directly on the Plotly chart—or adjust **Start Time (s)** and **End Time (s)** manually—to update the active analysis window in real time.
* **Window & Trace Metrics Table:** Calculates `Min Y (Hz)`, `Max Y (Hz)`, `Peak-to-Peak Δf / n (Hz)`, `Graph Std Dev (Hz)`, `Noise σ (Hz)`, `SNR` ($\Delta f_{\text{window}} / \sigma$), and `Data Points Count` for active traces in the selected window.
* **Built-In Formula Reference:** Includes a collapsible methodology expander detailing the equations used for normalization, peak-to-peak shift, noise standard deviation ($\sigma$), and SNR.

---

## Expected CSV Format

* **`Relative_time`:** Numeric time column (in seconds) used as the x-axis and window filter.
* **Frequency columns:** Columns matching `Frequency_<number>` (such as `Frequency_1`, `Frequency_3`, `Frequency_5`) or a `Resonance_Frequency` column.

---

## How to Use

1. Open [https://qcm-analyzer-cs7mp5zufu2gjpbxfzctnc.streamlit.app/](https://qcm-analyzer-cs7mp5zufu2gjpbxfzctnc.streamlit.app/) in your browser.


2. Upload one or more QCM `.csv` files using the file uploader.
3. Select or deselect traces in **1. Select Files & Harmonics to Overlay**.
4. Drag a box/lasso on the graph or enter start/end times in **3. Active Selected Window Range (Seconds)** to inspect metrics in **4. Selected Window Metrics**.

---

## Run Locally

```bash
pip install -r requirements.txt
streamlit run qcm_app.py

```

---

## Notes & Data Privacy

* Avoid uploading confidential, proprietary, or restricted experimental data to a public hosted app unless approved for external use.
* For local Windows runs where OpenBLAS thread allocation causes startup errors, set `OPENBLAS_NUM_THREADS=1` before launching Streamlit.
