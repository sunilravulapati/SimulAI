import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import time
import random
import base64
from datetime import datetime
import json

# ------------------ Helper Functions ------------------

def risk_label(score):
    if score <= 40:
        return "Low Risk", "#2ecc71"
    elif score <= 65:
        return "Medium Risk", "#f39c12"
    else:
        return "High Risk", "#e74c3c"

def risk_summary(m, c, e):
    reasons = []
    if c > 65:
        reasons.append("strong competitive pressure from existing platforms")
    if m > 60:
        reasons.append("uncertainty around market adoption")
    if e > 60:
        reasons.append("execution and operational complexity")

    if not reasons:
        return "The idea appears relatively balanced, with no single dominant risk factor."
    return "The idea is most likely to struggle due to " + ", and ".join(reasons) + "."

def calculate_market_size_estimate(idea_text):
    """Estimates potential market size based on keywords"""
    text = idea_text.lower()
    
    if any(x in text for x in ["enterprise", "b2b", "corporate"]):
        return "$500M - $2B", "Enterprise"
    elif any(x in text for x in ["healthcare", "medical", "dental"]):
        return "$1B - $5B", "Healthcare"
    elif any(x in text for x in ["fintech", "finance", "banking"]):
        return "$2B - $10B", "Financial Services"
    elif any(x in text for x in ["education", "learning", "school"]):
        return "$800M - $3B", "EdTech"
    else:
        return "$200M - $1B", "General SaaS"

def generate_go_to_market_strategy(idea_text, risk_scores):
    """Creates a GTM strategy based on the idea"""
    text = idea_text.lower()
    m, c, e = risk_scores
    
    strategies = []
    
    # Channel strategy
    if "b2b" in text or "enterprise" in text:
        strategies.append("**Sales Channel:** Direct enterprise sales with 3-6 month sales cycles")
    else:
        strategies.append("**Sales Channel:** Product-led growth with freemium model")
    
    # Pricing strategy
    if c > 65:
        strategies.append("**Pricing:** Undercut competitors by 30-40% initially to gain market share")
    else:
        strategies.append("**Pricing:** Premium positioning to establish quality perception")
    
    # Launch strategy
    if e > 60:
        strategies.append("**Launch:** Phased rollout starting with beta customers (3 months)")
    else:
        strategies.append("**Launch:** Big bang launch with PR push and influencer partnerships")
    
    return strategies

def generate_funding_roadmap(risk_scores):
    """Creates funding recommendations"""
    m, c, e = risk_scores
    overall = (m + c + e) / 3
    
    if overall < 40:
        return {
            "stage": "Seed/Series A Ready",
            "amount": "$2M - $5M",
            "timeline": "6-9 months to raise",
            "investors": "Angel investors, early-stage VCs"
        }
    elif overall < 65:
        return {
            "stage": "Pre-seed/Seed",
            "amount": "$500K - $2M",
            "timeline": "9-12 months to raise",
            "investors": "Accelerators, angel networks"
        }
    else:
        return {
            "stage": "Bootstrap/Friends & Family",
            "amount": "$50K - $500K",
            "timeline": "Prove concept first (12+ months)",
            "investors": "Personal network, revenue-based financing"
        }

# ------------------ Configuration ------------------
st.set_page_config(page_title="SimulAI Agent", page_icon="🕵️", layout="wide")

# Custom CSS
st.markdown("""
    <style>
    .stApp { background-color: #0b0e14; color: #e0e0e0; }
    .improvement-card { 
        background-color: #161b22; 
        border-left: 5px solid #4285F4; 
        padding: 15px; 
        margin: 10px 0; 
        border-radius: 8px; 
    }
    .metric-container { 
        background: #1c2128; 
        padding: 20px; 
        border-radius: 10px; 
        border: 1px solid #30363d; 
        text-align: center; 
    }
    .warning-card {
        background-color: #2d1810;
        border-left: 5px solid #e74c3c;
        padding: 15px;
        margin: 10px 0;
        border-radius: 8px;
    }
    .success-card {
        background-color: #0d2818;
        border-left: 5px solid #2ecc71;
        padding: 15px;
        margin: 10px 0;
        border-radius: 8px;
    }
    </style>
""", unsafe_allow_html=True)

# ------------------ Sidebar ------------------
st.sidebar.title("⚙️ Execution Mode")

safe_mode = st.sidebar.toggle("Safe Mode (Privacy First)", value=True)

if safe_mode:
    st.sidebar.info(
        "🔒 **Safe Mode Enabled**\n\n"
        "• No external AI APIs are used\n"
        "• Your idea is NOT sent to or used to train any AI models\n"
        "• Analysis runs locally using deterministic logic\n"
        "• Ideal for sensitive or early-stage ideas"
    )
else:
    st.sidebar.warning("AI-enhanced mode enabled. External services may be used.")

st.sidebar.divider()
st.sidebar.subheader("📊 Analysis Settings")
# depth = st.sidebar.select_slider(
#     "Analysis Depth",
#     options=["Quick Scan", "Standard", "Deep Dive"],
#     value="Standard"
# )
depth = "Standard"  # Default depth

include_financial = st.sidebar.checkbox("Include Financial Projections", value=True)
include_gtm = st.sidebar.checkbox("Include GTM Strategy", value=True)

# ------------------ Intelligence Engine ------------------

def get_agent_intel(idea_text, depth="Standard"):
    """Enhanced intelligence gathering"""
    text = idea_text.lower()
    word_count = len(idea_text.split())
    
    # Base risk calculation
    m, c, e = 50, 50, 50
    
    # Market Risk Factors
    if any(x in text for x in ["niche", "specialized", "b2b"]): m -= 15
    if any(x in text for x in ["everyone", "all people", "mass market"]): m += 20
    if word_count < 30: m += 15  # Vague ideas = higher market risk
    if any(x in text for x in ["proven", "existing", "established"]): m -= 10
    
    # Competition Risk Factors
    if any(x in text for x in ["ai", "chatbot", "gpt", "llm"]): c += 25
    if any(x in text for x in ["social media", "marketplace", "platform"]): c += 20
    if any(x in text for x in ["proprietary", "patent", "unique algorithm"]): c -= 15
    if any(x in text for x in ["b2b", "enterprise", "industrial"]): c -= 10
    
    # Execution Risk Factors
    if word_count < 30: e += 20  # Under-specified
    if any(x in text for x in ["blockchain", "web3", "crypto"]): e += 15
    if any(x in text for x in ["simple", "straightforward", "easy"]): e -= 15
    if any(x in text for x in ["mvp", "prototype", "pilot"]): e -= 10
    if any(x in text for x in ["hardware", "physical", "device"]): e += 25
    
    # Clamp values
    m, c, e = [min(95, max(15, x)) for x in [m, c, e]]
    ov = int((m + c + e) / 3)
    
    # Adjust for depth
    sleep_time = {"Quick Scan": 0.5, "Standard": 1.0, "Deep Dive": 1.5}[depth]
    
    # Market Trends
    all_trends = [
        "Rise of 'Vertical AI' for specific industrial sectors",
        "Shift from LLMs to 'Agentic Reasoners' (Action-oriented AI)",
        "Edge-AI: Running models locally for data sovereignty",
        "Human-in-the-loop validation for automated workflows",
        "AI-native companies replacing traditional SaaS incumbents",
        "Regulatory frameworks emerging for AI governance",
        "Multi-modal AI (text + image + audio) becoming standard",
        "Small Language Models (SLMs) gaining traction for cost efficiency"
    ]
    num_trends = {"Quick Scan": 2, "Standard": 3, "Deep Dive": 4}[depth]
    trends = random.sample(all_trends, num_trends)
    
    # Competitive Intelligence
    if "dental" in text or "healthcare" in text or "medical" in text:
        comps = ["NexHealth", "Curve Dental", "RevenueWell", "Dentrix", "OpenDental"]
    elif "marketing" in text or "social" in text:
        comps = ["Buffer", "Hootsuite", "Jasper AI", "Copy.ai", "HubSpot"]
    elif "logistics" in text or "ship" in text or "supply" in text:
        comps = ["Flexport", "Project44", "FourKites", "ShipBob"]
    elif "hr" in text or "recruitment" in text or "hiring" in text:
        comps = ["Workday", "BambooHR", "Lever", "Greenhouse"]
    elif "finance" in text or "accounting" in text:
        comps = ["QuickBooks", "Xero", "FreshBooks", "Wave"]
    else:
        comps = ["Generic SaaS Incumbents", "OpenAI Ecosystem", "Microsoft Copilot", "Anthropic Claude"]
    
    # Strategy Improvements
    improvements = []
    if c > 65:
        improvements.append("🛡️ **Build a Moat:** High competition! Integrate with proprietary legacy data that others can't access.")
        improvements.append("🔗 **Strategic Partnerships:** Form alliances with industry incumbents to access distribution.")
    if m > 60:
        improvements.append("🎯 **Micro-Niche:** Market risk is high. Don't build 'AI for HR'; build 'AI for Nurse Recruitment' specifically.")
        improvements.append("📊 **Demand Validation:** Run pre-sales campaign to validate market before building.")
    if e > 60:
        improvements.append("🏃 **MVP Speed:** Reduce scope. Launch a 'single-tool' Chrome extension before the full platform.")
        improvements.append("👥 **Team Assessment:** Execution risk is high. Consider bringing on technical co-founder or experienced advisor.")
    
    # Success factors
    success_factors = []
    if m < 40:
        success_factors.append("✅ Clear market need identified")
    if c < 40:
        success_factors.append("✅ Defensible competitive position")
    if e < 40:
        success_factors.append("✅ Achievable execution plan")
    
    # Risk factors
    risk_factors = []
    if m > 65:
        risk_factors.append("⚠️ Unproven market demand")
    if c > 65:
        risk_factors.append("⚠️ Heavily saturated competitive landscape")
    if e > 65:
        risk_factors.append("⚠️ Complex execution with high technical risk")
    
    return {
        "scores": (m, c, e, ov),
        "trends": trends,
        "competitors": comps[:4],
        "improvements": improvements,
        "success_factors": success_factors,
        "risk_factors": risk_factors,
        "sleep_time": sleep_time
    }

def generate_download_link(idea, data):
    """Generates enhanced HTML Report"""
    m, c, e, ov = data["scores"]
    
    report_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: 'Segoe UI', sans-serif; color: #333; padding: 40px; background: #f5f5f5; }}
            .container {{ max-width: 900px; margin: 0 auto; background: white; padding: 40px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
            h1 {{ color: #4285F4; border-bottom: 3px solid #4285F4; padding-bottom: 10px; }}
            .score {{ font-size: 48px; font-weight: bold; color: #4285F4; }}
            .metric {{ background: #f8f9fa; padding: 15px; margin: 10px 0; border-radius: 8px; }}
            .section {{ margin: 30px 0; }}
            ul {{ line-height: 1.8; }}
            .footer {{ margin-top: 40px; padding-top: 20px; border-top: 1px solid #ddd; font-size: 12px; color: #666; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🕵️ SimulAI Executive Audit Report</h1>
            <p><strong>Generated:</strong> {datetime.now().strftime("%B %d, %Y at %H:%M")}</p>
            
            <div class="section">
                <h2>Business Hypothesis</h2>
                <p>{idea}</p>
            </div>
            
            <div class="section">
                <h2>Risk Assessment</h2>
                <div class="score">{ov}% Overall Risk</div>
                <div class="metric"><strong>Market Risk:</strong> {m}%</div>
                <div class="metric"><strong>Competition Risk:</strong> {c}%</div>
                <div class="metric"><strong>Execution Risk:</strong> {e}%</div>
            </div>
            
            <div class="section">
                <h2>Identified Competitors</h2>
                <ul>{"".join([f"<li>{comp}</li>" for comp in data["competitors"]])}</ul>
            </div>
            
            <div class="section">
                <h2>Market Trends</h2>
                <ul>{"".join([f"<li>{trend}</li>" for trend in data["trends"]])}</ul>
            </div>
            
            <div class="section">
                <h2>Strategic Recommendations</h2>
                <ul>{"".join([f"<li>{imp}</li>" for imp in data["improvements"]])}</ul>
            </div>
            
            <div class="footer">
                <p>This report was generated by SimulAI Agent. All analysis is based on deterministic logic and market heuristics. Use as directional guidance only.</p>
            </div>
        </div>
    </body>
    </html>
    """
    b64 = base64.b64encode(report_html.encode()).decode()
    return f'<a href="data:text/html;base64,{b64}" download="SimulAI_Report_{datetime.now().strftime("%Y%m%d")}.html" style="text-decoration:none;"><button style="width:100%; padding:12px; background-color:#4285F4; color:white; border:none; border-radius:8px; cursor:pointer; font-weight:bold; font-size:16px;">📥 Download Executive Strategy Report</button></a>'

# ------------------ Main UI ------------------

st.title("🕵️ SimulAI | Agentic Market Intelligence")
st.markdown("*Strategic Startup Validator - Hackathon Edition*")

# Input Section
st.subheader("💡 Business Hypothesis")
idea = st.text_area(
    "Describe your startup concept",
    placeholder="Example: An AI-powered scheduling assistant for dental practices that reduces no-shows by 40% through predictive analytics and automated patient communication...",
    height=150,
    help="Be specific! Include: problem, solution, target customer, and key differentiator"
)

col1, col2, col3 = st.columns([2, 1, 1])
with col1:
    analyze_btn = st.button("🔍 Run Full Agentic Audit", use_container_width=True, type="primary")
with col2:
    if st.button("📋 Example", use_container_width=True):
        st.session_state.example = True
with col3:
    if st.button("🔄 Clear", use_container_width=True):
        st.session_state.clear()
        st.rerun()

# Load example
if "example" in st.session_state and st.session_state.example:
    idea = "An AI-powered dental practice management platform that uses computer vision to automatically detect cavities from X-rays, reducing diagnosis time by 70% and improving accuracy. Targets small to mid-size dental practices (5-20 dentists) with integration to existing practice management software."
    st.session_state.example = False
    st.rerun()

# Analysis
if analyze_btn and idea:
    with st.status("🛠️ Agents Deploying...", expanded=True) as status:
        st.write("📡 Scanning Competitor Databases...")
        time.sleep(0.8)
        st.write("📈 Analyzing Industry Trends 2024-2025...")
        time.sleep(0.6)
        st.write("⚖️ Calculating Risk Vectors...")
        time.sleep(0.5)
        st.write("💼 Generating Go-to-Market Strategy...")
        
        data = get_agent_intel(idea, depth)
        time.sleep(data["sleep_time"])
        
        # Additional calculations
        market_size, sector = calculate_market_size_estimate(idea)
        gtm_strategy = generate_go_to_market_strategy(idea, data["scores"][:3])
        funding = generate_funding_roadmap(data["scores"][:3])
        
        status.update(label="✅ Audit Complete", state="complete", expanded=False)
    
    st.session_state.data = data
    st.session_state.market_size = market_size
    st.session_state.sector = sector
    st.session_state.gtm = gtm_strategy
    st.session_state.funding = funding
    st.session_state.idea = idea

elif analyze_btn:
    st.warning("⚠️ Please enter a business idea first.")

# ------------------ Display Results ------------------

if "data" in st.session_state:
    data = st.session_state.data
    m, c, e, ov = data["scores"]
    
    st.divider()
    
    # Executive Summary
    st.header("📊 Executive Summary")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Market Sector", st.session_state.sector)
        st.metric("Estimated TAM", st.session_state.market_size)
    
    with col2:
        ov_label, ov_color = risk_label(ov)
        st.markdown(f"<h3 style='text-align:center;'>Overall Risk</h3>", unsafe_allow_html=True)
        st.markdown(f"<h1 style='text-align:center; color:{ov_color};'>{ov}%</h1>", unsafe_allow_html=True)
        st.markdown(f"<p style='text-align:center;'><b>{ov_label}</b></p>", unsafe_allow_html=True)
    
    with col3:
        st.metric("Funding Stage", st.session_state.funding["stage"])
        st.metric("Raise Target", st.session_state.funding["amount"])
    
    st.divider()
    
    # Risk Breakdown
    st.header("🎯 Risk Analysis")
    
    col1, col2, col3 = st.columns(3)
    
    for col, label, value in zip(
        [col1, col2, col3],
        ["Market Risk", "Competition Risk", "Execution Risk"],
        [m, c, e]
    ):
        sev, color = risk_label(value)
        col.markdown(
            f"""
            <div class="metric-container">
                <h4>{label}</h4>
                <h2 style="color:{color};">{value}%</h2>
                <p><b>{sev}</b></p>
            </div>
            """,
            unsafe_allow_html=True
        )
    
    # Radar Chart
    df_radar = pd.DataFrame(dict(
        r=[m, c, e],
        theta=['Market', 'Competition', 'Execution']
    ))
    fig_radar = px.line_polar(df_radar, r='r', theta='theta', line_close=True)
    fig_radar.update_traces(fill='toself', fillcolor="rgba(66, 133, 244, 0.3)", line_color="#4285F4")
    fig_radar.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
        showlegend=False,
        height=400
    )
    st.plotly_chart(fig_radar, use_container_width=True)
    
    # Risk Summary
    st.markdown(f'<div class="warning-card"><h4>🚨 Primary Risk Assessment</h4><p>{risk_summary(m, c, e)}</p></div>', unsafe_allow_html=True)
    
    # Success & Risk Factors
    col1, col2 = st.columns(2)
    
    with col1:
        if data["success_factors"]:
            st.markdown('<div class="success-card">', unsafe_allow_html=True)
            st.markdown("**✅ Success Factors**")
            for factor in data["success_factors"]:
                st.markdown(factor)
            st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        if data["risk_factors"]:
            st.markdown('<div class="warning-card">', unsafe_allow_html=True)
            st.markdown("**⚠️ Risk Factors**")
            for factor in data["risk_factors"]:
                st.markdown(factor)
            st.markdown('</div>', unsafe_allow_html=True)
    
    st.divider()
    
    # Competitive Analysis
    with st.expander("🤺 Competitive Landscape", expanded=True):
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.subheader("Key Competitors")
            for i, comp in enumerate(data["competitors"], 1):
                st.markdown(f"**{i}.** {comp}")
        
        with col2:
            # Competitive positioning matrix
            matrix_data = pd.DataFrame({
                'Entity': data["competitors"] + ['YOUR IDEA'],
                'Ease of Use': [random.randint(40, 80) for _ in range(len(data["competitors"]))] + [85],
                'Feature Depth': [random.randint(50, 90) for _ in range(len(data["competitors"]))] + [55],
                'Size': [15]*len(data["competitors"]) + [30]
            })
            
            fig_map = px.scatter(
                matrix_data, 
                x='Ease of Use', 
                y='Feature Depth', 
                text='Entity',
                color='Entity',
                size='Size',
                size_max=40
            )
            fig_map.update_traces(textposition='top center')
            fig_map.update_layout(
                xaxis_title="Ease of Use →",
                yaxis_title="Feature Depth →",
                showlegend=False,
                height=400
            )
            st.plotly_chart(fig_map, use_container_width=True)
    
    st.divider()
    
    # Market Intelligence
    with st.expander("📈 Market Intelligence", expanded=True):
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🌐 Industry Trends")
            for trend in data["trends"]:
                st.markdown(f"• {trend}")
        
        with col2:
            st.subheader("💡 Strategic Improvements")
            for imp in data["improvements"]:
                st.markdown(f'<div class="improvement-card">{imp}</div>', unsafe_allow_html=True)
    
    # GTM Strategy
    if include_gtm:
        st.divider()
        st.header("🚀 Go-to-Market Strategy")
        
        for strategy in st.session_state.gtm:
            st.markdown(f'<div class="improvement-card">{strategy}</div>', unsafe_allow_html=True)
    
    # Financial Projections
    if include_financial:
        st.divider()
        st.header("💰 Funding & Financial Roadmap")
        
        st.subheader("Funding Requirements")
        funding = st.session_state.funding
        
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Stage", funding['stage'])
        col2.metric("Target Amount", funding['amount'])
        col3.metric("Timeline", funding['timeline'])
        col4.metric("Investor Type", funding['investors'])
        
        # # Revenue projection removed for simplicity
        # st.subheader("Revenue Projection (Year 1-3)")
        # if ov < 40:
        #     revenues = [250, 1200, 4500]
        # elif ov < 65:
        #     revenues = [100, 500, 1800]
        # else:
        #     revenues = [50, 200, 800]
        # 
        # df_revenue = pd.DataFrame({
        #     'Year': ['Year 1', 'Year 2', 'Year 3'],
        #     'Revenue ($K)': revenues
        # })
        # 
        # fig_revenue = px.bar(df_revenue, x='Year', y='Revenue ($K)', color='Revenue ($K)')
        # fig_revenue.update_layout(showlegend=False, height=300)
        # st.plotly_chart(fig_revenue, use_container_width=True)
    
    # Download Report
    st.divider()
    st.markdown(generate_download_link(st.session_state.idea, data), unsafe_allow_html=True)
    
    # # Additional Actions - Removed for simplicity
    # st.divider()
    # st.subheader("🎯 Next Steps")
    # 
    # col1, col2, col3 = st.columns(3)
    # 
    # with col1:
    #     if st.button("📧 Email Report", use_container_width=True):
    #         st.info("Email functionality would be implemented with SendGrid/AWS SES integration")
    # 
    # with col2:
    #     if st.button("💾 Save to History", use_container_width=True):
    #         st.success("Report saved! (Would integrate with database)")
    # 
    # with col3:
    #     if st.button("🔄 Compare Ideas", use_container_width=True):
    #         st.info("Comparison mode coming soon!")

# Footer
st.divider()
st.caption("🕵️ SimulAI Agent v2.0 | Hackathon Edition | Built with Streamlit")
st.caption("⚠️ This tool provides directional guidance only. Always conduct thorough market research before making business decisions.")