import streamlit as st
import pandas as pd
import time
import random

# =========================================================
# CONFIG
# =========================================================

st.set_page_config(
    page_title="NEXUS | Multi-Cloud CSPM",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# SESSION STATE
# =========================================================

if "page" not in st.session_state:
    st.session_state.page = "Dashboard"

if "selected_cloud" not in st.session_state:
    st.session_state.selected_cloud = None

if "selected_asset" not in st.session_state:
    st.session_state.selected_asset = None

if "selected_threat" not in st.session_state:
    st.session_state.selected_threat = None

if "selected_compliance" not in st.session_state:
    st.session_state.selected_compliance = None


# =========================================================
# DATA
# =========================================================

clouds = {
    "AWS": {
        "assets": 1284,
        "score": 95.1,
        "threats": 6,
        "critical": 2,
        "status": "SECURE"
    },
    "AZURE": {
        "assets": 936,
        "score": 92.7,
        "threats": 8,
        "critical": 3,
        "status": "MONITOR"
    },
    "GCP": {
        "assets": 742,
        "score": 96.8,
        "threats": 4,
        "critical": 1,
        "status": "SECURE"
    }
}

assets = [
    {
        "id": "AWS-VM-001",
        "cloud": "AWS",
        "type": "Virtual Machine",
        "region": "us-east-1",
        "risk": "LOW",
        "score": 94
    },
    {
        "id": "AWS-S3-021",
        "cloud": "AWS",
        "type": "Storage",
        "region": "us-east-1",
        "risk": "HIGH",
        "score": 68
    },
    {
        "id": "AZ-VM-104",
        "cloud": "AZURE",
        "type": "Virtual Machine",
        "region": "eastus",
        "risk": "MEDIUM",
        "score": 81
    },
    {
        "id": "AZ-DB-032",
        "cloud": "AZURE",
        "type": "Database",
        "region": "eastus",
        "risk": "LOW",
        "score": 91
    },
    {
        "id": "GCP-BKT-087",
        "cloud": "GCP",
        "type": "Storage",
        "region": "us-central1",
        "risk": "HIGH",
        "score": 62
    },
    {
        "id": "GCP-VM-055",
        "cloud": "GCP",
        "type": "Compute",
        "region": "us-central1",
        "risk": "LOW",
        "score": 96
    }
]

threats = [
    {
        "id": "THR-001",
        "name": "Public Storage",
        "cloud": "AWS",
        "severity": "CRITICAL",
        "risk": 92,
        "status": "ACTIVE"
    },
    {
        "id": "THR-002",
        "name": "Suspicious Login",
        "cloud": "AZURE",
        "severity": "HIGH",
        "risk": 84,
        "status": "ACTIVE"
    },
    {
        "id": "THR-003",
        "name": "Port Exposure",
        "cloud": "GCP",
        "severity": "HIGH",
        "risk": 79,
        "status": "ACTIVE"
    },
    {
        "id": "THR-004",
        "name": "Weak IAM Policy",
        "cloud": "AZURE",
        "severity": "MEDIUM",
        "risk": 64,
        "status": "MONITORING"
    }
]

compliance = [
    {
        "name": "ISO 27001",
        "score": 98,
        "status": "PASS"
    },
    {
        "name": "NIST CSF",
        "score": 97,
        "status": "PASS"
    },
    {
        "name": "CIS",
        "score": 94,
        "status": "PASS"
    },
    {
        "name": "SOC 2",
        "score": 95,
        "status": "PASS"
    },
    {
        "name": "PCI DSS",
        "score": 91,
        "status": "REVIEW"
    }
]


# =========================================================
# CSS ONLY
# No HTML DIV cards are used anywhere below.
# =========================================================

st.markdown("""
<style>

@import url(
'https://fonts.googleapis.com/css2?family=Orbitron:wght@500;600;700&family=Inter:wght@400;500;600&display=swap'
);

html, body, [class*="css"] {
    font-family: Inter, sans-serif;
}

.stApp {
    background:
        radial-gradient(
            circle at 10% 10%,
            rgba(0,255,255,0.08),
            transparent 25%
        ),
        radial-gradient(
            circle at 90% 80%,
            rgba(0,100,255,0.08),
            transparent 30%
        ),
        #02070d;
    color: #eafaff;
}

/* HEADINGS */

h1, h2, h3 {
    font-family: Orbitron, sans-serif !important;
    letter-spacing: 1px;
}

h1 {
    font-size: 32px !important;
}

/* SIDEBAR */

section[data-testid="stSidebar"] {
    background: #03090f;
    border-right: 1px solid rgba(0,255,255,0.18);
}

/* BUTTONS */

.stButton > button {
    background: rgba(0,255,255,0.035) !important;
    color: #00ffff !important;
    border: 1px solid rgba(0,255,255,0.20) !important;
    border-radius: 9px !important;
    min-height: 42px;
}

.stButton > button:hover {
    background: rgba(0,255,255,0.10) !important;
    border-color: #00ffff !important;
    box-shadow: 0 0 18px rgba(0,255,255,0.15);
}

/* METRICS */

div[data-testid="stMetric"] {
    background:
        linear-gradient(
            145deg,
            rgba(10,28,40,0.95),
            rgba(3,10,17,0.95)
        );
    border: 1px solid rgba(0,255,255,0.16);
    border-radius: 14px;
    padding: 16px;
}

div[data-testid="stMetricValue"] {
    font-family: Orbitron, sans-serif !important;
    color: white !important;
}

/* DATAFRAME */

div[data-testid="stDataFrame"] {
    border: 1px solid rgba(0,255,255,0.15);
    border-radius: 12px;
}

/* INPUT */

.stTextInput input {
    background: #07121b !important;
    color: white !important;
    border: 1px solid rgba(0,255,255,0.20) !important;
    border-radius: 8px !important;
}

/* PROGRESS */

.stProgress > div > div > div > div {
    background-color: #00ffff;
}

/* EXPANDER */

.streamlit-expanderHeader {
    background: rgba(0,255,255,0.03);
    border: 1px solid rgba(0,255,255,0.15);
    border-radius: 10px;
}

/* CAPTION */

.stCaption {
    color: #607d8b !important;
}

/* SIDEBAR BUTTON */

section[data-testid="stSidebar"] .stButton > button {
    text-align: left !important;
    background: rgba(0,255,255,0.025) !important;
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:

    st.markdown(
        "# NEXUS"
    )

    st.caption(
        "MULTI-CLOUD DEFENSE"
    )

    st.divider()

    st.caption("COMMAND")

    if st.button(
        "⌂  DASHBOARD",
        use_container_width=True
    ):
        st.session_state.page = "Dashboard"
        st.session_state.selected_cloud = None
        st.session_state.selected_asset = None
        st.session_state.selected_threat = None
        st.session_state.selected_compliance = None
        st.rerun()

    st.divider()

    st.caption("SECURITY MODULES")

    if st.button(
        "◈  ASSET DISCOVERY",
        use_container_width=True
    ):
        st.session_state.page = "Assets"
        st.session_state.selected_asset = None
        st.rerun()

    if st.button(
        "⚡  THREAT DETECTION",
        use_container_width=True
    ):
        st.session_state.page = "Threats"
        st.session_state.selected_threat = None
        st.rerun()

    if st.button(
        "🛡️  RESPONSE & COMPLIANCE",
        use_container_width=True
    ):
        st.session_state.page = "Response"
        st.session_state.selected_compliance = None
        st.rerun()

    st.divider()

    st.success("● SYSTEM ONLINE")

    st.caption("AI  •  ML  •  CSPM")


# =========================================================
# DASHBOARD
# =========================================================

if st.session_state.page == "Dashboard":

    st.title("NEXUS // COMMAND")

    st.caption(
        "AI-POWERED MULTI-CLOUD SECURITY"
    )

    st.divider()

    # KPI ROW

    c1, c2, c3, c4, c5 = st.columns(5)

    with c1:
        st.metric(
            "POSTURE",
            "94.7%",
            "+5.8%"
        )

    with c2:
        st.metric(
            "ASSETS",
            "2,962",
            "+12.4%"
        )

    with c3:
        st.metric(
            "THREATS",
            "18",
            "-23.5%"
        )

    with c4:
        st.metric(
            "CRITICAL",
            "04",
            "-11.2%"
        )

    with c5:
        st.metric(
            "AI",
            "97.4%",
            "+3.1%"
        )

    st.divider()

    # CLOUD GRID

    st.subheader("CLOUD GRID")

    c1, c2, c3 = st.columns(3)

    for col, name in zip(
        [c1, c2, c3],
        ["AWS", "AZURE", "GCP"]
    ):

        data = clouds[name]

        with col:

            st.metric(
                name,
                f"{data['assets']:,} ASSETS",
                f"{data['score']}% POSTURE"
            )

            if st.button(
                f"VIEW {name}",
                key=f"view_{name}",
                use_container_width=True
            ):
                st.session_state.selected_cloud = name
                st.rerun()

    # CLOUD INFORMATION

    if st.session_state.selected_cloud:

        name = st.session_state.selected_cloud
        data = clouds[name]

        st.divider()

        st.subheader(
            f"{name} // SECURITY STATUS"
        )

        a, b, c, d = st.columns(4)

        a.metric(
            "ASSETS",
            f"{data['assets']:,}"
        )

        b.metric(
            "POSTURE",
            f"{data['score']}%"
        )

        c.metric(
            "THREATS",
            data["threats"]
        )

        d.metric(
            "CRITICAL",
            data["critical"]
        )

        st.markdown("#### CONTROL HEALTH")

        controls = {
            "Identity": random.randint(92, 99),
            "Network": random.randint(88, 98),
            "Storage": random.randint(90, 99),
            "Compute": random.randint(91, 99)
        }

        for control, value in controls.items():

            st.progress(
                value / 100,
                text=f"{control}  |  {value}%"
            )

        if st.button(
            "× CLOSE CLOUD",
            key="close_cloud"
        ):
            st.session_state.selected_cloud = None
            st.rerun()

    st.divider()

    # ENGINES

    st.subheader("SECURITY ENGINES")

    e1, e2, e3, e4 = st.columns(4)

    with e1:
        st.metric(
            "AI ENGINE",
            "97.4%",
            "ACTIVE"
        )

    with e2:
        st.metric(
            "ML ENGINE",
            "96.8%",
            "ACTIVE"
        )

    with e3:
        st.metric(
            "CSPM",
            "ONLINE",
            "ACTIVE"
        )

    with e4:
        st.metric(
            "REAL-TIME",
            "ONLINE",
            "ACTIVE"
        )


# =========================================================
# MODULE 1
# =========================================================

elif st.session_state.page == "Assets":

    st.title("◈ ASSET DISCOVERY")

    st.caption(
        "MULTI-CLOUD ASSET INVENTORY"
    )

    st.divider()

    search = st.text_input(
        "SEARCH ASSETS",
        placeholder="Asset ID / Cloud / Type / Region"
    )

    filtered = assets

    if search:

        filtered = [
            a for a in assets
            if search.lower() in str(a).lower()
        ]

    st.subheader(
        f"ASSET INVENTORY  |  {len(filtered)}"
    )

    df = pd.DataFrame(
        filtered
    )

    df.columns = [
        "Asset ID",
        "Cloud",
        "Type",
        "Region",
        "Risk",
        "Score"
    ]

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    st.subheader("SELECT ASSET")

    cols = st.columns(3)

    for index, asset in enumerate(filtered):

        with cols[index % 3]:

            if st.button(
                f"◈ {asset['id']}",
                key=f"asset_{asset['id']}",
                use_container_width=True
            ):

                st.session_state.selected_asset = asset["id"]
                st.rerun()

    # ASSET DETAILS

    if st.session_state.selected_asset:

        selected = None

        for asset in assets:

            if asset["id"] == st.session_state.selected_asset:
                selected = asset

        if selected:

            st.divider()

            st.subheader(
                f"ASSET // {selected['id']}"
            )

            a, b, c, d, e = st.columns(5)

            a.metric(
                "CLOUD",
                selected["cloud"]
            )

            b.metric(
                "TYPE",
                selected["type"]
            )

            c.metric(
                "REGION",
                selected["region"]
            )

            d.metric(
                "RISK",
                selected["risk"]
            )

            e.metric(
                "SCORE",
                f"{selected['score']}%"
            )

            st.markdown("#### SECURITY CHECK")

            st.success(
                "✓ Identity controls"
            )

            st.success(
                "✓ Encryption"
            )

            if selected["risk"] == "HIGH":

                st.warning(
                    "⚠ Configuration review required"
                )

            else:

                st.success(
                    "✓ Configuration secure"
                )

            if st.button(
                "× CLOSE ASSET"
            ):

                st.session_state.selected_asset = None
                st.rerun()

    st.divider()

    if st.button(
        "▶ RUN ASSET DISCOVERY",
        use_container_width=True
    ):

        progress = st.progress(0)

        for i in range(101):

            time.sleep(0.005)
            progress.progress(i)

        st.success(
            "Asset discovery completed."
        )


# =========================================================
# MODULE 2
# =========================================================

elif st.session_state.page == "Threats":

    st.title("⚡ THREAT DETECTION")

    st.caption(
        "AI // ML // REAL-TIME RISK ANALYSIS"
    )

    st.divider()

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.metric(
            "AI CONFIDENCE",
            "97.4%"
        )

    with c2:
        st.metric(
            "ML ACCURACY",
            "96.8%"
        )

    with c3:
        st.metric(
            "ACTIVE",
            "18"
        )

    with c4:
        st.metric(
            "CRITICAL",
            "04"
        )

    st.divider()

    st.subheader("THREAT MATRIX")

    df = pd.DataFrame(threats)

    df.columns = [
        "ID",
        "Threat",
        "Cloud",
        "Severity",
        "Risk",
        "Status"
    ]

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("SELECT THREAT")

    cols = st.columns(2)

    for index, threat in enumerate(threats):

        with cols[index % 2]:

            if st.button(
                f"⚡ {threat['name']}  |  {threat['severity']}",
                key=f"threat_{threat['id']}",
                use_container_width=True
            ):

                st.session_state.selected_threat = threat["id"]
                st.rerun()

    # THREAT DETAIL

    if st.session_state.selected_threat:

        selected = None

        for threat in threats:

            if threat["id"] == st.session_state.selected_threat:
                selected = threat

        if selected:

            st.divider()

            st.subheader(
                f"THREAT // {selected['name']}"
            )

            a, b, c, d, e = st.columns(5)

            a.metric(
                "ID",
                selected["id"]
            )

            b.metric(
                "CLOUD",
                selected["cloud"]
            )

            c.metric(
                "SEVERITY",
                selected["severity"]
            )

            d.metric(
                "RISK",
                f"{selected['risk']}%"
            )

            e.metric(
                "STATUS",
                selected["status"]
            )

            confidence = random.randint(94, 99)

            st.markdown("#### AI ANALYSIS")

            st.progress(
                confidence / 100,
                text=f"AI Confidence  |  {confidence}%"
            )

            st.progress(
                selected["risk"] / 100,
                text=f"Risk  |  {selected['risk']}%"
            )

            if selected["severity"] == "CRITICAL":

                st.error(
                    "Immediate remediation recommended."
                )

            elif selected["severity"] == "HIGH":

                st.warning(
                    "Priority investigation required."
                )

            else:

                st.info(
                    "Continue monitoring."
                )

            if st.button(
                "× CLOSE THREAT"
            ):

                st.session_state.selected_threat = None
                st.rerun()

    st.divider()

    if st.button(
        "⚡ RUN AI THREAT ANALYSIS",
        use_container_width=True
    ):

        progress = st.progress(0)

        for i in range(101):

            time.sleep(0.005)
            progress.progress(i)

        st.success(
            "AI threat analysis completed."
        )


# =========================================================
# MODULE 3
# =========================================================

elif st.session_state.page == "Response":

    st.title("🛡️ RESPONSE & COMPLIANCE")

    st.caption(
        "REMEDIATION // POLICY // COMPLIANCE"
    )

    st.divider()

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.metric(
            "REMEDIATED",
            "73"
        )

    with c2:
        st.metric(
            "COMPLIANCE",
            "96.2%"
        )

    with c3:
        st.metric(
            "POLICY",
            "98%"
        )

    with c4:
        st.metric(
            "VIOLATIONS",
            "12"
        )

    st.divider()

    st.subheader("COMPLIANCE")

    df = pd.DataFrame(compliance)

    df.columns = [
        "Framework",
        "Score",
        "Status"
    ]

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("SELECT FRAMEWORK")

    cols = st.columns(3)

    for index, item in enumerate(compliance):

        with cols[index % 3]:

            if st.button(
                f"🛡️ {item['name']}",
                key=f"compliance_{item['name']}",
                use_container_width=True
            ):

                st.session_state.selected_compliance = item["name"]
                st.rerun()

    # COMPLIANCE DETAIL

    if st.session_state.selected_compliance:

        selected = None

        for item in compliance:

            if item["name"] == st.session_state.selected_compliance:
                selected = item

        if selected:

            st.divider()

            st.subheader(
                f"COMPLIANCE // {selected['name']}"
            )

            a, b = st.columns(2)

            with a:

                st.metric(
                    "SCORE",
                    f"{selected['score']}%"
                )

            with b:

                st.metric(
                    "STATUS",
                    selected["status"]
                )

            st.progress(
                selected["score"] / 100,
                text=f"Compliance  |  {selected['score']}%"
            )

            if selected["status"] == "PASS":

                st.success(
                    "✓ Required controls satisfied."
                )

            else:

                st.warning(
                    "⚠ Control review required."
                )

            if st.button(
                "× CLOSE FRAMEWORK"
            ):

                st.session_state.selected_compliance = None
                st.rerun()

    st.divider()

    st.subheader("AUTOMATED RESPONSE")

    if st.button(
        "🛡️ EXECUTE AUTO-REMEDIATION",
        use_container_width=True
    ):

        progress = st.progress(0)

        for i in range(101):

            time.sleep(0.005)
            progress.progress(i)

        st.success(
            "Selected security issues remediated."
        )


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.caption(
    "NEXUS  //  AI • ML • CSPM • MULTI-CLOUD SECURITY"
)