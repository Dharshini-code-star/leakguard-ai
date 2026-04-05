# ============================================================
# main.py — LeakGuard AI v3.0 (Production Grade)
# Enhanced with: Real-Time Monitoring, Live Alerts, Export,
# Performance Metrics, Session Persistence, Advanced UX
# ============================================================

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import time
from io import BytesIO
import base64

# ─────────────────────────────────────────────
# SECTION 0: SESSION STATE & INITIALIZATION
# ─────────────────────────────────────────────

if 'theme' not in st.session_state:
    st.session_state.theme = 'dark'
if 'notifications' not in st.session_state:
    st.session_state.notifications = []
if 'blocked_merchants' not in st.session_state:
    st.session_state.blocked_merchants = []
if 'analysis_timestamp' not in st.session_state:
    st.session_state.analysis_timestamp = None

# ─────────────────────────────────────────────
# SECTION 1: ADVANCED PAGE CONFIG & STYLES
# ─────────────────────────────────────────────

st.set_page_config(
    page_title="LeakGuard AI",
    layout="wide",
    page_icon="🛡️",
    initial_sidebar_state="expanded"
)

# Enhanced CSS with real-time animations
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Space+Grotesk:wght@500;700&display=swap');

    * {
        font-family: 'Inter', sans-serif;
    }

    /* Background */
    .stApp {
        background: linear-gradient(135deg, #020617, #0f172a, #1e293b);
        background-attachment: fixed;
        background-image: radial-gradient(circle at 20% 20%, rgba(99,102,241,0.15), transparent 40%);
        color: #e8e8f0;
    }

    /* Header Banner */
    .header-banner {
        background: linear-gradient(90deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
        border: 1px solid rgba(99, 102, 241, 0.3);
        border-radius: 16px;
        padding: 28px 36px;
        margin-bottom: 24px;
        box-shadow: 0 8px 32px rgba(99, 102, 241, 0.15), 0 0 40px rgba(99, 102, 241, 0.2);
        transition: all 0.3s ease;
    }
    .header-banner:hover {
        transform: scale(1.01);
        box-shadow: 0 0 60px rgba(99, 102, 241, 0.3);
    }
    .header-banner h1 {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 2.4rem;
        font-weight: 700;
        color: #ffffff;
        margin: 0;
        letter-spacing: -0.5px;
    }

    /* Metric Cards */
    .metric-card {
        background: rgba(255,255,255,0.05);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 14px;
        padding: 20px 24px;
        text-align: center;
        backdrop-filter: blur(12px);
        transition: all 0.3s ease;
    }
    .metric-card:hover {
        transform: translateY(-6px) scale(1.03);
        box-shadow: 0 10px 30px rgba(99, 102, 241, 0.25);
    }
    .metric-card .value {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 2rem;
        font-weight: 700;
        color: #ffffff;
    }

    /* Live Ticker */
    .live-ticker {
        background: rgba(239, 68, 68, 0.08);
        border-left: 4px solid #ef4444;
        border-radius: 8px;
        padding: 12px 16px;
        margin: 4px 0;
        animation: slideIn 0.5s ease-out;
    }
    @keyframes slideIn {
        from { transform: translateX(-20px); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }

    /* Animated Risk Gauge */
    @keyframes pulseGlow {
        0%, 100% { box-shadow: 0 0 20px rgba(99,102,241,0.4); }
        50% { box-shadow: 0 0 40px rgba(99,102,241,0.7); }
    }
    .risk-gauge {
        animation: pulseGlow 2s ease-in-out infinite;
    }

    /* Section Headers */
    .section-header {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 1.1rem;
        font-weight: 600;
        color: #c7d2fe;
        border-left: 3px solid #6366f1;
        padding-left: 12px;
        margin: 24px 0 16px 0;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        text-shadow: 0 0 10px rgba(99, 102, 241, 0.4);
    }

    /* Insight Cards */
    .insight-card {
        background: rgba(99, 102, 241, 0.07);
        border: 1px solid rgba(99, 102, 241, 0.25);
        border-left: 4px solid #6366f1;
        border-radius: 10px;
        padding: 16px 20px;
        margin: 10px 0;
        font-size: 0.9rem;
        color: #e2e8f0;
        line-height: 1.6;
        transition: all 0.3s ease;
    }
    .insight-card:hover {
        transform: translateX(4px);
        box-shadow: 0 4px 12px rgba(99,102,241,0.2);
    }
    .insight-card.danger {
        background: rgba(239, 68, 68, 0.07);
        border-color: rgba(239, 68, 68, 0.25);
        border-left-color: #ef4444;
    }
    .insight-card.warning {
        background: rgba(245, 158, 11, 0.07);
        border-color: rgba(245, 158, 11, 0.25);
        border-left-color: #f59e0b;
    }
    .insight-card.success {
        background: rgba(16, 185, 129, 0.07);
        border-color: rgba(16, 185, 129, 0.25);
        border-left-color: #10b981;
    }

    /* Status Badge */
    .status-badge {
        display: inline-block;
        padding: 6px 14px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 0.5px;
    }
    .status-live {
        background: rgba(16, 185, 129, 0.2);
        color: #34d399;
        border: 1px solid rgba(16, 185, 129, 0.4);
        animation: blink 1.5s infinite;
    }
    @keyframes blink {
        0%, 49%, 100% { opacity: 1; }
        50%, 99% { opacity: 0.6; }
    }

    /* Button Styles */
    .stButton > button {
        background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
        color: white !important;
        border-radius: 10px !important;
        border: none !important;
        padding: 10px 20px !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
    }
    .stButton > button:hover {
        transform: scale(1.05) !important;
        box-shadow: 0 0 20px rgba(99, 102, 241, 0.6) !important;
    }

    /* Hide Streamlit elements */
    #MainMenu, footer, header { visibility: hidden; }
    .block-container { padding-top: 1rem; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# SECTION 2: UTILITY FUNCTIONS
# ─────────────────────────────────────────────

def add_notification(title: str, message: str, notification_type: str = "info"):
    """Add a notification to the queue"""
    st.session_state.notifications.append({
        'title': title,
        'message': message,
        'type': notification_type,
        'timestamp': datetime.now()
    })

def display_notifications():
    """Display stacked notifications"""
    if st.session_state.notifications:
        notification_container = st.container()
        with notification_container:
            for notif in st.session_state.notifications[-3:]:  # Show last 3
                icon = {'danger': '🚨', 'warning': '⚠️', 'success': '✅', 'info': 'ℹ️'}.get(notif['type'], 'ℹ️')
                color = {'danger': '#ef4444', 'warning': '#f59e0b', 'success': '#10b981', 'info': '#6366f1'}.get(notif['type'], '#6366f1')
                
                st.markdown(f"""
                <div style="background: rgba({color.replace('#','')}, 0.1); border-left: 4px solid {color};
                            border-radius: 8px; padding: 12px 16px; margin: 4px 0;
                            animation: slideIn 0.5s ease-out;">
                    <span style="color: {color}; font-weight: 700;">{icon} {notif['title']}</span><br>
                    <span style="color: #cbd5e1; font-size: 0.85rem;">{notif['message']}</span>
                </div>
                """, unsafe_allow_html=True)

def generate_pdf_report(df, risk_data, recurring_df, recommendations):
    """Generate downloadable PDF report"""
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib.units import inch
    from reportlab.lib import colors
    
    try:
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        story = []
        styles = getSampleStyleSheet()
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#6366f1'),
            spaceAfter=30,
        )
        story.append(Paragraph("🛡️ LeakGuard AI — Financial Report", title_style))
        story.append(Spacer(1, 0.3*inch))
        
        # Risk Summary
        story.append(Paragraph(f"Risk Score: {risk_data['score']}/100 ({risk_data['level']})", styles['Heading2']))
        story.append(Spacer(1, 0.2*inch))
        
        # Recurring Subscriptions Table
        if not recurring_df.empty:
            story.append(Paragraph("Detected Recurring Subscriptions", styles['Heading3']))
            table_data = [['Merchant', 'Amount', 'Frequency', 'Annual Cost']]
            for _, row in recurring_df.iterrows():
                annual = (30 / row['frequency_days']) * row['amount'] * 12
                table_data.append([
                    row['merchant'],
                    f"₹{row['amount']:.0f}",
                    row['frequency'],
                    f"₹{annual:.0f}"
                ])
            table = Table(table_data)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#6366f1')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(table)
            story.append(Spacer(1, 0.3*inch))
        
        doc.build(story)
        buffer.seek(0)
        return buffer
    except Exception as e:
        st.error(f"❌ PDF generation failed: {str(e)}")
        return None

def download_button(buffer, filename: str, label: str):
    """Create download button"""
    b64 = base64.b64encode(buffer.read()).decode()
    return f'<a href="data:application/octet-stream;base64,{b64}" download="{filename}" style="background: linear-gradient(135deg, #6366f1, #8b5cf6); color: white; padding: 10px 20px; border-radius: 8px; text-decoration: none; font-weight: 600;">{label}</a>'

# ─────────────────────────────────────────────
# SECTION 3: CORE AI FUNCTIONS (UNCHANGED)
# ─────────────────────────────────────────────

def detect_recurring_patterns(df):
    """Intelligent Recurring Pattern Detection"""
    df['amount_rounded'] = df['amount'].round(0)
    recurring = []
    for merchant in df['merchant'].unique():
        merchant_data = df[df['merchant'] == merchant]
        for amount in merchant_data['amount_rounded'].unique():
            similar = merchant_data[
                (merchant_data['amount'] >= amount * 0.9) &
                (merchant_data['amount'] <= amount * 1.1)
            ]
            if len(similar) >= 3:
                dates = pd.to_datetime(similar['date']).sort_values()
                intervals = dates.diff().dt.days.dropna()
                if len(intervals) > 0:
                    avg_interval = intervals.mean()
                    std_interval = intervals.std()
                    if std_interval < 7:
                        frequency = classify_frequency(avg_interval)
                        recurring.append({
                            'merchant': merchant,
                            'amount': round(amount, 2),
                            'frequency': frequency,
                            'frequency_days': int(avg_interval),
                            'occurrences': len(similar),
                            'total_spent': round(similar['amount'].sum(), 2),
                            'confidence': min(100, 70 + (len(similar) * 5))
                        })
    return pd.DataFrame(recurring)

def classify_frequency(days):
    if days <= 1:    return "Daily"
    elif 6 <= days <= 8:  return "Weekly"
    elif 28 <= days <= 32: return "Monthly"
    elif 88 <= days <= 92: return "Quarterly"
    else: return f"Every {int(days)} days"

def detect_micro_anomalies(df):
    """Micro-Transaction Anomaly Detection"""
    micro = df[(df['amount'] >= 1) & (df['amount'] <= 100)].copy()
    merchant_freq = micro['merchant'].value_counts()
    anomalies = []
    for idx, row in micro.iterrows():
        merchant = row['merchant']
        amount   = row['amount']
        if merchant_freq[merchant] == 1:
            risk_score = 75
            reason = "First-time merchant with micro-charge"
        elif amount in [1, 2, 5, 10]:
            risk_score = 70
            reason = "Testing fraud pattern"
        else:
            risk_score = 30
            reason = "Normal micro-transaction"
        anomalies.append({
            'date':           row['date'],
            'merchant':       merchant,
            'amount':         amount,
            'risk_score':     risk_score,
            'classification': 'SUSPICIOUS' if risk_score > 60 else 'SAFE',
            'reason':         reason
        })
    return pd.DataFrame(anomalies)

def calculate_risk_score(df, recurring_df, anomalies_df):
    """AI Risk Scoring Engine"""
    recurring_score  = min(40, len(recurring_df) * 5)
    monthly_leak     = recurring_df['amount'].sum() if not recurring_df.empty else 0
    leak_score       = min(30, monthly_leak / 50)
    suspicious_count = len(anomalies_df[anomalies_df['classification'] == 'SUSPICIOUS'])
    anomaly_score    = min(30, suspicious_count * 10)
    total_risk       = recurring_score + leak_score + anomaly_score

    if total_risk >= 70:   level = "CRITICAL"
    elif total_risk >= 50: level = "HIGH"
    elif total_risk >= 30: level = "MEDIUM"
    else:                  level = "LOW"

    return {
        'score': round(total_risk, 1),
        'level': level,
        'breakdown': {
            'recurring': recurring_score,
            'leak':      leak_score,
            'anomaly':   anomaly_score
        }
    }

def predict_future_loss(recurring_df):
    """Predictive Loss Forecasting"""
    predictions = {}
    for months in [3, 6, 12]:
        total = 0
        for _, row in recurring_df.iterrows():
            total += ((months * 30) / row['frequency_days']) * row['amount']
        predictions[f'{months}_months'] = {
            'total_loss':  round(total, 2),
            'monthly_avg': round(total / months, 2)
        }
    return predictions

def generate_recommendations(recurring_df, anomalies_df):
    """Smart Recommendation Engine"""
    recommendations = []
    if not recurring_df.empty:
        recurring_df = recurring_df.copy()
        recurring_df['monthly_impact'] = recurring_df.apply(
            lambda x: (30 / x['frequency_days']) * x['amount'], axis=1
        )
        for _, row in recurring_df.sort_values('monthly_impact', ascending=False).iterrows():
            mc = row['monthly_impact']
            action   = "CANCEL IMMEDIATELY" if mc > 100 else ("REVIEW & EVALUATE" if mc > 50 else "MONITOR")
            priority = "HIGH"               if mc > 100 else ("MEDIUM"            if mc > 50 else "LOW")
            recommendations.append({
                'merchant':      row['merchant'],
                'monthly_cost':  round(mc, 2),
                'action':        action,
                'priority':      priority,
                'annual_saving': round(mc * 12, 2)
            })
    return pd.DataFrame(recommendations)

def generate_explanations(risk_data, recurring_df, anomalies_df):
    """Explainable AI"""
    explanations = []
    bd = risk_data['breakdown']

    if bd['recurring'] > 0:
        explanations.append({
            'icon':  '🔁',
            'title': 'Recurring Charge Pattern',
            'text':  f"<b>{len(recurring_df)} recurring subscriptions</b> detected contributing <b>{bd['recurring']:.1f} pts</b>.",
            'type':  'warning' if bd['recurring'] > 20 else 'info'
        })

    if bd['leak'] > 0:
        monthly_leak = recurring_df['amount'].sum() if not recurring_df.empty else 0
        explanations.append({
            'icon':  '💸',
            'title': 'High Monthly Leak Volume',
            'text':  f"Subscriptions drain <b>₹{monthly_leak:.0f}/month</b>, contributing <b>{bd['leak']:.1f} pts</b>.",
            'type':  'danger' if bd['leak'] > 20 else 'warning'
        })

    suspicious = anomalies_df[anomalies_df['classification'] == 'SUSPICIOUS'] if not anomalies_df.empty else pd.DataFrame()
    if len(suspicious) > 0:
        explanations.append({
            'icon':  '🚨',
            'title': 'Suspicious Micro-Transactions',
            'text':  f"<b>{len(suspicious)} micro-charges</b> matched known fraud patterns.",
            'type':  'danger'
        })

    if not explanations:
        explanations.append({
            'icon':  '✅',
            'title': 'Clean Financial Profile',
            'text':  "No significant risk factors detected.",
            'type':  'success'
        })

    return explanations

def classify_financial_profile(risk_data, recurring_df, df):
    """User Financial Profile Classifier"""
    score = risk_data['score']
    
    if score >= 70:
        return {
            'profile': 'High-Risk Spender',
            'badge_class': 'badge-cautious',
            'emoji': '🔴',
            'description': 'Immediate action needed to prevent significant loss.',
            'tags': ['Over-Subscribed', 'Leak Prone', 'Needs Audit', 'High Exposure']
        }
    elif score >= 50:
        return {
            'profile': 'Moderate Spender',
            'badge_class': 'badge-moderate',
            'emoji': '🟡',
            'description': 'Some subscriptions need review.',
            'tags': ['Subscription Heavy', 'Manageable Risk', 'Review Advised']
        }
    elif score >= 20:
        return {
            'profile': 'Conscious Spender',
            'badge_class': 'badge-healthy',
            'emoji': '🟢',
            'description': 'Generally healthy with minor improvements.',
            'tags': ['Financially Aware', 'Low Leak Risk', 'Good Habits']
        }
    else:
        return {
            'profile': 'Smart Saver',
            'badge_class': 'badge-saver',
            'emoji': '💜',
            'description': 'Top 10% financially aware users.',
            'tags': ['Optimized Spending', 'Fraud Aware', 'Top Saver']
        }

def generate_behavior_tags(df, recurring_df, anomalies_df):
    """Behavior Tag Generator"""
    tags = []
    if not recurring_df.empty:
        if len(recurring_df) > 5:
            tags.append("Subscription Collector")
        entertainment = ['Netflix', 'Spotify', 'Prime', 'Hotstar', 'YouTube']
        if any(any(e.lower() in m.lower() for e in entertainment) for m in recurring_df['merchant'].tolist()):
            tags.append("Entertainment Enthusiast")
    
    if not tags:
        tags.append("Balanced Spender")
    
    return tags

def generate_ai_summary(df, recurring_df, anomalies_df, risk_data, predictions, profile):
    """AI-Generated Financial Summary"""
    monthly_leak   = recurring_df['amount'].sum() if not recurring_df.empty else 0
    annual_leak    = monthly_leak * 12
    loss_12m       = predictions.get('12_months', {}).get('total_loss', 0)
    suspicious_cnt = len(anomalies_df[anomalies_df['classification'] == 'SUSPICIOUS']) if not anomalies_df.empty else 0

    lines = []

    if risk_data['level'] == 'CRITICAL':
        lines.append(f"🚨 **Critical Alert:** Your account is experiencing significant leakage.")
    elif risk_data['level'] == 'HIGH':
        lines.append(f"⚠️ **High Risk:** Your spending shows multiple areas of concern.")
    elif risk_data['level'] == 'MEDIUM':
        lines.append(f"📊 **Moderate Risk:** Manageable but room for optimization.")
    else:
        lines.append(f"✅ **Healthy:** Strong financial discipline detected.")

    if monthly_leak > 0:
        lines.append(f"Detected **{len(recurring_df)} recurring subscriptions** draining **₹{monthly_leak:.0f}/month** (₹{annual_leak:.0f}/year).")

    return lines

def get_top_leak_sources(recurring_df):
    """Top Leak Source Detection"""
    if recurring_df.empty:
        return pd.DataFrame()

    df = recurring_df.copy()
    df['monthly_impact'] = df.apply(lambda x: (30 / x['frequency_days']) * x['amount'], axis=1)
    df['annual_impact'] = df['monthly_impact'] * 12
    df['leak_share_%']  = (df['monthly_impact'] / df['monthly_impact'].sum() * 100).round(1)
    return df.sort_values('monthly_impact', ascending=False)

def build_risk_timeline(df, recurring_df):
    """Risk Timeline Builder"""
    df = df.copy()
    df['date']   = pd.to_datetime(df['date'])
    df['month']  = df['date'].dt.to_period('M').astype(str)
    monthly_spend = df.groupby('month')['amount'].sum().reset_index()
    monthly_spend.columns = ['month', 'total_spend']
    monthly_spend['is_high'] = monthly_spend['total_spend'] > monthly_spend['total_spend'].mean()
    return monthly_spend

def simulate_savings(recurring_df, selected_merchants):
    """What-If Simulator"""
    if recurring_df.empty or not selected_merchants:
        return {'monthly': 0, 'annual': 0, 'new_risk_reduction': 0}

    selected = recurring_df[recurring_df['merchant'].isin(selected_merchants)].copy()
    selected['monthly_impact'] = selected.apply(lambda x: (30 / x['frequency_days']) * x['amount'], axis=1)
    monthly_saved = selected['monthly_impact'].sum()
    annual_saved  = monthly_saved * 12
    risk_reduction = min(30, len(selected_merchants) * 5)

    return {
        'monthly':         round(monthly_saved, 2),
        'annual':          round(annual_saved, 2),
        'risk_reduction':  risk_reduction,
        'merchant_count':  len(selected_merchants)
    }

# ─────────────────────────────────────────────
# SECTION 4: PRODUCTION DASHBOARD
# ─────────────────────────────────────────────

def main():
    
    # ── SIDEBAR: ENHANCED ──────────────────────
    with st.sidebar:
        st.markdown("""
        <div style="text-align:center; padding: 20px 0 10px 0;">
            <div style="font-size:2.5rem;">🛡️</div>
            <div style="font-family:'Space Grotesk',sans-serif; font-size:1.2rem;
                        font-weight:700; color:#a5b4fc; margin-top:8px;">
                LeakGuard AI
            </div>
            <div style="font-size:0.72rem; color:#475569; margin-top:4px;">
                v3.0 · Production Grade
            </div>
            <span class="status-badge status-live">● LIVE</span>
        </div>
        <hr style="border-color:rgba(255,255,255,0.07);">
        """, unsafe_allow_html=True)

        st.markdown("**Quick Stats**")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("⚡ Status", "Active")
        with col2:
            st.metric("🔄 Version", "3.0")

        st.markdown("<hr style='border-color:rgba(255,255,255,0.07);'>", unsafe_allow_html=True)
        
        st.markdown("**Preferences**")
        show_advanced = st.checkbox("🔧 Advanced Mode", value=False)
        export_format = st.selectbox("📥 Export Format", ["CSV", "PDF", "JSON"])

        st.markdown("<hr style='border-color:rgba(255,255,255,0.07);'>", unsafe_allow_html=True)
        st.markdown("**CSV Format**")
        st.code("date, merchant, amount", language="text")

    # ── HEADER BANNER ──────────────────────────
    col_header_left, col_header_right = st.columns([3, 1])
    
    with col_header_left:
        st.markdown("""
        <div class="header-banner">
            <h1>🛡️ LeakGuard AI</h1>
            <p>Detect, Predict &amp; Prevent Financial Leaks — AI-Powered Pattern Recognition</p>
            <span class="header-badge">AI-POWERED · REAL-TIME · FRAUD DETECTION</span>
        </div>
        """, unsafe_allow_html=True)
    
    with col_header_right:
        st.markdown(f"""
        <div style="text-align: right; padding: 20px;">
            <div style="font-size: 0.75rem; color: #94a3b8;">Last Updated</div>
            <div style="font-size: 0.9rem; color: #e2e8f0; font-weight: 600;">
                {datetime.now().strftime('%H:%M:%S')}
            </div>
        </div>
        """, unsafe_allow_html=True)

    # ── NOTIFICATIONS ──────────────────────────
    display_notifications()

    # ── FILE UPLOAD ────────────────────────────
    st.markdown("""
    <div class="upload-zone">
        <h3>📤 Upload Your Bank Transactions</h3>
        <p>CSV format · Columns: date, merchant, amount · Processed locally • Never shared</p>
    </div>
    """, unsafe_allow_html=True)

    # ✅ SAFE DEFAULTS
    df = pd.DataFrame()
    recurring_df = pd.DataFrame()
    anomalies_df = pd.DataFrame()
    risk_data = {"score": 0, "level": "LOW"}
    monthly_leak = 0

    uploaded_file = st.file_uploader("Choose CSV file", type=['csv'], label_visibility="collapsed")

    if not uploaded_file:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<div class="section-header">Platform Capabilities</div>', unsafe_allow_html=True)
        c1, c2, c3, c4 = st.columns(4)
        features = [
            ("🔁", "Pattern Detection",   "Automated recurring charge discovery"),
            ("🎯", "Risk Scoring",        "Multi-factor financial assessment"),
            ("📈", "Loss Forecasting",    "Predictive spending analysis"),
            ("🚨", "Fraud Alerts",        "Real-time suspicious activity detection"),
        ]
        for col, (icon, title, desc) in zip([c1,c2,c3,c4], features):
            with col:
                st.markdown(f"""
                <div class="metric-card">
                    <div style="font-size:2rem; margin-bottom:10px;">{icon}</div>
                    <div style="font-family:'Space Grotesk',sans-serif; font-weight:600;
                                color:#c7d2fe; font-size:0.9rem; margin-bottom:6px;">{title}</div>
                    <div class="sub">{desc}</div>
                </div>
                """, unsafe_allow_html=True)
        return

    # ── LIVE TRANSACTION SIMULATOR ──────────────
    with st.expander("🔴 **Real-Time Transaction Monitor** (Live Demo)", expanded=False):
        col_tx1, col_tx2, col_tx3 = st.columns([2, 1, 1])
        with col_tx1:
            merchant = st.text_input("Enter Merchant Name", placeholder="e.g., Netflix, Spotify")
        with col_tx2:
            amount = st.number_input("Amount (₹)", min_value=1, step=1)
        with col_tx3:
            simulate_btn = st.button("🔍 Analyze", key="tx_sim")

        if simulate_btn and merchant:
            risk = "SAFE"
            reason = "Normal transaction"
            risk_color = "#34d399"
            
            if amount in [1, 2, 5, 10]:
                risk = "SUSPICIOUS"
                reason = "Card testing fraud pattern detected"
                risk_color = "#ef4444"
                add_notification("⚠️ Fraud Alert", f"{merchant} - ₹{amount} flagged as suspicious", "danger")
            elif amount > 5000:
                risk = "HIGH RISK"
                reason = "Unusual transaction amount"
                risk_color = "#f59e0b"
                add_notification("⚠️ High Amount", f"Unusual transaction: {merchant} - ₹{amount}", "warning")
            else:
                add_notification("✅ Safe", f"{merchant} - ₹{amount} approved", "success")

            st.markdown(f"""
            <div style="background: rgba({risk_color.replace('#','')}, 0.1); border: 1px solid {risk_color};
                        border-radius: 12px; padding: 20px; text-align: center;">
                <div style="font-size: 2.5rem; margin-bottom: 10px;">
                    {'✅' if risk == 'SAFE' else ('⚠️' if risk == 'HIGH RISK' else '🚨')}
                </div>
                <div style="color: {risk_color}; font-weight: 700; font-size: 1.2rem;">{risk}</div>
                <div style="color: #cbd5e1; margin-top: 8px;">{reason}</div>
            </div>
            """, unsafe_allow_html=True)

    # ── DATA LOADING ────────────────────────────
    df = pd.read_csv(uploaded_file)
    if not all(col in df.columns for col in ['date', 'merchant', 'amount']):
        st.error("❌ CSV must contain: **date**, **merchant**, **amount** columns")
        return

    df['amount'] = pd.to_numeric(df['amount'], errors='coerce').fillna(0)
    df.dropna(subset=['date', 'merchant'], inplace=True)

    # ── AI PROCESSING ────────────────────────────
    progress_bar = st.progress(0)
    status_text = st.empty()

    with st.spinner("🚀 LeakGuard AI is analyzing your financial behavior..."):
        status_text.text("🔍 Detecting recurring patterns...")
        progress_bar.progress(20)
        recurring_df = detect_recurring_patterns(df)

        status_text.text("🔎 Identifying fraud anomalies...")
        progress_bar.progress(40)
        anomalies_df = detect_micro_anomalies(df)

        status_text.text("⚡ Calculating risk score...")
        progress_bar.progress(60)
        risk_data = calculate_risk_score(df, recurring_df, anomalies_df)

        status_text.text("📊 Forecasting future loss...")
        progress_bar.progress(80)
        predictions = predict_future_loss(recurring_df)
        recommendations = generate_recommendations(recurring_df, anomalies_df)

        status_text.text("🧠 Generating AI insights...")
        progress_bar.progress(95)
        explanations = generate_explanations(risk_data, recurring_df, anomalies_df)
        profile = classify_financial_profile(risk_data, recurring_df, df)
        behavior_tags = generate_behavior_tags(df, recurring_df, anomalies_df)
        ai_summary = generate_ai_summary(df, recurring_df, anomalies_df, risk_data, predictions, profile)
        top_leaks = get_top_leak_sources(recurring_df)
        timeline_df = build_risk_timeline(df, recurring_df)

        progress_bar.progress(100)
        status_text.text("✅ Analysis complete!")
        time.sleep(0.5)
        progress_bar.empty()
        status_text.empty()

    # Store timestamp
    st.session_state.analysis_timestamp = datetime.now()

    # Success message
    suspicious_n = len(anomalies_df[anomalies_df['classification'] == 'SUSPICIOUS'])
    st.success(f"✅ Analysis Complete — {len(df)} transactions processed | {len(recurring_df)} recurring charges found | {suspicious_n} fraud alerts triggered")

    monthly_leak = recurring_df['amount'].sum() if not recurring_df.empty else 0

    # ── CRITICAL ALERT ──────────────────────────
    if monthly_leak > 0:
        col_alert_l, col_alert_r = st.columns([3, 1])
        
        with col_alert_l:
            st.markdown(f"""
            <div style="background: linear-gradient(135deg, rgba(239,68,68,0.15), rgba(0,0,0,0));
                        border: 2px solid rgba(239,68,68,0.4);
                        border-radius: 16px;
                        padding: 25px;
                        text-align: center;
                        margin: 20px 0;
                        animation: pulse 2s infinite;
            ">
                <div style="font-size:2.5rem;">🚨</div>
                <div style="font-size:1.4rem; font-weight:600; color:#f87171;">
                    You are silently losing
                </div>
                <div style="font-size:3rem; font-weight:800; color:#ef4444;">
                    ₹{int(monthly_leak*12):,}/year
                </div>
                <div style="color:#94a3b8; font-size:0.9rem;">
                    due to hidden subscriptions & micro-transactions
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        with col_alert_r:
            st.info(f"""
            **Monthly Drain:** ₹{monthly_leak:.0f}
            
            **Annual Loss:** ₹{monthly_leak*12:.0f}
            
            **Risk Score:** {risk_data['score']}/100
            """)

    st.markdown("<br>", unsafe_allow_html=True)

    # ════════════════════════════════════════
    # SECTION 1: FINANCIAL HEALTH OVERVIEW
    # ════════════════════════════════════════
    st.markdown('<div class="section-header">📊 Financial Health Overview</div>', unsafe_allow_html=True)

    loss_12m = predictions.get('12_months', {}).get('total_loss', 0)

    c1, c2, c3, c4, c5 = st.columns(5)
    metrics = [
        ("💳", "Total Transactions",  str(len(df)),                       f"{len(df[df['amount']<=100])} micro"),
        ("💸", "Monthly Leak",        f"₹{monthly_leak:.0f}",             f"₹{monthly_leak*12:.0f}/yr"),
        ("🔄", "Recurring Detected",  str(len(recurring_df)),             "subscriptions"),
        ("🚨", "Suspicious Alerts",   str(suspicious_n),                  "fraud signals"),
        ("⚠️", "AI Risk Score",        f"{risk_data['score']}/100",        risk_data['level']),
    ]
    risk_colors = {'LOW': '#34d399', 'MEDIUM': '#fbbf24', 'HIGH': '#f87171', 'CRITICAL': '#ef4444'}
    
    for col, (icon, label, value, sub) in zip([c1,c2,c3,c4,c5], metrics):
        color = risk_colors.get(risk_data['level'], '#6366f1') if label == 'AI Risk Score' else '#ffffff'
        with col:
            st.markdown(f"""
            <div class="metric-card">
                <div class="label">{icon} {label}</div>
                <div class="value" style="color:{color};">{value}</div>
                <div class="sub">{sub}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Risk Gauge + Loss Forecast + Profile ──
    col_gauge, col_chart, col_profile = st.columns([1, 2, 1])

    with col_gauge:
        st.markdown('<div class="section-header">Risk Gauge</div>', unsafe_allow_html=True)
        gauge_color = risk_colors.get(risk_data['level'], '#6366f1')
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=risk_data['score'],
            number={'font': {'size': 42, 'color': gauge_color, 'family': 'Space Grotesk'}},
            domain={'x': [0, 1], 'y': [0, 1]},
            gauge={
                'axis': {'range': [0, 100], 'tickcolor': '#475569', 'tickfont': {'color': '#94a3b8'}},
                'bar':  {'color': gauge_color, 'thickness': 0.25},
                'bgcolor': 'rgba(0,0,0,0)',
                'borderwidth': 0,
                'steps': [
                    {'range': [0,  30], 'color': 'rgba(16,185,129,0.12)'},
                    {'range': [30, 70], 'color': 'rgba(245,158,11,0.12)'},
                    {'range': [70,100], 'color': 'rgba(239,68,68,0.12)'}
                ],
                'threshold': {'line': {'color': gauge_color, 'width': 3}, 'value': risk_data['score'], 'thickness': 0.8}
            }
        ))
        fig.update_layout(
            height=220, margin=dict(t=20,b=20,l=20,r=20),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='#94a3b8'
        )
        st.plotly_chart(fig, use_container_width=True)

    with col_chart:
        st.markdown('<div class="section-header">Loss Trajectory</div>', unsafe_allow_html=True)
        months = [3, 6, 12]
        losses = [predictions[f'{m}_months']['total_loss'] for m in months]
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=[f"{m}M" for m in months],
            y=losses,
            mode='lines+markers+text',
            marker=dict(size=12, color=['#fbbf24','#f87171','#ef4444']),
            line=dict(width=3, color='rgba(239,68,68,0.7)'),
            text=[f"₹{l:,.0f}" for l in losses],
            textposition='top center',
            fill='tozeroy',
            fillcolor='rgba(239,68,68,0.07)'
        ))
        fig.update_layout(
            height=220, margin=dict(t=30,b=10,l=20,r=20),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            xaxis=dict(showgrid=False, tickfont=dict(color='#94a3b8')),
            yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.05)',
                       tickfont=dict(color='#94a3b8'), tickprefix='₹'),
            font_color='#94a3b8',
            showlegend=False
        )
        st.plotly_chart(fig, use_container_width=True)

    with col_profile:
        st.markdown('<div class="section-header">Profile</div>', unsafe_allow_html=True)
        st.markdown(f"""
        <div class="metric-card" style="text-align:left; padding:20px;">
            <div style="font-size:2.2rem; margin-bottom:12px;">{profile['emoji']}</div>
            <span class="profile-badge {profile['badge_class']}">{profile['profile']}</span>
            <div style="font-size:0.75rem; color:#94a3b8; margin-top:12px; line-height:1.6;">
                {profile['description']}
            </div>
        </div>
        """, unsafe_allow_html=True)

    # ════════════════════════════════════════
    # SECTION 2: AI INSIGHTS
    # ════════════════════════════════════════
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-header">🧠 AI Insights & Intelligence</div>', unsafe_allow_html=True)

    col_summary, col_explain = st.columns([3, 2])

    with col_summary:
        st.markdown("**AI Financial Summary**")
        for line in ai_summary:
            card_type = 'danger' if ('Critical' in line or 'fraud' in line.lower()) else \
                        'warning' if ('High Risk' in line or 'projected' in line) else \
                        'success' if 'Healthy' in line else ''
            card_class = card_type if card_type else ''
            st.markdown(f'<div class="insight-card {card_class}">{line}</div>', unsafe_allow_html=True)

    with col_explain:
        st.markdown("**Why This Risk Score?**")
        for exp in explanations:
            exp_type = exp.get('type','')
            card_class = exp_type if exp_type in ['warning','danger','success'] else ''
            st.markdown(f"""
            <div class="insight-card {card_class}">
                <div style="display: flex; gap: 12px;">
                    <div style="font-size: 1.3rem;">{exp['icon']}</div>
                    <div>
                        <b>{exp['title']}</b><br>
                        <span style="font-size: 0.85rem; color: #cbd5e1;">{exp['text']}</span>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

    # ════════════════════════════════════════
    # SECTION 3: FRAUD ALERT SYSTEM
    # ════════════════════════════════════════
    if not anomalies_df.empty:
        suspicious_df = anomalies_df[anomalies_df['classification'] == 'SUSPICIOUS']
        if not suspicious_df.empty:
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown('<div class="section-header">🚨 Live Fraud Alerts</div>', unsafe_allow_html=True)
            
            for _, row in suspicious_df.iterrows():
                st.markdown(f"""
                <div class="live-ticker">
                    <span style="color: #f87171; font-weight: 700;">
                        🔴 {row['merchant']} — ₹{row['amount']}
                    </span>
                    <span style="color: #64748b; font-size: 0.75rem; margin-left: 10px;">
                        {row['reason']} • Risk: {row['risk_score']}/100
                    </span>
                </div>
                """, unsafe_allow_html=True)

    # ════════════════════════════════════════
    # SECTION 4: ACTION CENTER
    # ════════════════════════════════════════
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-header">⚡ Action Center</div>', unsafe_allow_html=True)

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🔄 Recurring",
        "📊 Leaks",
        "🧪 Simulator",
        "📅 Timeline",
        "📥 Export"
    ])

    with tab1:
        st.markdown("**AI-Detected Recurring Subscriptions**")
        if not recurring_df.empty:
            for idx, row in recurring_df.iterrows():
                conf = int(row['confidence'])
                conf_color = '#34d399' if conf >= 90 else ('#fbbf24' if conf >= 75 else '#f87171')
                st.markdown(f"""
                <div style="display:flex; justify-content:space-between; align-items:center;
                            padding:12px 16px; background:rgba(255,255,255,0.03);
                            border-radius:8px; margin:4px 0;">
                    <div>
                        <div style="font-weight:500; color:#e2e8f0;">{row['merchant']}</div>
                        <div style="font-size:0.8rem; color:#64748b;">₹{row['amount']} • {row['frequency']}</div>
                    </div>
                    <div>
                        <div style="color:{conf_color}; font-weight:600;">{conf}% Confidence</div>
                        <div style="font-size:0.8rem; color:#64748b;">₹{row['total_spent']:.0f} total</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.success("✅ No recurring charges detected!")

    with tab2:
        st.markdown("**Top Financial Leak Sources**")
        if not top_leaks.empty:
            col_table, col_pie = st.columns([3, 2])
            
            with col_table:
                for rank, (_, row) in enumerate(top_leaks.head(5).iterrows(), 1):
                    monthly = row['monthly_impact']
                    annual = row['annual_impact']
                    st.metric(
                        f"#{rank} — {row['merchant']}",
                        f"₹{monthly:.0f}/mo",
                        f"₹{annual:.0f}/yr"
                    )
            
            with col_pie:
                pie_df = top_leaks.head(6)
                fig = px.pie(
                    pie_df,
                    values='monthly_impact',
                    names='merchant',
                    hole=0.55
                )
                fig.update_layout(
                    height=300,
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font_color='#94a3b8',
                    margin=dict(t=10,b=10,l=10,r=10)
                )
                st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No recurring subscriptions found.")

    with tab3:
        st.markdown("**What-If Simulator**")
        if not recurring_df.empty:
            merchant_list = recurring_df['merchant'].tolist()
            selected = st.multiselect(
                "Select subscriptions to cancel:",
                options=merchant_list,
                default=merchant_list[:min(2, len(merchant_list))]
            )

            if selected:
                savings = simulate_savings(recurring_df, selected)
                col_s1, col_s2, col_s3 = st.columns(3)
                
                with col_s1:
                    st.metric("Monthly Savings", f"₹{savings['monthly']:,.0f}")
                with col_s2:
                    st.metric("Annual Savings", f"₹{savings['annual']:,.0f}")
                with col_s3:
                    new_score = max(0, risk_data['score'] - savings['risk_reduction'])
                    st.metric("New Risk Score", f"{new_score:.0f}/100")
        else:
            st.info("No subscriptions to simulate.")

    with tab4:
        st.markdown("**Monthly Spending Timeline**")
        if not timeline_df.empty:
            fig = px.bar(
                timeline_df,
                x='month',
                y='total_spend',
                color='total_spend',
                color_continuous_scale='RdYlGn_r'
            )
            fig.update_layout(
                height=300,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font_color='#94a3b8',
                xaxis_title='Month',
                yaxis_title='Spending (₹)',
                showlegend=False
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Insufficient data for timeline.")

    with tab5:
        st.markdown("**Download Reports**")
        col_exp1, col_exp2 = st.columns(2)
        
        with col_exp1:
            if st.button("📊 Export as CSV"):
                csv_data = recurring_df.to_csv(index=False)
                st.download_button(
                    label="Click to download CSV",
                    data=csv_data,
                    file_name=f"leakguard_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
        
        with col_exp2:
            if st.button("📄 Generate PDF Report"):
                pdf_buffer = generate_pdf_report(df, risk_data, recurring_df, recommendations)
                if pdf_buffer:
                    st.download_button(
                        label="Click to download PDF",
                        data=pdf_buffer,
                        file_name=f"leakguard_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                        mime="application/pdf"
                    )

    # ════════════════════════════════════════
    # SECTION 5: RECOMMENDATIONS
    # ════════════════════════════════════════
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-header">💡 AI Action Recommendations</div>', unsafe_allow_html=True)

    if not recommendations.empty:
        for _, row in recommendations.iterrows():
            priority = row['priority']
            p_color  = {'HIGH': '#ef4444', 'MEDIUM': '#f59e0b', 'LOW': '#10b981'}.get(priority, '#6366f1')
            action_icon = {'CANCEL IMMEDIATELY': '❌', 'REVIEW & EVALUATE': '⚠️', 'MONITOR': '✅'}.get(row['action'], '➡️')

            st.markdown(f"""
            <div style="background:rgba(255,255,255,0.03); border:1px solid rgba(255,255,255,0.07);
                        border-left: 4px solid {p_color}; border-radius:10px;
                        padding:16px 20px; margin:8px 0; display:flex;
                        justify-content:space-between; align-items:center;">
                <div>
                    <div style="font-weight:600; color:#e2e8f0;">{action_icon} {row['merchant']}</div>
                    <div style="font-size:0.78rem; color:#64748b; margin-top:4px;">
                        {row['action']} • Priority: <span style="color:{p_color}">{priority}</span>
                    </div>
                </div>
                <div style="text-align:right;">
                    <div style="color:#f87171; font-weight:600;">₹{row['monthly_cost']}/mo</div>
                    <div style="color:#34d399; font-size:0.8rem;">Save ₹{row['annual_saving']}/yr</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.success("✅ Your subscriptions are optimized!")

    # ════════════════════════════════════════
    # SECTION 6: AI FINANCIAL ASSISTANT
    # ════════════════════════════════════════
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-header">🤖 AI Financial Assistant</div>', unsafe_allow_html=True)

    user_question = st.text_input("💬 Ask anything about your finances...", placeholder="e.g., 'How much can I save?'")

    if user_question:
        if "save" in user_question.lower():
            response = f"💰 You can save **₹{int(monthly_leak*12):,}** per year by cancelling unnecessary subscriptions."
        elif "risk" in user_question.lower():
            response = f"⚠️ Your current **risk score is {risk_data['score']}/100** ({risk_data['level']} risk)."
        elif "subscription" in user_question.lower():
            if not recurring_df.empty:
                top = recurring_df.sort_values('amount', ascending=False).iloc[0]['merchant']
                response = f"🔄 Your highest subscription is **{top}**. Consider reviewing or cancelling it."
            else:
                response = "No major subscriptions detected."
        elif "fraud" in user_question.lower():
            response = f"🚨 We detected **{suspicious_n}** suspicious transactions. Stay alert and review them."
        else:
            response = "Based on your data, I recommend cancelling low-value subscriptions and monitoring high-impact ones."

        st.markdown(f'<div class="insight-card">🤖 {response}</div>', unsafe_allow_html=True)

    # ════════════════════════════════════════
    # FOOTER
    # ════════════════════════════════════════
    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align:center; padding:20px; border-top:1px solid rgba(255,255,255,0.06);">
        <div style="font-family:'Space Grotesk',sans-serif; font-size:1rem;
                    font-weight:600; color:#a5b4fc; margin-bottom:6px;">
            🛡️ LeakGuard AI v3.0
        </div>
        <div style="font-size:0.75rem; color:#475569;">
            Production-Grade Financial Leak Detection · Powered by Advanced AI
        </div>
        <div style="font-size:0.72rem; color:#334155; margin-top:8px;">
            ✅ Data Processed Locally • 🔒 Never Shared • ⚡ Real-Time Analysis
        </div>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
