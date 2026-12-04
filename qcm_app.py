import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import re

st.set_page_config(page_title="QCM Multi-File Overlay Analyzer", layout="wide")
st.title("QCM Multi-File Overlay & Dynamic Selection Analyzer")

# --- COLLAPSIBLE FORMULA & METHODOLOGY WINDOW ---
with st.expander("ℹ️ Click to View Calculations & Mathematical Formulas"):
    st.markdown(r"""
    ### 1. Normalized Frequency Shift ($\Delta f / n$)
    $$\Delta f_n(t) = \frac{f_n(t) - f_{0,n}}{n}$$
    
    ### 2. Peak-to-Peak Window Frequency Shift
    $$\Delta f_{\text{window}} = \text{Max } Y - \text{Min } Y$$
    
    ### 3. Baseline Noise Standard Deviation ($\sigma$) & SNR
    $$\sigma = \sqrt{\frac{1}{N - 1} \sum_{i=1}^{N} (x_i - \bar{x})^2}, \quad \text{SNR} = \frac{\Delta f_{\text{window}}}{\sigma}$$
    """)

uploaded_files = st.file_uploader("Upload Multiple QCM CSV Files", type=["csv"], accept_multiple_files=True)

if uploaded_files:
    all_datasets = {}
    
    for file_obj in uploaded_files:
        try:
            df = pd.read_csv(file_obj, on_bad_lines='skip')
        except Exception:
            file_obj.seek(0)
            df = pd.read_csv(file_obj, engine='python', on_bad_lines='skip')
            
        df = df.dropna(subset=['Relative_time']).reset_index(drop=True)
        
        candidate_cols = [c for c in df.columns if re.match(r"^Frequency_\d+$", c)]
        if not candidate_cols and "Resonance_Frequency" in df.columns:
            candidate_cols = ["Resonance_Frequency"]
            
        f0_base = None
        for c in candidate_cols:
            non_empty = df[c].dropna()
            if not non_empty.empty:
                f0_base = non_empty.iloc[0]
                break

        file_harmonics = []
        for c in candidate_cols:
            non_empty = df[c].dropna()
            if non_empty.empty:
                continue
                
            base_f = non_empty.iloc[0]
            idx_match = re.findall(r"\d+", c)
            idx = int(idx_match[0]) if idx_match else 0
            n_est = max(1, int(round(base_f / f0_base))) if f0_base else 1
            
            col_name = f"dfn_{idx}"
            df[col_name] = (df[c] - base_f) / n_est
            file_harmonics.append({
                "col": col_name, 
                "label": f"{file_obj.name} [n={n_est}]", 
                "n": n_est
            })
            
        if file_harmonics:
            all_datasets[file_obj.name] = {"df": df, "harmonics": file_harmonics}

    if all_datasets:
        all_trace_options = []
        default_traces = []
        for fname, data in all_datasets.items():
            for h in data["harmonics"]:
                all_trace_options.append(h["label"])
                if h["n"] == 1:
                    default_traces.append(h["label"])

        if not default_traces:
            default_traces = all_trace_options

        # --- 1. Select Traces ---
        st.subheader("1. Select Files & Harmonics to Overlay")
        selected_traces = st.multiselect(
            "Choose traces to display on single plot:", 
            options=all_trace_options, 
            default=default_traces
        )

        global_t_min = float(min(d["df"]['Relative_time'].min() for d in all_datasets.values()))
        global_t_max = float(max(d["df"]['Relative_time'].max() for d in all_datasets.values()))

        # Ensure session_state range values stay strictly bounded within current file limits
        if "win_start" not in st.session_state:
            st.session_state["win_start"] = global_t_min
        else:
            st.session_state["win_start"] = max(global_t_min, min(st.session_state["win_start"], global_t_max))

        if "win_end" not in st.session_state:
            st.session_state["win_end"] = global_t_max
        else:
            st.session_state["win_end"] = max(global_t_min, min(st.session_state["win_end"], global_t_max))

        # --- 2. Interactive Graph ---
        st.subheader("2. Interactive Graph (Box Select or Zoom on Graph to Update Table)")
        
        fig = go.Figure()
        for fname, data in all_datasets.items():
            df_file = data["df"]
            for h in data["harmonics"]:
                if h["label"] in selected_traces:
                    fig.add_trace(
                        go.Scatter(
                            x=df_file['Relative_time'], 
                            y=df_file[h["col"]], 
                            mode='lines+markers', 
                            name=h["label"],
                            marker=dict(size=4)
                        )
                    )

        # Custom Font, Graph Name & Bold High-Visibility Plotly Layout (Zero Title/Legend Overlap)
        fig.update_layout(
            title=dict(
                text="<b>Normalized QCM Frequency Shift (Δf / n) vs. Relative Time</b>",
                font=dict(size=24, color="#000000", family="Arial, sans-serif"),
                xref="container",
                yref="container",
                x=0.01,
                xanchor="left",
                y=0.98,
                yanchor="top"
            ),
            font=dict(
                size=18, 
                color="#000000",
                family="Arial, sans-serif"
            ),
            xaxis=dict(
                title=dict(text="<b>Relative Time (s)</b>", font=dict(size=21, color="#000000")),
                tickfont=dict(size=18, color="#000000"),
                tickprefix="<b>",
                ticksuffix="</b>",
                showgrid=True,
                gridcolor="lightgrey"
            ),
            yaxis=dict(
                title=dict(text="<b>Δf / n (Hz)</b>", font=dict(size=21, color="#000000")),
                tickfont=dict(size=18, color="#000000"),
                tickprefix="<b>",
                ticksuffix="</b>",
                showgrid=True,
                gridcolor="lightgrey"
            ),
            hovermode="x unified",
            hoverlabel=dict(font=dict(size=16, color="#000000")),
            margin=dict(l=60, r=40, t=145, b=60),
            dragmode="select",
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="left",
                x=0.0,
                font=dict(size=18, color="#000000")
            )
        )

        # Capture selection events natively
        event_data = st.plotly_chart(
            fig, 
            use_container_width=True, 
            on_select="rerun", 
            selection_mode=["box", "lasso"]
        )

        # Parse bounds from range selection or individual selected points
        selection_changed = False
        if event_data and "selection" in event_data:
            sel = event_data["selection"]
            
            # Check range bounds (from box select or zoom)
            if "range" in sel and "x" in sel["range"]:
                x_range = sel["range"]["x"]
                if len(x_range) == 2:
                    new_s = max(global_t_min, min(float(min(x_range)), global_t_max))
                    new_e = max(global_t_min, min(float(max(x_range)), global_t_max))
                    if abs(new_s - st.session_state["win_start"]) > 1e-9 or abs(new_e - st.session_state["win_end"]) > 1e-9:
                        st.session_state["win_start"] = new_s
                        st.session_state["win_end"] = new_e
                        selection_changed = True
            # Fallback to selected points
            elif "points" in sel and len(sel["points"]) > 0:
                x_vals = [p["x"] for p in sel["points"] if "x" in p]
                if x_vals:
                    new_s = max(global_t_min, min(float(min(x_vals)), global_t_max))
                    new_e = max(global_t_min, min(float(max(x_vals)), global_t_max))
                    if abs(new_s - st.session_state["win_start"]) > 1e-9 or abs(new_e - st.session_state["win_end"]) > 1e-9:
                        st.session_state["win_start"] = new_s
                        st.session_state["win_end"] = new_e
                        selection_changed = True

        if selection_changed:
            st.rerun()

        # --- 3. Selected Window Range Controls ---
        st.subheader("3. Active Selected Window Range (Seconds)")
        col1, col2, col3 = st.columns([2, 2, 1])
        with col1:
            t_start = st.number_input(
                "Start Time (s)", 
                min_value=global_t_min, 
                max_value=global_t_max, 
                value=st.session_state["win_start"],
                key="win_start_input"
            )
        with col2:
            t_end = st.number_input(
                "End Time (s)", 
                min_value=global_t_min, 
                max_value=global_t_max, 
                value=st.session_state["win_end"],
                key="win_end_input"
            )
        with col3:
            st.write("")
            st.write("")
            if st.button("Reset Window"):
                st.session_state["win_start"] = global_t_min
                st.session_state["win_end"] = global_t_max
                st.rerun()

        st.session_state["win_start"] = t_start
        st.session_state["win_end"] = t_end

        start_time = min(t_start, t_end)
        end_time = max(t_start, t_end)

        # --- 4. Calculate Metrics Strictly within Window ---
        results = []
        for fname, data in all_datasets.items():
            df_file = data["df"]
            win_df = df_file[(df_file['Relative_time'] >= start_time) & (df_file['Relative_time'] <= end_time)]
            
            for h in data["harmonics"]:
                if h["label"] in selected_traces:
                    full_vals = df_file[h["col"]].dropna()
                    graph_std = full_vals.std() if len(full_vals) > 1 else np.nan

                    vals = win_df[h["col"]].dropna()
                    if len(vals) > 1:
                        min_y = vals.min()
                        max_y = vals.max()
                        delta_f_ptp = max_y - min_y
                        noise_std = vals.std()
                        snr = delta_f_ptp / noise_std if noise_std > 0 else np.nan
                        
                        results.append({
                            "File & Harmonic": h["label"],
                            "Min Y (Hz)": round(min_y, 3),
                            "Max Y (Hz)": round(max_y, 3),
                            "Peak-to-Peak Δf / n (Hz)": round(delta_f_ptp, 3),
                            "Graph Std Dev (Hz)": round(graph_std, 3) if pd.notna(graph_std) else np.nan,
                            "Noise σ (Hz)": round(noise_std, 3),
                            "SNR": round(snr, 2),
                            "Data Points Count": len(vals)
                        })

        st.subheader("4. Selected Window Metrics")
        if results:
            st.dataframe(pd.DataFrame(results), use_container_width=True)
        else:
            st.warning("No data points found in selected time window.")