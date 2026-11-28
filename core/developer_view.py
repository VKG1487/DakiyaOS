"""
Know About Developer Module for DakiyaOS
Renders a classic, professional, and formal portfolio page for Vibhash Kumar Giri.
"""

import os
import base64
import streamlit as st

try:
    from core.dev_img_data import DEV_PHOTO_B64
except ImportError:
    DEV_PHOTO_B64 = ""

try:
    from core.brand_assets import DAKIYA_BANNER_B64, DAKIYA_LOGO_B64
except ImportError:
    DAKIYA_BANNER_B64, DAKIYA_LOGO_B64 = "", ""


def get_image_base64(image_path: str, fallback: str = "") -> str:
    """Reads a local image and encodes it to base64 string, falling back cleanly."""
    if os.path.exists(image_path):
        try:
            with open(image_path, "rb") as f:
                return base64.b64encode(f.read()).decode("utf-8")
        except Exception:
            pass
    return fallback


def render_know_about_developer_page():
    """Renders the comprehensive 'Know About Developer' page."""
    img_b64 = get_image_base64("assets/developer.jpg", DEV_PHOTO_B64)
    img_src = f"data:image/jpeg;base64,{img_b64}" if img_b64 else ""

    st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Merriweather:ital,wght@0,400;0,700&family=Source+Sans+3:wght@400;600;700&family=Source+Code+Pro:wght@400;600&display=swap');

        .dev-header-box {
            background-color: #F8F9FA;
            border: 1px solid #CBD5E1;
            border-left: 5px solid #1B365D;
            padding: 20px 26px;
            margin-bottom: 22px;
            border-radius: 4px;
        }
        .dev-header-title {
            font-size: 24px;
            font-weight: 700;
            color: #1B365D;
            font-family: 'Merriweather', Georgia, serif;
            margin: 0 0 6px 0;
        }
        .dev-header-sub {
            font-size: 13.5px;
            color: #4A5568;
            margin: 0;
        }
        .profile-card {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 6px;
            padding: 24px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.03);
            margin-bottom: 20px;
        }
        .social-link-card {
            background-color: #FFFFFF;
            border: 1px solid #CBD5E1;
            border-radius: 6px;
            padding: 22px 18px;
            text-align: center;
            box-shadow: 0 1px 3px rgba(0,0,0,0.03);
            height: 100%;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            align-items: center;
        }
        .social-link-card:hover {
            border-color: #1B365D;
            box-shadow: 0 3px 10px rgba(27, 54, 93, 0.08);
        }
        .social-photo-circle {
            width: 86px;
            height: 86px;
            border-radius: 50%;
            object-fit: cover;
            border: 2px solid #1B365D;
            margin: 10px auto 12px auto;
            display: block;
        }
        .social-btn {
            display: inline-block;
            background-color: #1B365D;
            color: #FFFFFF !important;
            padding: 8px 18px;
            border-radius: 4px;
            font-size: 13px;
            font-weight: 600;
            text-decoration: none !important;
            margin-top: 12px;
        }
        .social-btn:hover {
            background-color: #0F2342;
            color: #FFFFFF !important;
        }
        .skill-box {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 6px;
            padding: 18px 22px;
            margin-bottom: 16px;
            box-shadow: 0 1px 2px rgba(0,0,0,0.02);
        }
        .skill-badge-item {
            display: inline-block;
            background-color: #F1F5F9;
            color: #1E293B;
            border: 1px solid #CBD5E1;
            padding: 5px 12px;
            border-radius: 4px;
            font-size: 12px;
            font-weight: 700;
            font-family: 'Source Code Pro', monospace;
            margin: 4px 6px 4px 0;
        }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="dev-header-box">
        <div class="dev-header-title">Know About the Developer</div>
        <div class="dev-header-sub">
            Architect of <strong>DakiyaOS</strong> &bull; Full-Stack Engineer &bull; Algorithm Designer
        </div>
    </div>
    """, unsafe_allow_html=True)

    col_photo, col_info = st.columns([1.15, 3])
    with col_photo:
        if img_src:
            st.markdown(f"""
            <div style="background:#FFFFFF; border:1px solid #CBD5E1; border-radius:6px; padding:12px; text-align:center;">
                <img src="{img_src}" style="width:100%; max-width:220px; border-radius:4px; object-fit:cover;" alt="Vibhash Kumar Giri" />
                <div style="margin-top:8px; font-size:12px; color:#4A5568; font-weight:600;">Vibhash Kumar Giri</div>
            </div>
            """, unsafe_allow_html=True)

    with col_info:
        st.markdown("""
        <div class="profile-card">
            <h2 style="margin: 0 0 6px 0; color: #1B365D; font-family: 'Merriweather', Georgia, serif; font-size: 24px;">
                Vibhash Kumar Giri
            </h2>
            <div style="font-size: 14px; font-weight: 600; color: #4A5568; margin-bottom: 8px;">
                Full-Stack Software Engineer & Algorithm Architect
            </div>
            <div style="font-size: 13px; color: #4A5568; margin-bottom: 14px;">
                <strong>Contact Email:</strong> <a href="mailto:vibhash1487@gmail.com" style="color: #1B365D; text-decoration: underline; font-weight: 600;">vibhash1487@gmail.com</a>
            </div>
            <div style="font-size: 13.5px; color: #2D3748; line-height: 1.65; text-align: justify;">
                I am a software engineer and computer science student passionate about designing efficient algorithmic systems, clean full-stack web applications, and structured database architectures. With a strong foundation in data structures, graph algorithms, and discrete optimization, I focus on turning complex computational challenges into practical, reliable software.
            </div>
            <div style="margin-top: 12px; font-size: 13.5px; color: #2D3748; line-height: 1.65; text-align: justify;">
                As the creator of <strong>DakiyaOS (Courier Planning System)</strong>, I built an integrated logistics optimization platform uniting divide-and-conquer multi-key sorting, exact 0/1 Knapsack Dynamic Programming, Dijkstra's shortest-path routing with binary min-heaps, and Nearest Neighbor + 2-Opt TSP tour refinement.
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")
    st.markdown("### Languages & Technologies")
    st.markdown("""
    <div style="background-color:#FFFFFF; border:1px solid #CBD5E1; border-radius:6px; padding:16px 20px; margin-bottom:18px;">
        <div style="font-size:11px; text-transform:uppercase; letter-spacing:0.05em; color:#64748B; font-weight:700; margin-bottom:8px;">
            Technical Stack
        </div>
        <span class="skill-badge-item">Python</span>
        <span class="skill-badge-item">Java</span>
        <span class="skill-badge-item">HTML</span>
        <span class="skill-badge-item">CSS</span>
        <span class="skill-badge-item">JAVASCRIPT</span>
        <span class="skill-badge-item">REACT AND EXPRESS JS</span>
        <span class="skill-badge-item">SQL</span>
        <span class="skill-badge-item">Plpg SQL</span>
        <span class="skill-badge-item">MONGO DB</span>
    </div>
    """, unsafe_allow_html=True)

    col_s1, col_s2 = st.columns(2)
    with col_s1:
        st.markdown("""
        <div class="skill-box">
            <h4 style="margin: 0 0 8px 0; color: #1B365D; font-family: 'Merriweather', serif; font-size: 15px;">
                Core Languages & Problem Solving
            </h4>
            <p style="font-size: 12.5px; color: #4A5568; margin: 0; line-height: 1.55;">
                <strong>Python & Java:</strong> Algorithmic design, dynamic programming, graph algorithms, object-oriented architecture, and full-stack tooling.
            </p>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("""
        <div class="skill-box">
            <h4 style="margin: 0 0 8px 0; color: #1B365D; font-family: 'Merriweather', serif; font-size: 15px;">
                Full-Stack Web Engineering
            </h4>
            <p style="font-size: 12.5px; color: #4A5568; margin: 0; line-height: 1.55;">
                <strong>HTML, CSS, JavaScript, React & Express JS:</strong> Responsive semantic UI components, RESTful API services, and interactive client-server web apps.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with col_s2:
        st.markdown("""
        <div class="skill-box">
            <h4 style="margin: 0 0 8px 0; color: #1B365D; font-family: 'Merriweather', serif; font-size: 15px;">
                Relational & NoSQL Databases
            </h4>
            <p style="font-size: 12.5px; color: #4A5568; margin: 0; line-height: 1.55;">
                <strong>SQL, Plpg SQL & MongoDB:</strong> Normalized schemas, ACID queries, PostgreSQL stored procedures & triggers, and document aggregation pipelines.
            </p>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("""
        <div class="skill-box">
            <h4 style="margin: 0 0 8px 0; color: #1B365D; font-family: 'Merriweather', serif; font-size: 15px;">
                Algorithmic Foundations
            </h4>
            <p style="font-size: 12.5px; color: #4A5568; margin: 0; line-height: 1.55;">
                Divide-and-conquer sorting, knapsack optimization, Dijkstra shortest-path graphs, and TSP local search heuristics.
            </p>
        </div>
        """, unsafe_allow_html=True)

    st.write("")
    st.markdown("### Professional Profiles")
    col_l1, col_l2, col_l3 = st.columns(3)

    with col_l1:
        st.markdown(f"""
        <div class="social-link-card">
            <div>
                <h4 style="margin: 0 0 6px 0; color: #0A66C2; font-family: 'Merriweather', Georgia, serif; font-size: 16px;">
                    LinkedIn Profile
                </h4>
                <a href="https://www.linkedin.com/in/vibhash-kumar-giri-8a7243381/" target="_blank">
                    <img src="{img_src}" class="social-photo-circle" alt="Vibhash Kumar Giri - LinkedIn" />
                </a>
                <div style="font-size: 14px; font-weight: 700; color: #1B365D; margin-bottom: 6px;">Vibhash Kumar Giri</div>
                <p style="font-size: 12px; color: #4A5568; margin: 0 0 12px 0; line-height: 1.45;">
                    Connect for engineering roles, collaborations, and technical discussions.
                </p>
            </div>
            <a href="https://www.linkedin.com/in/vibhash-kumar-giri-8a7243381/" target="_blank" class="social-btn">
                Open LinkedIn &rarr;
            </a>
        </div>
        """, unsafe_allow_html=True)

    with col_l2:
        st.markdown(f"""
        <div class="social-link-card">
            <div>
                <h4 style="margin: 0 0 6px 0; color: #24292E; font-family: 'Merriweather', Georgia, serif; font-size: 16px;">
                    GitHub Repositories
                </h4>
                <a href="https://github.com/VKG1487" target="_blank">
                    <img src="{img_src}" class="social-photo-circle" alt="Vibhash Kumar Giri - GitHub" />
                </a>
                <div style="font-size: 14px; font-weight: 700; color: #1B365D; margin-bottom: 6px;">@VKG1487</div>
                <p style="font-size: 12px; color: #4A5568; margin: 0 0 12px 0; line-height: 1.45;">
                    Browse DakiyaOS source code, algorithm modules, and full-stack repositories.
                </p>
            </div>
            <a href="https://github.com/VKG1487" target="_blank" class="social-btn">
                Open GitHub &rarr;
            </a>
        </div>
        """, unsafe_allow_html=True)

    with col_l3:
        st.markdown(f"""
        <div class="social-link-card">
            <div>
                <h4 style="margin: 0 0 6px 0; color: #B25E00; font-family: 'Merriweather', Georgia, serif; font-size: 16px;">
                    LeetCode Profile
                </h4>
                <a href="https://leetcode.com/VKG1487" target="_blank">
                    <img src="{img_src}" class="social-photo-circle" alt="Vibhash Kumar Giri - LeetCode" />
                </a>
                <div style="font-size: 14px; font-weight: 700; color: #1B365D; margin-bottom: 6px;">@VKG1487</div>
                <p style="font-size: 12px; color: #4A5568; margin: 0 0 12px 0; line-height: 1.45;">
                    View competitive programming solutions across algorithms and data structures.
                </p>
            </div>
            <a href="https://leetcode.com/VKG1487" target="_blank" class="social-btn">
                Open LeetCode &rarr;
            </a>
        </div>
        """, unsafe_allow_html=True)
