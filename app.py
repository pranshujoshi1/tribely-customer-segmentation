import json

import joblib
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
import plotly.graph_objects as go
from PIL import Image

try:
    _icon = Image.open("TRIBELY.png")
except Exception:
    _icon = "🟠"

st.set_page_config(page_title="TRIBELY", page_icon=_icon, layout="wide")

GITHUB_URL = "https://github.com/pranshujoshi1/tribely-customer-segmentation"

# ---------- State ----------
_DEFAULTS = {
    "page": "app",
    "submitted": False,
    "editing": False,
    "run_id": 0,
    "last_run": 0,
    "last_track": 0,
    "anim_run": 0,
    "prev_metrics": None,
    "curr_metrics": None,
    "prev_snapshot": None,
    "curr_snapshot": None,
    "prev_cluster": None,
    "curr_cluster": None,
    "saved_inputs": {},
}
for _k, _v in _DEFAULTS.items():
    if _k not in st.session_state:
        st.session_state[_k] = _v

# ML NOTE: Model ko chahiye wale 14 raw inputs. Inme se 2 categorical
# (Education, Living_With) one-hot hokar 5 columns bante hain, total 17 features.
FORM_KEYS = [
    "income", "age", "recency", "education", "living_with", "total_children",
    "deals", "web", "catalog", "store", "visits", "spending", "complain", "tenure",
]


def go_results():
    st.session_state.submitted = True
    st.session_state.editing = False
    st.session_state.run_id += 1


def go_back():
    st.session_state.submitted = False
    st.session_state.editing = False


def toggle_edit():
    st.session_state.editing = not st.session_state.editing


def go_about():
    st.session_state.saved_inputs = {
        k: st.session_state[k] for k in FORM_KEYS if k in st.session_state
    }
    st.session_state.page = "about"


def go_app():
    st.session_state.page = "app"


# ---------- CSS ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Poppins:wght@600;700;800&display=swap');

.stApp { background-color: #101114; color: white; }
header[data-testid="stHeader"] { background: transparent; }

/* full width layout */
.block-container {
    max-width: 1900px;
    padding-top: 3.2rem;
    padding-left: 2.5rem;
    padding-right: 2.5rem;
    padding-bottom: 4rem;
}

/* brand header */
.brand-title {
    font-family: 'Poppins', sans-serif;
    font-weight: 800;
    font-size: 2.6rem;
    letter-spacing: 6px;
    color: #ff8c42;
    text-align: center;
    margin: 0;
    padding: 0;
    line-height: 1.2;
}
.brand-tagline {
    font-family: 'Inter', sans-serif;
    font-weight: 600;
    font-size: 1rem;
    letter-spacing: 1px;
    color: #ffffff;
    text-align: center;
    margin: 0.2rem 0 0.6rem 0;
}

h1, h2, h3, h4 { color: #ffffff; line-height: 1.3; margin: 0; padding: 0.2rem 0; }
p, label, span { line-height: 1.5; }

[data-testid="stVerticalBlock"] { gap: 0.8rem; }

label[data-testid="stWidgetLabel"] { margin-bottom: 0.25rem; }
label[data-testid="stWidgetLabel"] p { font-size: 0.85rem; }
div[data-baseweb="input"], div[data-baseweb="select"] > div { min-height: 40px; }
[data-testid="stForm"] { padding: 1.2rem 1.4rem; }

/* orange buttons */
div.stButton > button,
div[data-testid="stFormSubmitButton"] > button,
a[data-testid="stBaseLinkButton-secondary"] {
    background-color: #ff8c42;
    color: white;
    border: none;
    border-radius: 6px;
    padding: 0.5rem 1.5rem;
    font-weight: 600;
    white-space: nowrap;
}
div.stButton > button p,
div[data-testid="stFormSubmitButton"] > button p { white-space: nowrap; }
div.stButton > button:hover,
div[data-testid="stFormSubmitButton"] > button:hover {
    background-color: #ff6b00;
    color: white;
}

/* animations */
@keyframes slideToLeft {
    from { transform: translateX(35%); opacity: 0.4; }
    to   { transform: translateX(0);   opacity: 1; }
}
@keyframes slideFromRight {
    from { transform: translateX(60px); opacity: 0; }
    to   { transform: translateX(0);    opacity: 1; }
}
@keyframes fadeIn {
    from { opacity: 0; transform: translateY(10px); }
    to   { opacity: 1; transform: translateY(0); }
}
.st-key-form_panel  { animation: fadeIn 0.6s ease-out; }
.st-key-about_panel { animation: fadeIn 0.6s ease-out; padding-bottom: 3rem; }

/* ---------- Top bar: brand center, small nav buttons right ---------- */
.st-key-top_bar { margin-bottom: 0.4rem; }
.st-key-top_bar [data-testid="stHorizontalBlock"] { align-items: flex-start; }
.st-key-top_bar div.stButton > button,
.st-key-top_bar a[data-testid="stBaseLinkButton-secondary"] {
    background: transparent;
    border: 1px solid #ff8c42;
    color: #ff8c42;
    padding: 0.2rem 0.7rem;
    font-size: 0.8rem;
    min-height: 2rem;
    border-radius: 6px;
    display: flex;
    justify-content: center;
    text-decoration: none;
}
.st-key-top_bar div.stButton > button:hover,
.st-key-top_bar a[data-testid="stBaseLinkButton-secondary"]:hover {
    background: rgba(255,140,66,0.14);
    color: #ff8c42;
}

/* ---------- About page ---------- */
.about-hero {
    font-family: 'Inter', sans-serif;
    text-align: center;
    max-width: 860px;
    margin: 0 auto 1.4rem auto;
    color: #d8dbe2;
    font-size: 1.05rem;
    line-height: 1.6;
}
.about-hero b { color: #ffffff; }

.about-h {
    font-family: 'Poppins', sans-serif;
    font-weight: 700;
    font-size: 1.35rem;
    color: #ff8c42;
    margin: 1.6rem 0 0.7rem 0;
    padding: 0;
}
.stat-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; }
.stat {
    background: #181a20;
    border: 1px solid #2a2d36;
    border-radius: 10px;
    padding: 16px 12px;
    text-align: center;
}
.stat .num {
    font-family: 'Poppins', sans-serif;
    font-weight: 700;
    font-size: 1.9rem;
    color: #ff8c42;
    line-height: 1.2;
}
.stat .lbl { font-size: 0.82rem; color: #b8bcc5; margin-top: 4px; }

.two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
.card {
    background: #181a20;
    border: 1px solid #2a2d36;
    border-radius: 10px;
    padding: 16px 18px;
    font-family: 'Inter', sans-serif;
    font-size: 0.95rem;
    line-height: 1.6;
    color: #d8dbe2;
}
.card .ct { color: #ffffff; font-weight: 600; margin-bottom: 6px; }
.card ul { margin: 0; padding-left: 1.1rem; }
.card li { margin-bottom: 4px; }

.flow { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }
.step {
    background: #181a20;
    border: 1px solid #2a2d36;
    border-radius: 8px;
    padding: 9px 13px;
    font-family: 'Inter', sans-serif;
    font-size: 0.88rem;
    color: #ffffff;
}
.step small { display: block; color: #9aa0ab; font-size: 0.74rem; }
.arrow { color: #ff8c42; font-weight: 700; }
.note { font-family: 'Inter', sans-serif; font-size: 0.85rem; color: #9aa0ab; margin-top: 8px; line-height: 1.5; }

.tbl-wrap { overflow-x: auto; }
table.tribes {
    width: 100%;
    border-collapse: collapse;
    font-family: 'Inter', sans-serif;
    font-size: 0.9rem;
    background: #181a20;
    border: 1px solid #2a2d36;
    border-radius: 10px;
    overflow: hidden;
}
table.tribes th {
    text-align: left;
    color: #ff8c42;
    font-weight: 600;
    padding: 10px 12px;
    border-bottom: 1px solid #2a2d36;
    white-space: nowrap;
}
table.tribes td {
    padding: 10px 12px;
    border-bottom: 1px solid #22252d;
    color: #d8dbe2;
    vertical-align: top;
}
table.tribes tr:last-child td { border-bottom: none; }
table.tribes td.name { color: #ffffff; font-weight: 600; }
table.tribes td.hl { color: #ff8c42; font-weight: 600; }

.pills { display: flex; flex-wrap: wrap; gap: 8px; }
.pill {
    background: #181a20;
    border: 1px solid #ff8c42;
    color: #ffffff;
    border-radius: 999px;
    padding: 5px 14px;
    font-family: 'Inter', sans-serif;
    font-size: 0.85rem;
}

.site-footer {
    display: block;
    width: 100%;
    font-family: 'Inter', sans-serif;
    text-align: center !important;
    font-size: 0.9rem;
    color: #b8bcc5;
    padding-bottom: 1rem;
}

/* ---------- Dashboard ---------- */
.st-key-dash_actions [data-testid="stHorizontalBlock"] { align-items: center; }
.st-key-dash_actions { margin-bottom: 0.4rem; }
.st-key-dash_panel { animation: fadeIn 0.6s ease-out; }

.st-key-edit_form { animation: fadeIn 0.5s ease-out; margin-bottom: 1.4rem; }
.st-key-edit_form [data-testid="stMarkdownContainer"] { overflow: visible; }
.edit-title {
    display: block;
    font-family: 'Poppins', sans-serif;
    font-weight: 700;
    font-size: 1.2rem;
    color: #ff8c42;
    line-height: 1.5;
    min-height: 1.8rem;
    padding-bottom: 0.9rem;
}
.st-key-edit_form [data-testid="stForm"] { margin-top: 0.6rem; }

.dash-kicker { font-family: 'Inter', sans-serif; font-size: 0.85rem; color: #b8bcc5; margin: 0; }
.dash-tribe {
    font-family: 'Poppins', sans-serif;
    font-weight: 700;
    font-size: 1.9rem;
    color: #ff8c42;
    line-height: 1.25;
    margin: 0;
}

.dash-reco { padding: 0.4rem 0; font-family: 'Inter', sans-serif; }
.dash-reco .t { color: #ffffff; font-weight: 600; margin-bottom: 4px; }
.dash-reco .d { color: #d8dbe2; font-size: 0.95rem; line-height: 1.6; }

.chg-wrap {
    background: #181a20;
    border: 1px solid #2a2d36;
    border-radius: 10px;
    padding: 12px 14px;
    font-family: 'Inter', sans-serif;
}
.chg-title { font-size: 0.8rem; color: #b8bcc5; margin-bottom: 8px; }
.chg-list { display: flex; flex-wrap: wrap; gap: 8px; }
.chg {
    background: #101114;
    border: 1px solid #ff8c42;
    border-radius: 999px;
    padding: 4px 12px;
    font-size: 0.82rem;
    color: #ffffff;
}
.chg .old { color: #9aa0ab; text-decoration: line-through; margin-right: 2px; }
.chg-tribe { margin-top: 10px; font-size: 0.88rem; color: #ff8c42; font-weight: 600; }

/* bottom centered note */
.center-note {
    text-align: center;
    width: 100%;
    font-family: 'Inter', sans-serif;
    font-size: 0.85rem;
    color: #9aa0ab;
    line-height: 1.5;
    padding: 0.8rem 0 0.2rem 0;
}

/* top bar buttons clickable: Streamlit header ke upar laao */
.st-key-top_bar {
    position: relative;
    z-index: 1000;
}
.st-key-top_bar [data-testid="stHorizontalBlock"],
.st-key-top_bar [data-testid="stColumn"],
.st-key-top_bar div.stButton,
.st-key-top_bar div[data-testid="stLinkButton"] {
    position: relative;
    z-index: 1001;
}
.st-key-top_bar div.stButton > button,
.st-key-top_bar a[data-testid="stBaseLinkButton-secondary"] {
    pointer-events: auto;
    cursor: pointer;
}

/* ---------- Mobile ---------- */
@media (max-width: 768px) {
    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
        padding-top: 3rem;
        padding-bottom: 4rem;
    }
    .brand-title { font-size: 1.9rem; letter-spacing: 3px; }
    .brand-tagline { font-size: 0.85rem; letter-spacing: 0.5px; }
    h2, h3 { font-size: 1.3rem !important; }

    [data-testid="stForm"] { padding: 0.9rem; }
    [data-testid="stForm"] [data-testid="stHorizontalBlock"] {
        flex-wrap: wrap !important;
        gap: 0.5rem !important;
    }
    [data-testid="stForm"] [data-testid="stHorizontalBlock"] > div {
        min-width: calc(50% - 0.5rem) !important;
        flex: 1 1 calc(50% - 0.5rem) !important;
    }

    input, select, textarea { font-size: 16px !important; }

    .stat-grid { grid-template-columns: repeat(2, 1fr); }
    .two-col { grid-template-columns: 1fr; }
    .about-hero { font-size: 0.95rem; }
    .about-h { font-size: 1.15rem; }
    .stat .num { font-size: 1.5rem; }
    .arrow { display: none; }

    .dash-tribe { font-size: 1.4rem; }

    /* top bar: brand upar, dono small buttons neeche ek line me */
    .st-key-top_bar [data-testid="stHorizontalBlock"] { flex-wrap: wrap !important; gap: 0.5rem !important; }
    .st-key-top_bar [data-testid="stHorizontalBlock"] > div:nth-child(1) { display: none; }
    .st-key-top_bar [data-testid="stHorizontalBlock"] > div:nth-child(2) {
        flex: 1 1 100% !important; min-width: 100% !important;
    }
    .st-key-top_bar [data-testid="stHorizontalBlock"] > div:nth-child(n+3) {
        flex: 1 1 calc(50% - 0.5rem) !important; min-width: 0 !important; width: auto !important;
    }

    .st-key-dash_actions [data-testid="stHorizontalBlock"] { flex-wrap: nowrap !important; gap: 0.5rem !important; }
    .st-key-dash_actions [data-testid="stHorizontalBlock"] > div:nth-child(1) { display: none; }
    .st-key-dash_actions [data-testid="stHorizontalBlock"] > div:nth-child(n+2) {
        flex: 1 1 45% !important; width: auto !important; min-width: 0 !important;
    }
    .st-key-dash_actions div.stButton > button { padding: 0.4rem 0.6rem; font-size: 0.85rem; }
}
</style>
""", unsafe_allow_html=True)


def render_header(button_label, callback):
    """Brand top-center, chhote nav buttons top-right (mobile par brand ke neeche)."""
    with st.container(key="top_bar"):
        _left, mid, btn1, btn2 = st.columns([1.2, 2.6, 0.6, 0.6], gap="small")
        with mid:
            st.markdown(
                "<div class='brand-title'>TRIBELY</div>"
                "<div class='brand-tagline'>Every customer belongs to a tribe.</div>",
                unsafe_allow_html=True,
            )
        btn1.button(button_label, on_click=callback,
                    key="nav_btn", use_container_width=True)
        if GITHUB_URL:
            btn2.link_button("GitHub", GITHUB_URL, use_container_width=True)


# ---------- About page ----------
def render_about():
    render_header("← Back", go_app)

    with st.container(key="about_panel"):
        st.markdown(
            "<div class='about-hero'>"
            "<b>ML-powered customer segmentation and marketing intelligence platform.</b> "
            "Groups customers into 4 behavioural segments using unsupervised learning, "
            "and classifies any new customer instantly with a KNN model."
            "</div>",
            unsafe_allow_html=True
        )

        st.markdown(
            "<div class='stat-grid'>"
            "<div class='stat'><div class='num'>2,236</div><div class='lbl'>Customers analysed</div></div>"
            "<div class='stat'><div class='num'>17</div><div class='lbl'>Model Features (after encoding)</div></div>"
            "<div class='stat'><div class='num'>4</div><div class='lbl'>Customer tribes</div></div>"
            "<div class='stat'><div class='num'>0.387</div><div class='lbl'>Silhouette score</div></div>"
            "</div>",
            unsafe_allow_html=True
        )

        st.markdown(
            "<div class='about-h'>Problem and Solution</div>"
            "<div class='two-col'>"
            "<div class='card'><div class='ct'>Problem</div>"
            "Treating all customers the same leads to inefficient campaigns, poor targeting "
            "and missed high-value customers."
            "</div>"
            "<div class='card'><div class='ct'>Solution</div>"
            "Tribely groups similar customers, explains each group, and gives "
            "marketing recommendations. A new customer can be assigned to a tribe in one click."
            "</div>"
            "</div>",
            unsafe_allow_html=True
        )

        st.markdown(
            "<div class='about-h'>How It Works</div>"
            "<div class='flow'>"
            "<div class='step'>Raw Data<small>2,240 records</small></div><span class='arrow'>→</span>"
            "<div class='step'>Cleaning<small>Median imputation, outliers</small></div><span class='arrow'>→</span>"
            "<div class='step'>Feature Engineering<small>Age, Tenure, Spending</small></div><span class='arrow'>→</span>"
            "<div class='step'>Encoding + Scaling<small>One-Hot, StandardScaler</small></div><span class='arrow'>→</span>"
            "<div class='step'>PCA<small>17 → 3 components</small></div><span class='arrow'>→</span>"
            "<div class='step'>Clustering<small>Agglomerative, Ward, k=4</small></div><span class='arrow'>→</span>"
            "<div class='step'>KNN Classifier<small>k=5, distance-weighted</small></div><span class='arrow'>→</span>"
            "<div class='step'>Streamlit App<small>Live prediction</small></div>"
            "</div>"
            "<div class='note'>Agglomerative Clustering has no predict() for new data, so a KNN classifier "
            "is trained on its cluster labels to assign new customers. "
            "Campaign Response was kept out of clustering and used only for post-analysis.</div>",
            unsafe_allow_html=True
        )

        st.markdown(
            "<div class='about-h'>The 4 Customer Tribes</div>"
            "<div class='tbl-wrap'><table class='tribes'>"
            "<tr><th>Tribe</th><th>Customers</th><th>Response Rate</th><th>Lift</th><th>Profile</th></tr>"
            "<tr><td class='name'>Value-Conscious Browsers</td><td>901</td><td>8.99%</td><td>0.60</td>"
            "<td>Lower income and spending, frequent site visits</td></tr>"
            "<tr><td class='name'>Campaign-Responsive Premium Shoppers</td><td>389</td>"
            "<td class='hl'>30.85%</td><td class='hl'>2.07</td>"
            "<td>High income and spending, strongest campaign response</td></tr>"
            "<tr><td class='name'>Low-Spending Explorers</td><td>405</td><td>13.83%</td><td>0.93</td>"
            "<td>Lowest spending, high website engagement</td></tr>"
            "<tr><td class='name'>Premium Multichannel Shoppers</td><td>541</td><td>14.23%</td><td>0.95</td>"
            "<td>Highest income, buys across web, catalog and store</td></tr>"
            "</table></div>"
            "<div class='note'><b style='color:#fff'>Key insight:</b> Premium Shoppers respond about "
            "2.07x better than the overall 14.94% campaign response rate. "
            "Lift = segment response rate / overall response rate.</div>",
            unsafe_allow_html=True
        )

        st.markdown(
            "<div class='about-h'>Tech Stack</div>"
            "<div class='pills'>"
            "<span class='pill'>Python</span><span class='pill'>Pandas</span>"
            "<span class='pill'>NumPy</span><span class='pill'>Scikit-learn</span>"
            "<span class='pill'>Agglomerative Clustering</span><span class='pill'>KNN</span>"
            "<span class='pill'>PCA</span><span class='pill'>Joblib</span>"
            "<span class='pill'>Streamlit</span><span class='pill'>GitHub</span>"
            "<span class='pill'>Streamlit Cloud</span>"
            "</div>",
            unsafe_allow_html=True
        )

        st.markdown(
            "<div class='about-h'>Limitations and Future Scope</div>"
            "<div class='two-col'>"
            "<div class='card'><div class='ct'>Current limitations</div><ul>"
            "<li>KNN approximates the clustering labels. It is not trained on verified labels.</li>"
            "<li>Out-of-sample accuracy is not yet validated.</li>"
            "<li>Response rates are historical, not future guarantees.</li>"
            "<li>Inputs are not stored in a database.</li>"
            "</ul></div>"
            "<div class='card'><div class='ct'>Future scope</div><ul>"
            "<li>MongoDB for prediction history</li>"
            "<li>Cluster stability checks and other algorithms</li>"
            "<li>Retention and loyalty insights</li>"
            "</ul></div>"
            "</div>",
            unsafe_allow_html=True
        )


# =====================================================================
#                           ML PIPELINE PART
# =====================================================================

# ML: Notebook me train karke joblib se save kiya hua poora pipeline load hota hai.
# @st.cache_resource: file sirf ek baar disk se load hogi, har click par nahi.
@st.cache_resource
def load_model():
    return joblib.load("tribely_model.pkl")


artifacts = load_model()

# ML: pkl ke andar 5 saved objects. Inhe training wale order me hi use karna hai
# (encode -> scale -> PCA -> KNN).
# StandardScaler: har feature ko mean=0, std=1 par laata hai
scaler = artifacts["scaler"]
# PCA: 17 scaled features ko 3 principal components me compress karta hai
pca = artifacts["pca"]
# KNN (k=5, distance-weighted): PCA space me nearest customers se cluster batata hai
knn = artifacts["knn"]
# OneHotEncoder: Education aur Living_With text ko 0/1 columns me badalta hai
ohe = artifacts["ohe"]
# Training ke time ka exact 17-column order
feature_columns = artifacts["feature_columns"]

# ML: Agglomerative Clustering ne sirf 0,1,2,3 labels diye the. Cluster averages
# dekhkar ye naam manually diye gaye hain (algorithm ne nahi diye).
tribe_names = {
    0: "Value-Conscious Browsers",
    1: "Campaign-Responsive Premium Shoppers",
    2: "Low-Spending Explorers",
    3: "Premium Multichannel Shoppers",
}

# UI helper: charts me lambe naam wrap ho jayein, isliye chhote versions.
TRIBE_NAMES_WRAPPED = {
    0: "Value-Conscious<br>Browsers",
    1: "Campaign-Responsive<br>Premium Shoppers",
    2: "Low-Spending<br>Explorers",
    3: "Premium<br>Multichannel Shoppers",
}
TRIBE_NAMES_SHORT = {
    0: "Value-Conscious",
    1: "Campaign-Responsive",
    2: "Low-Spending",
    3: "Premium Multichannel",
}

# ML: Post-clustering analysis: training data ko cluster label se group karke har
# cluster ka mean (income, spending, web, catalog, store) nikala gaya. "response" us
# cluster ka historical campaign response rate (%) hai. Response column clustering
# me use NAHI hua tha, sirf baad ki analysis ke liye. Ye poore cluster ke historical
# averages hain, kisi ek customer ke nahi.
tribe_profiles = {
    0: {"income": 39788.60, "spending": 230.37, "web": 3.17, "catalog": 1.03, "store": 4.20, "response": 8.99,
        "description": "Customers with relatively lower spending and frequent website visits.",
        "strategy": "Consider affordable offers, discounts and personalized product recommendations."},

    1: {"income": 68801.12, "spending": 1124.11, "web": 5.71, "catalog": 4.75, "store": 8.20, "response": 30.85,
        "description": "High-value customers with strong purchasing activity across multiple channels.",
        "strategy": "Consider personalized campaigns, loyalty rewards and premium product recommendations."},

    2: {"income": 36037.70, "spending": 139.02, "web": 2.53, "catalog": 0.73, "store": 3.44, "response": 13.83,
        "description": "Customers with relatively low purchasing activity and frequent website visits.",
        "strategy": "Consider product discovery campaigns and introductory offers."},

    3: {"income": 72010.37, "spending": 1208.58, "web": 5.61, "catalog": 5.34, "store": 8.48, "response": 14.23,
        "description": "High-spending customers who actively purchase through multiple shopping channels.",
        "strategy": "Consider premium recommendations, exclusive collections and loyalty benefits."},
}

# ML: Clustering ke baad har cluster ke customers ki ginti. Total = 2,236
# (outlier filter Age < 90 aur Income < 600000 ke baad).
CLUSTER_SIZES = [901, 389, 405, 541]

# ---------- Form fields ----------
FIELDS = [
    ("num", "Annual Income", "income", dict(min_value=0, value=65000)),
    ("num", "Age", "age", dict(min_value=18, max_value=100, value=32)),
    ("num", "Days Since Last Purchase", "recency", dict(min_value=0, value=20)),
    ("sel", "Education", "education", dict(
        options=["Undergraduate", "Graduate", "Postgraduate"], index=1)),
    ("sel", "Living With", "living_with", dict(
        options=["Alone", "Partner"], index=1)),
    ("num", "Total Children", "total_children", dict(min_value=0, value=0)),
    ("num", "Deal Purchases", "deals", dict(min_value=0, value=2)),
    ("num", "Web Purchases", "web", dict(min_value=0, value=5)),
    ("num", "Catalog Purchases", "catalog", dict(min_value=0, value=4)),
    ("num", "Store Purchases", "store", dict(min_value=0, value=7)),
    ("num", "Web Visits Per Month", "visits", dict(min_value=0, value=4)),
    ("num", "Total Spending", "spending", dict(min_value=0, value=1200)),
    ("sel", "Customer Complaint", "complain", dict(
        options=[0, 1], index=0,
        format_func=lambda x: "Yes" if x == 1 else "No")),
    ("num", "Customer Tenure (Days)", "tenure", dict(min_value=0, value=500)),
]


def render_form(ncols, label="Discover Customer Tribe"):
    saved = st.session_state.saved_inputs
    with st.form("customer_form"):
        cols = st.columns(ncols)
        for i, (kind, lbl, key, kw) in enumerate(FIELDS):
            kw = dict(kw)
            if key in saved and key not in st.session_state:
                if kind == "num":
                    kw["value"] = saved[key]
                elif saved[key] in kw["options"]:
                    kw["index"] = kw["options"].index(saved[key])
            with cols[i % ncols]:
                if kind == "num":
                    st.number_input(lbl, key=key, **kw)
                else:
                    st.selectbox(lbl, key=key, **kw)
        st.form_submit_button(
            label,
            use_container_width=True,
            on_click=go_results,
        )


def predict():
    """Form ke values ko model pipeline se guzaarkar cluster (0-3) return karta hai."""
    s = st.session_state

    # ML STEP 1: Inputs ko wahi column names do jo training dataset me the.
    # Naam alag hua to feature alignment toot jayega.
    customer_data = {
        "Income": s.income,
        "Recency": s.recency,
        "NumDealsPurchases": s.deals,
        "NumWebPurchases": s.web,
        "NumCatalogPurchases": s.catalog,
        "NumStorePurchases": s.store,
        "NumWebVisitsMonth": s.visits,
        "Complain": s.complain,
        "Age": s.age,
        "Customer_Tenure_Days": s.tenure,
        "Total_Spending": s.spending,
        "Total_Children": s.total_children,
        "Education": s.education,
        "Living_With": s.living_with,
    }

    # ML STEP 2: Ek customer ko 1-row DataFrame banao (sklearn 2D input maangta hai).
    customer_df = pd.DataFrame([customer_data])
    cat_cols = ["Education", "Living_With"]

    # ML STEP 3: One-Hot Encoding. Training me fit hua encoder use hota hai
    # (sirf transform, fit nahi), taaki categories wahi rahein.
    # Education -> Education_Graduate / Postgraduate / Undergraduate
    # Living_With -> Living_With_Alone / Partner
    encoded = ohe.transform(customer_df[cat_cols])

    # ML: Encoder sparse matrix de sakta hai; .toarray() use dense banata hai.
    # hasattr check dono cases (sparse/dense) me code safe rakhta hai.
    if hasattr(encoded, "toarray"):
        encoded = encoded.toarray()

    # ML: Encoded array ko readable column names ke saath DataFrame me badlo.
    encoded_df = pd.DataFrame(
        encoded, columns=ohe.get_feature_names_out(cat_cols))

    # ML STEP 4: Original categorical columns hatao, unki jagah encoded columns jodo.
    # Isse total 17 numeric features ban jaate hain.
    processed = pd.concat(
        [customer_df.drop(columns=cat_cols).reset_index(drop=True),
         encoded_df.reset_index(drop=True)],
        axis=1,
    )[feature_columns]
    # ML: [feature_columns] columns ko training ke exact order me lagata hai.
    # Scaler aur PCA position ke hisaab se kaam karte hain, order galat to result galat.

    # ML STEP 5: StandardScaler.transform. Training ke mean/std se standardize karta hai,
    # taaki Income (hazaaron me) baaki chhote features par dominate na kare.
    scaled = scaler.transform(processed)

    # ML STEP 6: PCA.transform. 17 features ko 3 components me project karta hai.
    # Ye wahi 3D space hai jisme KNN train hua tha.
    pca_customer = pca.transform(scaled)

    # ML STEP 7: KNN prediction. 3D space me 5 sabse paas ke training customers dhoondta hai
    # aur unke cluster labels par distance-weighted voting karta hai (paas wale ka vote zyada).
    # Agglomerative Clustering me predict() nahi hota, isliye KNN surrogate classifier hai.
    return int(knn.predict(pca_customer)[0])


# ---------- Animated metrics ----------
METRICS_HTML = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500&display=swap');
* { box-sizing: border-box; }
body { margin: 0; font-family: 'Inter', sans-serif; color: #fafafa; background: transparent; }
.grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px 12px; }
.label { font-size: 0.8rem; color: #b8bcc5; margin-bottom: 4px; line-height: 1.3; }
.val { font-size: 1.6rem; font-weight: 500; white-space: nowrap;
       font-variant-numeric: tabular-nums; line-height: 1.3; }
.sub { font-size: 0.72rem; color: #ff8c42; margin-top: 2px; }
@media (max-width: 480px) {
  .val { font-size: 1.15rem; }
  .label { font-size: 0.72rem; }
  .sub { font-size: 0.65rem; }
  .grid { gap: 14px 8px; }
}
</style>
<!-- run __RUN__ -->
<div class="grid" id="g"></div>
<script>
const ITEMS = __DATA__;
const DURATION = 1400;
const g = document.getElementById('g');

ITEMS.forEach(it => {
  const d = document.createElement('div');
  d.innerHTML = '<div class="label">' + it.label + '</div>'
              + '<div class="val" id="' + it.id + '"></div>'
              + (it.sub ? '<div class="sub">' + it.sub + '</div>' : '');
  g.appendChild(d);
});

function fmt(v, dec) {
  return v.toLocaleString('en-US', { minimumFractionDigits: dec, maximumFractionDigits: dec });
}
function ease(t) { return 1 - Math.pow(1 - t, 3); }

const start = performance.now();
function tick(now) {
  const t = Math.min((now - start) / DURATION, 1);
  const e = ease(t);
  ITEMS.forEach(it => {
    const v = it.from + (it.to - it.from) * e;
    document.getElementById(it.id).textContent = it.prefix + fmt(v, it.dec) + it.suffix;
  });
  if (t < 1) requestAnimationFrame(tick);
}
requestAnimationFrame(tick);

try {
  if (window.parent.innerWidth < 768) {
    const p = window.parent.document;
    const m = p.querySelector('[data-testid="stMain"]')
           || p.querySelector('section.main')
           || p.querySelector('[data-testid="stAppViewContainer"]');
    if (m) m.scrollTo({ top: 0, behavior: 'smooth' });
  }
} catch (e) {}
</script>
"""

# key, label, prefix, suffix, decimals, tribe-average key (None = no comparison)
METRIC_DEFS = [
    ("income",   "Customer Income",                "₹", "",  0, "income"),
    ("spending", "Customer Spending",              "₹", "",  0, "spending"),
    ("response", "Historical Tribe Response Rate", "",  "%", 2, None),
    ("web",      "Web Purchases",                  "",  "",  0, "web"),
    ("store",    "Store Purchases",                "",  "",  0, "store"),
]


def animated_metrics(profile):
    s = st.session_state

    # ML: "response" customer ka nahi, predicted tribe ka historical campaign response
    # rate hai. Baaki 4 values customer ki apni hain, jinhe tribe average se compare karte hain.
    new = {
        "income": s.income,
        "spending": s.spending,
        "web": s.web,
        "store": s.store,
        "response": profile["response"],
    }

    if s.run_id != s.last_run:
        s.prev_metrics = s.curr_metrics
        s.curr_metrics = new
        s.last_run = s.run_id

    prev = s.prev_metrics or {k: 0 for k in new}
    curr = s.curr_metrics or new

    animate = s.run_id != s.anim_run
    s.anim_run = s.run_id

    items = []
    for key, label, prefix, suffix, dec, tribe_key in METRIC_DEFS:
        sub = ""
        if tribe_key:
            if prefix:
                sub = f"Tribe avg: ₹{profile[tribe_key]:,.0f}"
            else:
                sub = f"Tribe avg: {profile[tribe_key]:.2f}"
        items.append({
            "id": key,
            "label": label,
            "prefix": prefix,
            "suffix": suffix,
            "dec": dec,
            "sub": sub,
            "from": float(prev.get(key, 0)) if animate else float(curr[key]),
            "to": float(curr[key]),
        })

    html = (METRICS_HTML
            .replace("__DATA__", json.dumps(items))
            .replace("__RUN__", str(s.run_id)))
    components.html(html, height=215)


# ---------- Track changes between submits ----------
LABELS = {key: lbl for _kind, lbl, key, _kw in FIELDS}
MONEY_KEYS = {"income", "spending"}


def _fmt_val(key, v):
    if key == "complain":
        return "Yes" if v == 1 else "No"
    if isinstance(v, (int, float)):
        txt = f"{v:,.0f}" if float(v).is_integer() else f"{v:,.2f}"
        return f"₹{txt}" if key in MONEY_KEYS else txt
    return str(v)


def track_run(cluster):
    s = st.session_state
    if s.run_id != s.last_track:
        s.prev_snapshot = s.curr_snapshot
        s.curr_snapshot = {k: s[k] for k in FORM_KEYS}
        # ML: Pichla aur naya predicted cluster save hota hai, taaki pata chale
        # input badalne par model ka output (tribe) badla ya nahi.
        s.prev_cluster = s.curr_cluster
        s.curr_cluster = cluster
        s.last_track = s.run_id


def render_changes():
    s = st.session_state
    prev, curr = s.prev_snapshot, s.curr_snapshot
    if not prev or not curr:
        return

    chips = ""
    for k in FORM_KEYS:
        if prev.get(k) != curr.get(k):
            chips += (
                f"<span class='chg'>{LABELS[k]}: "
                f"<span class='old'>{_fmt_val(k, prev[k])}</span> → "
                f"{_fmt_val(k, curr[k])}</span>"
            )

    tribe_note = ""
    if s.prev_cluster is not None and s.prev_cluster != s.curr_cluster:
        tribe_note = (
            f"<div class='chg-tribe'>Tribe changed: "
            f"{tribe_names[s.prev_cluster]} → {tribe_names[s.curr_cluster]}</div>"
        )

    if not chips and not tribe_note:
        return

    st.markdown(
        "<div class='chg-wrap'><div class='chg-title'>Updated since last result</div>"
        f"<div class='chg-list'>{chips}</div>{tribe_note}</div>",
        unsafe_allow_html=True,
    )


# ---------- Common chart style ----------
CHART_H = 400
BG = "#101114"


# ---------- Customer vs Tribe Comparison ----------
def render_customer_comparison(profile):
    s = st.session_state

    # ML: Customer ki entered values vs uske predicted tribe ke historical averages.
    # Income (lakhs) aur purchases (single digit) ke scale bahut alag hain, isliye
    # customer ko "tribe average ka %" me dikhate hain (tribe avg = 100%).
    # Isse sab bars ek hi scale par comparable ho jaate hain.
    labels = ["Income", "Spending", "Web Purchases", "Store Purchases"]
    customer_vals = [s.income, s.spending, s.web, s.store]
    tribe_vals = [profile["income"], profile["spending"],
                  profile["web"], profile["store"]]

    customer_pct = [c / t * 100 for c, t in zip(customer_vals, tribe_vals)]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="Customer", x=labels, y=customer_pct,
        customdata=customer_vals,
        marker_color="#ff8c42",
        hovertemplate="%{x}<br>Customer: %{customdata:,.2f}"
                      "<br>%{y:.0f}% of tribe average<extra></extra>",
    ))
    fig.add_trace(go.Bar(
        name="Tribe Average (100%)", x=labels, y=[100] * 4,
        customdata=tribe_vals,
        marker_color="#626b7a",
        hovertemplate="%{x}<br>Tribe average: %{customdata:,.2f}<extra></extra>",
    ))

    fig.update_layout(
        title={"text": "Customer vs Tribe Average",
               "font": {"size": 18, "color": "#ffffff"}},
        barmode="group",
        height=CHART_H,
        paper_bgcolor=BG, plot_bgcolor=BG,
        font={"color": "#ffffff", "family": "Inter"},
        xaxis={"title": "", "gridcolor": "#292d35", "automargin": True},
        yaxis={"title": "% of tribe average", "gridcolor": "#292d35",
               "ticksuffix": "%", "automargin": True},
        legend={"orientation": "h", "y": -0.18, "x": 0.5, "xanchor": "center"},
        margin={"l": 10, "r": 10, "t": 60, "b": 70},
    )

    st.plotly_chart(fig, use_container_width=True,
                    config={"displayModeBar": False})

    st.caption(
        "Tribe average is 100%. Hover a bar to see the actual values."
    )


# ---------- Historical Campaign Performance ----------
def render_campaign_performance(predicted_cluster):
    cluster_ids = [0, 1, 2, 3]

    names = [TRIBE_NAMES_WRAPPED[i] for i in cluster_ids]
    # ML: Har cluster ka historical response rate (post-clustering analysis se).
    response_rates = [tribe_profiles[i]["response"] for i in cluster_ids]

    colors = ["#ff8c42" if i == predicted_cluster else "#626b7a"
              for i in cluster_ids]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=response_rates, y=names, orientation="h",
        marker_color=colors,
        text=[f"{r:.2f}%" for r in response_rates],
        textposition="outside",
        cliponaxis=False,
        hovertemplate="%{y}<br>Historical Response Rate: %{x:.2f}%<extra></extra>",
    ))

    fig.update_layout(
        title={"text": "Historical Campaign Response",
               "font": {"size": 18, "color": "#ffffff"}},
        height=CHART_H,
        paper_bgcolor=BG, plot_bgcolor=BG,
        font={"color": "#ffffff", "family": "Inter"},
        xaxis={"title": "Response rate (%)", "range": [0, 40],
               "gridcolor": "#292d35", "automargin": True},
        yaxis={"title": "", "autorange": "reversed", "automargin": True},
        margin={"l": 10, "r": 40, "t": 60, "b": 50},
    )

    st.plotly_chart(fig, use_container_width=True,
                    config={"displayModeBar": False})

    st.caption(
        "Orange is the predicted customer's tribe. These are historical "
        "response rates, not a prediction for this customer."
    )


# ---------- Customer Tribe Distribution ----------
def render_tribe_distribution(predicted_cluster):
    cluster_ids = [0, 1, 2, 3]

    names = [TRIBE_NAMES_SHORT[i] for i in cluster_ids]

    # Predicted tribe orange, baaki alag grey shades (taaki slices alag dikhein).
    grey_shades = {0: "#626b7a", 1: "#7a8494", 2: "#4a525f", 3: "#8e97a6"}
    colors = ["#ff8c42" if i == predicted_cluster else grey_shades[i]
              for i in cluster_ids]

    fig = go.Figure(data=[
        go.Pie(
            labels=names,
            values=CLUSTER_SIZES,
            hole=0.62,
            sort=False,
            marker=dict(colors=colors, line=dict(color=BG, width=3)),
            textinfo="percent",
            hovertemplate=(
                "%{label}<br>Customers: %{value}"
                "<br>Dataset Share: %{percent}<extra></extra>"
            ),
        )
    ])

    fig.update_layout(
        title={"text": "Customer Tribe Distribution",
               "font": {"size": 18, "color": "#ffffff"}},
        height=CHART_H,
        paper_bgcolor=BG, plot_bgcolor=BG,
        font={"color": "#ffffff", "family": "Inter"},
        showlegend=True,
        legend={"orientation": "h", "y": -0.05, "x": 0.5,
                "xanchor": "center", "yanchor": "top", "font": {"size": 11}},
        margin={"l": 10, "r": 10, "t": 60, "b": 70},
        annotations=[dict(
            text=f"<b>{sum(CLUSTER_SIZES):,}</b><br>Customers",
            x=0.5, y=0.5, font=dict(size=17, color="#ffffff"),
            showarrow=False,
        )],
    )

    st.plotly_chart(fig, use_container_width=True,
                    config={"displayModeBar": False})

    st.caption(
        "Orange is the predicted customer's tribe. Based on the original "
        "segmentation dataset."
    )


# ---------- Customer Behaviour Radar ----------
def render_customer_radar(profile):
    s = st.session_state

    categories = ["Income", "Spending", "Web Purchases",
                  "Catalog Purchases", "Store Purchases"]

    customer_values = [s.income, s.spending, s.web, s.catalog, s.store]
    tribe_values = [profile["income"], profile["spending"], profile["web"],
                    profile["catalog"], profile["store"]]

    # ML: Fixed reference max se divide karke 0-100 scale par laate hain (min-max jaisa),
    # taaki Income (lakhs) aur purchases (single digit) ek radar par compare ho sakein.
    # min(...,1) outliers ko 100 par cap karta hai. Ye sirf visual comparison ke liye hai,
    # model ka scaling (StandardScaler) alag cheez hai.
    scales = [100000, 2000, 15, 15, 15]

    customer_normalized = [min(v / sc, 1) * 100
                           for v, sc in zip(customer_values, scales)]
    tribe_normalized = [min(v / sc, 1) * 100
                        for v, sc in zip(tribe_values, scales)]

    # Radar polygon band karne ke liye pehla point end me dobara jodte hain.
    categories_closed = categories + [categories[0]]
    customer_normalized.append(customer_normalized[0])
    tribe_normalized.append(tribe_normalized[0])

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=customer_normalized, theta=categories_closed,
        fill="toself", name="Customer",
        line=dict(color="#ff8c42", width=3),
        fillcolor="rgba(255,140,66,0.18)",
        hovertemplate="%{theta}: %{r:.1f}<extra>Customer</extra>",
    ))
    fig.add_trace(go.Scatterpolar(
        r=tribe_normalized, theta=categories_closed,
        fill="toself", name="Tribe Average",
        line=dict(color="#778899", width=3),
        fillcolor="rgba(119,136,153,0.15)",
        hovertemplate="%{theta}: %{r:.1f}<extra>Tribe Average</extra>",
    ))

    fig.update_layout(
        title={"text": "Customer Behaviour Profile",
               "font": {"size": 18, "color": "#ffffff"}},
        height=440,
        paper_bgcolor=BG,
        font={"color": "#ffffff", "family": "Inter"},
        polar=dict(
            bgcolor="#181a20",
            radialaxis=dict(visible=True, range=[0, 100],
                            tickfont=dict(color="#b8bcc5", size=10),
                            gridcolor="#383d47"),
            angularaxis=dict(tickfont=dict(color="#ffffff", size=12),
                             gridcolor="#383d47"),
        ),
        legend=dict(orientation="h", y=-0.08, x=0.5, xanchor="center"),
        margin=dict(l=70, r=70, t=60, b=50),
    )

    st.plotly_chart(fig, use_container_width=True,
                    config={"displayModeBar": False})

    st.caption(
        "Normalized against fixed reference scales for visual comparison. "
        "Not percentages, percentile ranks, or model confidence scores."
    )


# ---------- Main app page ----------
def render_app():
    render_header("About", go_about)

    if not st.session_state.submitted:
        with st.container(key="form_panel"):
            st.subheader("Customer Intelligence")
            st.write(
                "Enter customer details to discover their purchasing behaviour segment.")
            render_form(ncols=4)

    else:
        editing = st.session_state.editing

        st.markdown(
            f"<style>.st-key-edit_form {{ display: {'block' if editing else 'none'}; }}</style>",
            unsafe_allow_html=True,
        )

        with st.container(key="dash_actions"):
            a1, a2, a3 = st.columns([5, 1.1, 1.1], gap="small")
            a1.subheader("Customer Analysis Result")
            a2.button("Close Editor" if editing else "Edit Details",
                      on_click=toggle_edit, key="edit_btn",
                      use_container_width=True)
            a3.button("New Customer", on_click=go_back, key="new_btn",
                      use_container_width=True)

        with st.container(key="edit_form"):
            st.markdown(
                "<span class='edit-title'>Edit Customer Details</span>",
                unsafe_allow_html=True,
            )
            render_form(ncols=4, label="Update Results")

        with st.container(key="dash_panel"):
            try:
                cluster = predict()                   # ML: model se cluster (0-3)
                # ML: cluster number -> tribe naam
                tribe = tribe_names[cluster]
                # ML: us cluster ke historical stats
                profile = tribe_profiles[cluster]
                track_run(cluster)

                top_left, top_right = st.columns([1, 1], gap="large")

                with top_left:
                    st.markdown(
                        f"<p class='dash-kicker'>Customer Tribe Identified "
                        f"&middot; Cluster {cluster}</p>"
                        f"<div class='dash-tribe'>{tribe}</div>",
                        unsafe_allow_html=True,
                    )
                    st.write(profile["description"])

                    render_changes()

                    animated_metrics(profile)

                    st.markdown(
                        f"<div class='dash-reco'><div class='t'>Business Recommendation</div>"
                        f"<div class='d'>{profile['strategy']}</div></div>",
                        unsafe_allow_html=True,
                    )

                with top_right:
                    render_customer_radar(profile)

                st.divider()
                st.subheader("Visual Insights")

                c1, c2, c3 = st.columns(3, gap="large")
                with c1:
                    render_customer_comparison(profile)
                with c2:
                    render_campaign_performance(cluster)
                with c3:
                    render_tribe_distribution(cluster)
                left, center, right = st.columns([1, 2, 1])

                with center:
                    st.markdown(
                        "<div class='center-note'>"
                        "Insights are based on historical cluster averages. "
                        "Response rates describe past behaviour, not guaranteed future responses."
                        "</div>",
                        unsafe_allow_html=True,
                    )

            except Exception as e:
                st.error(f"Prediction Error: {e}")
                st.button("Back", on_click=go_back)


# ---------- Footer ----------
def render_footer():
    st.markdown(
        """
        <hr style="border:none; border-top:1px solid #2a2d36; margin:2.5rem 0 1rem 0;">
        <div class="site-footer" style="text-align:center; width:100%;">
            Built by <b>Pranshu Joshi</b> &nbsp;|&nbsp; B-Tech CSE (AI/ML)
            &nbsp;|&nbsp;
            <a href="https://www.linkedin.com/in/pranshu-joshiiii/"
               target="_blank" rel="noopener noreferrer"
               style="color:#ff8c42; font-weight:600; text-decoration:none;">LinkedIn</a>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------- Router ----------
if st.session_state.page == "about":
    render_about()
else:
    render_app()

render_footer()
