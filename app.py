"""
DakiyaOS — Intelligent Courier Route & Packing Planning System
Design and Analysis of Algorithms (DAA) Capstone Project
Classic Academic Web Dashboard (Oxford Navy, Slate, Ivory, Muted Greens & Reds).
"""

import os
import sys
import json
import base64
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

# Ensure project root is in sys.path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from core.models import Parcel
from core.pipeline import CourierPlanningEngine
from core.developer_view import render_know_about_developer_page

try:
    from core.dev_img_data import DEV_PHOTO_B64
except ImportError:
    DEV_PHOTO_B64 = ""

try:
    from core.brand_assets import DAKIYA_BANNER_B64, DAKIYA_LOGO_B64, DAKIYA_FAVICON_B64
except ImportError:
    DAKIYA_BANNER_B64, DAKIYA_LOGO_B64, DAKIYA_FAVICON_B64 = "", "", ""


def _has_streamlit_context() -> bool:
    """Returns True when executed by Streamlit runner or AppTest rather than bare Python import."""
    try:
        from streamlit.runtime.scriptrunner import get_script_run_ctx
        return get_script_run_ctx() is not None
    except Exception:
        return False


def _load_b64_asset(file_path: str, fallback: str = "") -> str:
    full_path = os.path.join(BASE_DIR, file_path)
    if os.path.exists(full_path):
        try:
            with open(full_path, "rb") as f:
                return base64.b64encode(f.read()).decode("utf-8")
        except Exception:
            pass
    return fallback


CLASSIC_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Merriweather:ital,wght@0,400;0,700&family=Source+Sans+3:wght@400;600;700&family=Source+Code+Pro:wght@400;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Source Sans 3', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
        color: #1A202C;
    }

    h1, h2, h3, h4, .serif-font {
        font-family: 'Merriweather', Georgia, serif;
        color: #1B365D;
        font-weight: 700;
        letter-spacing: -0.01em;
    }

    /* Classic Banner Container with subtle matte overlay (no radiant glow) */
    .dakiya-hero {
        position: relative;
        border: 1px solid #1B365D;
        border-left: 6px solid #B7791F;
        border-radius: 6px;
        overflow: hidden;
        margin-bottom: 18px;
        background-color: #132033;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.08);
    }
    .dakiya-hero-scrim {
        background-color: rgba(19, 32, 51, 0.80);
        padding: 20px 26px;
        display: flex;
        align-items: center;
        gap: 20px;
        flex-wrap: wrap;
    }
    .dakiya-logo-frame {
        width: 82px;
        height: 82px;
        border-radius: 8px;
        border: 2px solid #CBD5E1;
        object-fit: cover;
        background-color: #132033;
        flex-shrink: 0;
    }
    .header-title {
        font-size: 28px;
        font-weight: 700;
        color: #FFFFFF;
        margin: 0 0 4px 0;
        font-family: 'Merriweather', Georgia, serif;
        letter-spacing: 0.01em;
    }
    .header-subtitle {
        font-size: 14px;
        color: #E2E8F0;
        margin: 0;
        font-weight: 400;
    }
    .academic-tag {
        display: inline-block;
        background-color: rgba(248, 250, 252, 0.12);
        color: #F1F5F9;
        font-size: 11px;
        font-weight: 600;
        padding: 3px 9px;
        border-radius: 3px;
        border: 1px solid rgba(203, 213, 225, 0.35);
        margin-top: 9px;
        font-family: 'Source Code Pro', monospace;
    }

    /* Classic Metric Cards */
    .metric-card {
        background-color: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-top: 3px solid #1B365D;
        border-radius: 4px;
        padding: 14px 16px;
        box-shadow: 0 1px 2px rgba(0,0,0,0.03);
    }
    .metric-label {
        font-size: 11px;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #64748B;
        font-weight: 700;
        margin-bottom: 4px;
    }
    .metric-value {
        font-size: 22px;
        font-weight: 700;
        color: #1B365D;
        font-family: 'Merriweather', Georgia, serif;
    }
    .metric-sub {
        font-size: 11.5px;
        color: #475569;
        margin-top: 3px;
    }

    .stDataFrame {
        border: 1px solid #E2E8F0;
        border-radius: 4px;
    }

    .phase-badge {
        background-color: #F1F5F9;
        color: #1E293B;
        border: 1px solid #CBD5E1;
        border-left: 4px solid #1B365D;
        padding: 4px 12px;
        border-radius: 3px;
        font-size: 12px;
        font-weight: 700;
        font-family: 'Source Code Pro', monospace;
        display: inline-block;
        margin-bottom: 12px;
    }

    .classic-note {
        background-color: #FAF5EB;
        border-left: 4px solid #B7791F;
        padding: 12px 16px;
        border-radius: 0 4px 4px 0;
        font-size: 13px;
        color: #744210;
        margin: 14px 0;
    }

    .util-bar-bg {
        width: 100%;
        height: 8px;
        background-color: #E2E8F0;
        border-radius: 4px;
        overflow: hidden;
        margin-top: 6px;
    }
    .util-bar-fill {
        height: 100%;
        background-color: #1B365D;
    }
</style>
"""


def _render_top_header():
    banner_b64 = _load_b64_asset("assets/dakiya_banner_web.jpg", DAKIYA_BANNER_B64)
    logo_b64 = _load_b64_asset("assets/dakiya_logo_sm.jpg", DAKIYA_LOGO_B64)

    bg_style = (
        f'background-image: url("data:image/jpeg;base64,{banner_b64}"); '
        "background-size: cover; background-position: center;"
        if banner_b64 else ""
    )
    logo_tag = (
        f'<img src="data:image/jpeg;base64,{logo_b64}" class="dakiya-logo-frame" alt="DakiyaOS Logo" />'
        if logo_b64 else ""
    )

    st.markdown(f"""
    <div class="dakiya-hero" style='{bg_style}'>
        <div class="dakiya-hero-scrim">
            {logo_tag}
            <div>
                <div class="header-title">DakiyaOS</div>
                <div class="header-subtitle">
                    Intelligent Courier Route & Packing Planning System &bull; DAA Capstone Project
                </div>
                <div class="academic-tag">
                    Multi-Key Sorting &bull; 0/1 Knapsack DP &bull; Min-Heap Dijkstra &bull; Nearest Neighbor TSP &bull; 2-Opt Local Search
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    view_choice = st.radio(
        "Navigation:",
        [
            "🚚 DakiyaOS Courier System",
            "👨‍💻 Know About Developer"
        ],
        index=0,
        horizontal=True,
        help="Navigate between DakiyaOS Courier Planning System and Developer Profile"
    )
    st.markdown("<hr style='margin: 8px 0 18px 0; border: none; border-top: 1px solid #CBD5E1;'>", unsafe_allow_html=True)
    return view_choice


def render_courier_planning_system():
    """Renders the full DakiyaOS Courier Dispatch Planning Dashboard."""
    logo_b64 = _load_b64_asset("assets/dakiya_logo_sm.jpg", DAKIYA_LOGO_B64)
    if logo_b64:
        st.sidebar.markdown(
            f'<div style="text-align:center; margin-bottom:10px;"><img src="data:image/jpeg;base64,{logo_b64}" style="width:92px; height:92px; border-radius:6px; border:1px solid #CBD5E1;" alt="DakiyaOS Logo" /></div>',
            unsafe_allow_html=True
        )

    st.sidebar.markdown("### DakiyaOS Dispatch Settings")

    scenario_choice = st.sidebar.selectbox(
        "Select Problem Dataset:",
        [
            "Small Academic Scenario (8 pkgs, 5 nodes)",
            "Medium Metropolitan Scenario (25 pkgs, 12 nodes)",
            "Large City-Scale Scenario (100 pkgs, 35 nodes)",
            "Upload Custom Parcel CSV"
        ],
        index=0
    )

    engine = CourierPlanningEngine()

    if scenario_choice.startswith("Small"):
        engine.load_scenario_from_file(os.path.join(BASE_DIR, "data/small_dataset.json"))
        default_capacity = 15.0
        default_volume = 50.0
    elif scenario_choice.startswith("Medium"):
        engine.load_scenario_from_file(os.path.join(BASE_DIR, "data/medium_dataset.json"))
        default_capacity = 40.0
        default_volume = 120.0
    elif scenario_choice.startswith("Large"):
        engine.load_scenario_from_file(os.path.join(BASE_DIR, "data/large_dataset.json"))
        default_capacity = 80.0
        default_volume = 250.0
    else:
        st.sidebar.markdown("#### Upload Parcel CSV")
        sample_csv_path = os.path.join(BASE_DIR, "data/parcels_sample.csv")
        if os.path.exists(sample_csv_path):
            with open(sample_csv_path, "r", encoding="utf-8") as sf:
                st.sidebar.download_button(
                    label="Download Sample CSV Template",
                    data=sf.read(),
                    file_name="dakiyaos_parcels_sample.csv",
                    mime="text/csv"
                )
        uploaded_file = st.sidebar.file_uploader("Upload CSV containing parcels", type=["csv"])
        engine.load_scenario_from_file(os.path.join(BASE_DIR, "data/medium_dataset.json"))
        if uploaded_file is not None:
            try:
                df = pd.read_csv(uploaded_file)
                df = df.dropna(subset=["destination_id"]) if "destination_id" in df.columns else df
                custom_parcels = []
                for idx, row in df.iterrows():
                    w_val = pd.to_numeric(row.get("weight", 2.0), errors="coerce")
                    v_val = pd.to_numeric(row.get("volume", 5.0), errors="coerce")
                    d_val = pd.to_numeric(row.get("deadline_hours", 4.0), errors="coerce")
                    val_num = pd.to_numeric(row.get("value", 25.0), errors="coerce")
                    custom_parcels.append(Parcel(
                        id=str(row.get("id", f"PKG-{idx+1}")),
                        destination_id=str(row.get("destination_id", "LOC-01")).strip(),
                        priority=str(row.get("priority", "Medium")).strip().title(),
                        deadline_hours=float(4.0 if pd.isna(d_val) else d_val),
                        weight=float(2.0 if pd.isna(w_val) else w_val),
                        volume=float(5.0 if pd.isna(v_val) else v_val),
                        value=float(25.0 if pd.isna(val_num) else val_num),
                        description=str(row.get("description", "Uploaded Item"))
                    ))
                if custom_parcels:
                    engine.parcels = custom_parcels
                    st.sidebar.success(f"Loaded {len(custom_parcels)} parcels onto Metro network.")
                else:
                    st.sidebar.warning("Uploaded CSV had 0 valid rows; keeping default pool.")
            except Exception as e:
                st.sidebar.error(f"Error parsing CSV: {e}")
        else:
            st.sidebar.info("Using sample Metropolitan pool until a CSV is uploaded.")
        default_capacity = 30.0
        default_volume = 100.0

    # Scenario-scoped slider keys fix stale-capacity carryover when switching datasets
    st.sidebar.markdown("---")
    st.sidebar.markdown("#### Vehicle Constraints")
    weight_cap = st.sidebar.slider(
        "Vehicle Weight Capacity (kg):",
        min_value=5.0,
        max_value=150.0,
        value=float(default_capacity),
        step=1.0,
        key=f"weight_cap_{scenario_choice}"
    )

    volume_cap = st.sidebar.slider(
        "Vehicle Volume Capacity (L):",
        min_value=10.0,
        max_value=350.0,
        value=float(default_volume),
        step=5.0,
        key=f"volume_cap_{scenario_choice}"
    )

    st.sidebar.markdown("---")
    st.sidebar.markdown("#### Algorithmic Parameters")

    sort_criterion = st.sidebar.selectbox(
        "Parcel Prioritization Criterion:",
        [
            ("composite", "Composite Score (Priority + Deadline + Density)"),
            ("deadline", "Earliest Deadline First (EDF)"),
            ("priority", "Strict Priority Rank (Critical > High > Med > Low)"),
            ("value_density", "Value Density (Value per kg)")
        ],
        format_func=lambda x: x[1]
    )[0]

    value_mode = st.sidebar.selectbox(
        "Knapsack Objective Metric:",
        [
            ("composite", "Maximize Multi-Criteria Priority Utility"),
            ("monetary", "Maximize Declared Monetary Value ($)")
        ],
        format_func=lambda x: x[1]
    )[0]

    use_2opt = st.sidebar.checkbox("Enable 2-Opt TSP Local Search", value=True)

    # Execute Pipeline (auto 0.1kg DP scaling for exact continuous fidelity)
    report = engine.execute_planning(
        weight_capacity=weight_cap,
        volume_capacity=volume_cap,
        sort_criterion=sort_criterion,
        use_2opt=use_2opt,
        value_mode=value_mode,
        scale_factor=None
    )
    summary = report.get_summary_dict()

    if report.missing_destinations:
        st.warning(
            f"Note: {len(report.missing_destinations)} unknown destination ID(s) in parcel pool were skipped from road routing: "
            f"{', '.join(report.missing_destinations)}"
        )
    if report.routing_stats.get("unreachable_nodes"):
        st.warning(
            f"Unreachable network nodes omitted from tour: {', '.join(report.routing_stats['unreachable_nodes'])}"
        )

    # Top Stats Row
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Parcels Selected</div>
            <div class="metric-value">{len(report.knapsack_result.selected_parcels)} <span style="font-size:14px;color:#64748B">/ {len(report.parcels)}</span></div>
            <div class="metric-sub">{len(report.knapsack_result.unselected_parcels)} deferred to next trip</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        util_w = min(100.0, report.knapsack_result.weight_utilization_pct)
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Payload Weight</div>
            <div class="metric-value">{report.knapsack_result.total_weight:.1f} <span style="font-size:14px;color:#64748B">kg</span></div>
            <div class="metric-sub">{report.knapsack_result.weight_utilization_pct}% of {weight_cap:.1f} kg max</div>
            <div class="util-bar-bg"><div class="util-bar-fill" style="width:{util_w}%"></div></div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Route Mileage</div>
            <div class="metric-value">{report.total_route_distance:.1f} <span style="font-size:14px;color:#64748B">km</span></div>
            <div class="metric-sub">{max(0, len(report.tour_sequence)-1)} route legs planned</div>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        unit_label = "$" if value_mode == "monetary" else "pts"
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Trip Utility ({unit_label})</div>
            <div class="metric-value">{report.knapsack_result.total_value:.1f}</div>
            <div class="metric-sub">0/1 DP Optimum ({1.0/report.knapsack_result.scale_factor:.1f} kg grid)</div>
        </div>
        """, unsafe_allow_html=True)

    with col5:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Compute Latency</div>
            <div class="metric-value">{report.total_pipeline_time_ms:.2f} <span style="font-size:14px;color:#64748B">ms</span></div>
            <div class="metric-sub">End-to-End Execution</div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Design & Planning",
        "Prioritization & DP Knapsack",
        "Dijkstra & TSP Routing",
        "Performance & Big-O",
        "Dispatch Report & Verification"
    ])

    # TAB 1: DESIGN & PLANNING
    with tab1:
        st.markdown('<div class="phase-badge">PHASE 1: PROBLEM DESIGN AND PLANNING</div>', unsafe_allow_html=True)
        st.markdown(r"""
        ### Problem Specification & Mathematical Formulation
        **DakiyaOS** models an end-to-end urban parcel distribution pipeline over a parcel pool $\mathcal{P} = \{p_1, p_2, \dots, p_N\}$ and physical road network $\mathcal{G} = (\mathcal{V}, \mathcal{E})$:
        1. **Prioritize** incoming parcels by SLA deadline urgency, tier weight, and economic value density.
        2. **Pack** an optimal discrete subset $\mathcal{S} \subseteq \mathcal{P}$ subject to weight limit $W_{max}$ and volume limit $V_{max}$ via **0/1 Knapsack Dynamic Programming**.
        3. **Route** the dispatch vehicle from Depot $v_0 \in \mathcal{V}$ across all active delivery nodes $\mathcal{V}_{\mathcal{S}}$ and back using **Dijkstra's Algorithm** and **Nearest Neighbor TSP + 2-Opt Local Search**.
        """)

        st.markdown("""
        <div class="classic-note">
            <strong>Algorithmic Pipeline Integration:</strong>
            Multi-Key Sorting (MergeSort / QuickSort) &rarr; 0/1 Knapsack DP (Capacity Constrained Selection) &rarr; Dijkstra's Min-Heap Algorithm &rarr; Nearest Neighbor Heuristic &rarr; 2-Opt Local Search.
        </div>
        """, unsafe_allow_html=True)

        c1, c2 = st.columns([1, 1])
        with c1:
            st.markdown("#### Parcel Attribute Schema")
            st.markdown(r"""
            - **Identifier ($id$)**: Unique tracking code (e.g. `PKG-01`).
            - **Destination ($dest$)**: Target node in road graph $\mathcal{V}$.
            - **Priority Tier**: `Critical` (4) &bull; `High` (3) &bull; `Medium` (2) &bull; `Low` (1).
            - **Deadline ($T_{due}$)**, **Weight ($w_i$ kg)**, **Volume ($v_i$ L)**, **Value ($u_i$)**.
            - **Composite Priority Score**:
              $$\text{Score}(p_i) = \frac{10}{T_{due} + 0.5} + 5 \cdot \text{PriorityLevel} + \frac{u_i}{\max(w_i, 0.1)}$$
            """)

        with c2:
            depot_node = engine.graph.nodes.get(engine.depot_id)
            depot_name = depot_node.name if depot_node else "N/A"
            st.markdown("#### Road Network & Vehicle Graph Design")
            st.markdown(f"""
            - **Logistics Hub (Depot)**: `{engine.depot_id}` ({depot_name})
            - **Total Registered Locations**: `{len(engine.graph.nodes)}` delivery nodes
            - **Graph Structure**: Adjacency List `G = (V, E)`
            - **Road Segments**: `{len(engine.graph.edges)}` weighted physical segments
            - **Vehicle Payload Limits**: `W_max = {weight_cap:.1f} kg` | `V_max = {volume_cap:.1f} L`
            """)

        st.markdown("#### Ingested Candidate Parcel Pool")
        df_parcels = pd.DataFrame([p.to_dict() for p in engine.parcels])
        st.dataframe(df_parcels, width="stretch", height=240)

    # TAB 2: PRIORITIZATION & DP KNAPSACK
    with tab2:
        st.markdown('<div class="phase-badge">PHASE 2: PACKAGE PRIORITIZATION AND BOX FILLING</div>', unsafe_allow_html=True)
        st.markdown("### Step 2.1: Parcel Sorting Comparison")
        st.markdown(r"""
        Parcels are sorted via our from-scratch **MergeSort** (guaranteed stable $\mathcal{O}(N \log N)$)
        and **QuickSort** (3-way median-of-three partitioning) alongside Python's native TimSort.
        """)

        s_col1, s_col2, s_col3 = st.columns(3)
        ms_info = report.sorting_stats["mergesort"]
        qs_info = report.sorting_stats["quicksort"]
        ts_info = report.sorting_stats["timsort"]

        with s_col1:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">MergeSort (Scratch)</div>
                <div class="metric-value">{ms_info['time_ms']:.4f} <span style="font-size:14px;color:#64748B">ms</span></div>
                <div class="metric-sub">{ms_info['comparisons']} comparisons | Stable O(N log N)</div>
            </div>
            """, unsafe_allow_html=True)
        with s_col2:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">QuickSort (3-Way Median-of-3)</div>
                <div class="metric-value">{qs_info['time_ms']:.4f} <span style="font-size:14px;color:#64748B">ms</span></div>
                <div class="metric-sub">{qs_info['comparisons']} comparisons | Average O(N log N)</div>
            </div>
            """, unsafe_allow_html=True)
        with s_col3:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Python TimSort</div>
                <div class="metric-value">{ts_info['time_ms']:.4f} <span style="font-size:14px;color:#64748B">ms</span></div>
                <div class="metric-sub">Built-in C Hybrid Baseline</div>
            </div>
            """, unsafe_allow_html=True)

        st.write("")
        st.markdown("### Step 2.2: Dynamic Programming 0/1 Knapsack Solution")
        st.markdown(rf"""
        Discrete package selection uses **0/1 Knapsack Dynamic Programming** (active discretization step: `{1.0/report.knapsack_result.scale_factor:.1f} kg`):
        $$DP[i][w] = \max\Big(DP[i-1][w], \; DP[i-1][w - w_i] + v_i\Big) \quad \text{{for }} w \ge w_i$$
        """)

        col_dp1, col_dp2 = st.columns([1, 1])
        with col_dp1:
            st.markdown("#### Selected Parcels (Vehicle Packing Plan)")
            if report.knapsack_result.selected_parcels:
                sel_data = [p.to_dict() for p in report.knapsack_result.selected_parcels]
                st.dataframe(
                    pd.DataFrame(sel_data)[["id", "destination_id", "priority", "deadline_hours", "weight", "volume", "value", "composite_score"]],
                    width="stretch"
                )
            else:
                st.warning("No parcels selected within current capacity constraints.")

        with col_dp2:
            st.markdown("#### Deferred Parcels (Next Trip Queue)")
            if report.knapsack_result.unselected_parcels:
                unsel_data = [p.to_dict() for p in report.knapsack_result.unselected_parcels]
                st.dataframe(
                    pd.DataFrame(unsel_data)[["id", "destination_id", "priority", "deadline_hours", "weight", "volume", "composite_score"]],
                    width="stretch"
                )
            else:
                st.info("All candidate parcels fit inside vehicle capacity.")

        st.markdown("#### Dynamic Programming Matrix Inspection")
        dp_df = report.knapsack_result.get_dp_dataframe(max_cols=20)
        st.dataframe(dp_df, width="stretch")

        st.markdown("#### Theoretical Optimality Comparison: 0/1 Integer DP vs Fractional Upper Bound")
        frac = report.fractional_result
        dp_val = report.knapsack_result.total_value
        frac_val = frac.get("upper_bound_value", 0.0)
        gap = round(((frac_val - dp_val) / max(frac_val, 1e-6)) * 100.0, 2)

        st.markdown(f"""
        - **0/1 Knapsack DP Value (Exact Integer Solution)**: **{dp_val:.2f}**
        - **Fractional Knapsack Upper Bound (Relaxation)**: **{frac_val:.2f}**
        - **Optimality Gap (Indivisibility / Volume Penalty)**: **{gap}%**
        """)

    # TAB 3: DIJKSTRA & TSP ROUTING
    with tab3:
        st.markdown('<div class="phase-badge">PHASE 3: ROUTE MAKER AND GRAPH PROCESSING</div>', unsafe_allow_html=True)
        st.markdown("### Shortest-Path Network & TSP Delivery Tour")
        st.markdown("""
        1. **Dijkstra's Algorithm (Min-Heap):** Computes exact shortest road paths across all required delivery stops.
        2. **Nearest Neighbor TSP:** Builds an initial closed tour visiting every stop from the depot.
        3. **2-Opt Local Search:** Systematically reverses tour sub-segments when total road length decreases.
        """)

        col_map, col_route = st.columns([1.2, 1])

        with col_map:
            st.markdown("#### DakiyaOS Route Network Visualization")
            fig = engine.plot_route_map(report)
            st.pyplot(fig)
            plt.close(fig)

        with col_route:
            st.markdown("#### TSP Route Sequence & Quality")
            r_stats = report.routing_stats
            st.markdown(f"""
            - **Final Route Sequence**: `{' -> '.join(report.tour_sequence)}`
            - **Nearest Neighbor Distance**: `{r_stats.get('nn_distance_km', 0.0):.2f} km`
            - **2-Opt Refined Distance**: `{r_stats.get('final_distance_km', 0.0):.2f} km`
            - **Distance Saved by 2-Opt**: `{r_stats.get('distance_saved_km', 0.0):.2f} km` ({r_stats.get('improvement_pct', 0.0)}% improvement)
            - **2-Opt Iterations**: `{r_stats.get('two_opt_iterations', 0)}` edge passes
            - **Routing Computation Time**: `{r_stats.get('total_routing_ms', 0.0):.3f} ms`
            """)

            st.markdown("#### Leg-by-Leg Turn Navigation")
            legs_df = pd.DataFrame(report.detailed_legs)
            if not legs_df.empty:
                legs_df["road_path_str"] = legs_df["road_path"].apply(lambda p: " -> ".join(p))
                st.dataframe(
                    legs_df[["leg_number", "from_node", "to_node", "distance_km", "road_path_str", "delivered_count"]],
                    width="stretch"
                )
            else:
                st.info("No active delivery legs for the current packing selection.")

    # TAB 4: PERFORMANCE TESTING & OPTIMIZATION
    with tab4:
        st.markdown('<div class="phase-badge">PHASE 4: PERFORMANCE TESTING AND OPTIMIZATION</div>', unsafe_allow_html=True)
        st.markdown("### Algorithmic Complexity & Empirical Profiling")

        st.markdown(r"""
        | Algorithmic Stage | Primary Technique | Worst-Case Time | Average Time | Space Complexity | Guarantee |
        | :--- | :--- | :--- | :--- | :--- | :--- |
        | **1. Package Sorting** | MergeSort (Divide & Conquer) | $\mathcal{O}(N \log N)$ | $\mathcal{O}(N \log N)$ | $\mathcal{O}(N)$ | Stable & Exact |
        | **2. Box Filling** | 0/1 Knapsack (Dynamic Prog.) | $\mathcal{O}(N \cdot W)$ | $\mathcal{O}(N \cdot W)$ | $\mathcal{O}(N \cdot W)$ | Mathematically Optimal |
        | **3. Road Distances** | Dijkstra (Min-Heap) | $\mathcal{O}((V + E) \log V)$ | $\mathcal{O}((V + E) \log V)$ | $\mathcal{O}(V + E)$ | Exact Shortest Paths |
        | **4. Route Planning** | Nearest Neighbor + 2-Opt | $\mathcal{O}(K^2)$ per pass | $\mathcal{O}(K^2)$ | $\mathcal{O}(K)$ | Approximation Heuristic |
        """)

        st.markdown("### Empirical Benchmark Charts")
        b_col1, b_col2 = st.columns(2)

        with b_col1:
            p1 = os.path.join(BASE_DIR, "output/sorting_scaling.png")
            p2 = os.path.join(BASE_DIR, "output/knapsack_scaling.png")
            if os.path.exists(p1):
                st.image(p1, caption="Sorting Scalability: MergeSort vs QuickSort vs TimSort", width="stretch")
            if os.path.exists(p2):
                st.image(p2, caption="0/1 Knapsack DP Runtime vs Candidate Items (N)", width="stretch")

        with b_col2:
            p3 = os.path.join(BASE_DIR, "output/tsp_scaling.png")
            p4 = os.path.join(BASE_DIR, "output/runtime_comparison.png")
            if os.path.exists(p3):
                st.image(p3, caption="TSP Route Quality & Runtime (NN vs 2-Opt)", width="stretch")
            if os.path.exists(p4):
                st.image(p4, caption="Stage-by-Stage Runtime Breakdown across Scales", width="stretch")

        st.markdown(r"""
        ### Future Scalability Improvements
        1. **Space-Optimized DP Matrix**: Rolling 1D/2-row arrays cut RAM usage from $\mathcal{O}(N \cdot W)$ to $\mathcal{O}(W)$ when item reconstruction isn't needed or using bitset DP.
        2. **Precomputed Road Distance Matrix**: Offline APSP caching with contraction hierarchies accelerates multi-vehicle routing.
        3. **Multi-Vehicle Fleet Routing (CVRP)**: Clarke-Wright Savings or Metaheuristics extend DakiyaOS from single-van trips to multi-truck fleets.
        """)

    # TAB 5: FINAL REPORT & DISPATCH MANIFEST
    with tab5:
        st.markdown('<div class="phase-badge">PHASE 5: FINAL REPORT AND DEMONSTRATION</div>', unsafe_allow_html=True)
        st.markdown("### Official DakiyaOS Dispatch Manifest & Verification")

        depot_node = engine.graph.nodes.get(engine.depot_id)
        depot_label = f"{engine.depot_id} ({depot_node.name})" if depot_node else engine.depot_id

        st.markdown(f"""
        <div style="background-color:#FFFFFF; border:1px solid #CBD5E1; border-left:4px solid #1B365D; padding:20px; border-radius:4px; font-family:'Source Code Pro', monospace; font-size:13px;">
            <div style="font-size:16px; font-weight:700; margin-bottom:10px; font-family:'Merriweather', serif; color:#1B365D;">
                DAKIYAOS DISPATCH MANIFEST &mdash; TRIP ORDER #2026-DAA-01
            </div>
            <div><strong>Origin Hub:</strong> {depot_label}</div>
            <div><strong>Assigned Vehicle:</strong> Standard Delivery Van #4</div>
            <div><strong>Payload Weight:</strong> {report.knapsack_result.total_weight:.2f} kg / {weight_cap:.1f} kg ({report.knapsack_result.weight_utilization_pct}% capacity)</div>
            <div><strong>Payload Volume:</strong> {report.knapsack_result.total_volume:.2f} L / {volume_cap:.1f} L ({report.knapsack_result.volume_utilization_pct}% capacity)</div>
            <div><strong>Total Route Distance:</strong> {report.total_route_distance:.2f} km</div>
            <div><strong>Estimated Route Duration:</strong> {summary['estimated_driving_mins']} minutes</div>
            <div><strong>Dispatch Route Sequence:</strong> {' &rarr; '.join(report.tour_sequence)}</div>
            <div style="margin-top:8px;"><strong>Loaded Parcels:</strong> {len(report.knapsack_result.selected_parcels)} item(s)</div>
        </div>
        """, unsafe_allow_html=True)

        st.write("")
        if report.knapsack_result.selected_parcels:
            manifest_rows = [
                {
                    "Seq": idx + 1,
                    "Parcel ID": p.id,
                    "Destination": p.destination_id,
                    "Priority": p.priority,
                    "Deadline (h)": p.deadline_hours,
                    "Weight (kg)": p.weight,
                    "Volume (L)": p.volume,
                    "Utility Score": p.composite_score,
                    "Contents": p.description
                }
                for idx, p in enumerate(report.knapsack_result.selected_parcels)
            ]
            st.dataframe(pd.DataFrame(manifest_rows), width="stretch")

        st.write("")
        st.markdown("#### Capstone Verification Checklist")
        chk1, chk2 = st.columns(2)
        with chk1:
            st.checkbox("Phase 1: Problem Clarity, Data Design & Graph Formalism", value=True, disabled=True)
            st.checkbox("Phase 2: MergeSort/QuickSort & 0/1 Knapsack DP Table", value=True, disabled=True)
            st.checkbox("Phase 3: Min-Heap Dijkstra & TSP Nearest Neighbor + 2-Opt", value=True, disabled=True)
        with chk2:
            st.checkbox("Phase 4: Scalability Benchmarks, Big-O Matrix & Scaling Charts", value=True, disabled=True)
            st.checkbox("Phase 5: Complete Report, Demo Traces & Classic DakiyaOS UI", value=True, disabled=True)

        st.markdown("#### Export Manifest Artifacts")
        summary_json = json.dumps(summary, indent=2)
        st.download_button(
            label="Download DakiyaOS Dispatch Summary (JSON)",
            data=summary_json,
            file_name="dakiyaos_dispatch_manifest.json",
            mime="application/json"
        )


def _render_developer_footer():
    _dev_b64 = _load_b64_asset("assets/developer.jpg", DEV_PHOTO_B64)
    _img_markup = (
        f'<img src="data:image/jpeg;base64,{_dev_b64}" '
        'style="width: 64px; height: 64px; border-radius: 50%; border: 2.5px solid #1B365D; object-fit: cover; box-shadow: 0 1px 4px rgba(0,0,0,0.08);" '
        'alt="Vibhash Kumar Giri" />'
        if _dev_b64 else ""
    )

    st.markdown(f"""
    <div style="margin-top: 55px; padding: 22px 28px; background-color: #F8F9FA; border: 1px solid #CBD5E1; border-top: 3px solid #1B365D; border-radius: 6px; box-shadow: 0 1px 4px rgba(0,0,0,0.03);">
        <div style="font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em; color: #718096; margin-bottom: 12px;">
            Developer Profile
        </div>
        <div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 16px;">
            <div style="display: flex; align-items: center; gap: 18px;">
                {_img_markup}
                <div>
                    <div style="font-size: 16px; font-weight: 700; color: #1B365D; font-family: 'Merriweather', Georgia, serif; margin-bottom: 2px;">
                        Vibhash Kumar Giri
                    </div>
                    <div style="font-size: 12.5px; font-weight: 600; color: #4A5568; margin-bottom: 4px;">
                        Lead Algorithm Developer & Full-Stack Engineer
                    </div>
                    <div style="font-size: 12px; color: #4A5568;">
                        <strong>Email:</strong> <a href="mailto:vibhash1487@gmail.com" style="color: #1B365D; font-weight: 600; text-decoration: underline;">vibhash1487@gmail.com</a>
                        &bull; <a href="https://www.linkedin.com/in/vibhash-kumar-giri-8a7243381/" target="_blank" style="color: #0A66C2; text-decoration: none; font-weight: 600;">LinkedIn</a>
                        &bull; <a href="https://github.com/VKG1487" target="_blank" style="color: #24292E; text-decoration: none; font-weight: 600;">GitHub</a>
                        &bull; <a href="https://leetcode.com/VKG1487" target="_blank" style="color: #B25E00; text-decoration: none; font-weight: 600;">LeetCode</a>
                    </div>
                </div>
            </div>
            <div style="text-align: right; font-size: 12px; color: #718096; line-height: 1.55;">
                <div style="font-weight: 700; color: #1B365D;">DakiyaOS &bull; DAA Capstone Project</div>
                <div>Department of Computer Science & Engineering</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)


# Execute UI only inside an active Streamlit runtime
if _has_streamlit_context():
    icon_file = os.path.join(BASE_DIR, "assets/dakiya_favicon.png")
    st.set_page_config(
        page_title="DakiyaOS | Courier Planning System",
        page_icon=icon_file if os.path.exists(icon_file) else "📦",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    st.markdown(CLASSIC_CSS, unsafe_allow_html=True)
    selected_view = _render_top_header()
    if selected_view == "👨‍💻 Know About Developer":
        render_know_about_developer_page()
    else:
        render_courier_planning_system()
    _render_developer_footer()


# -----------------------------------------------------------------------------
# VERCEL COMPATIBILITY EXPORTS
# -----------------------------------------------------------------------------
def app(environ=None, start_response=None):
    """Entrypoint export for Vercel Python serverless detector."""
    if start_response:
        start_response('200 OK', [('Content-Type', 'text/html; charset=utf-8')])
    index_file = os.path.join(BASE_DIR, 'index.html')
    if os.path.exists(index_file):
        with open(index_file, 'rb') as f:
            return [f.read()]
    return [b"DakiyaOS - Courier Planning System"]

handler = app
application = app
