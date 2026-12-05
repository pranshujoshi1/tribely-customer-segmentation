import json

import joblib
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="TRIBELY", layout="wide")

GITHUB_URL = "https://github.com/pranshujoshi1/tribely-customer-segmentation"

# ---------- State ----------
_DEFAULTS = {
    "page": "app",        # "app" ya "about"
    "submitted": False,
    "run_id": 0,
    "last_run": 0,
    "prev_metrics": None,
    "curr_metrics": None,
    "saved_inputs": {},   # About page se wapas aane par form values bachane ke liye
}
for _k, _v in _DEFAULTS.items():
    if _k not in st.session_state:
        st.session_state[_k] = _v

FORM_KEYS = [
    "income", "age", "recency", "education", "living_with", "total_children",
    "deals", "web", "catalog", "store", "visits", "spending", "complain", "tenure",
]


def go_results():
    st.session_state.submitted = True
    st.session_state.run_id += 1


def go_back():
    st.session_state.submitted = False


def go_about():
    # form ki current values save karo (widgets hide hone par Streamlit unhe bhool jata hai)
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

.block-container {
    max-width: 1400px;
    padding-top: 1.5rem;
    padding-bottom: 4rem;
}

/* brand header */
.brand-title {
    font-family: 'Poppins', sans-serif;
    font-weight: 800;
    font-size: 3rem;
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
    font-size: 1.05rem;
    letter-spacing: 1px;
    color: #ffffff;
    text-align: center;
    margin: 0.2rem 0 1.2rem 0;
}

/* text + line spacing */
h1, h2, h3, h4 { color: #ffffff; line-height: 1.3; margin: 0; padding: 0.2rem 0; }
p, label, span { line-height: 1.5; }

/* even spacing between elements */
[data-testid="stVerticalBlock"] { gap: 0.8rem; }

/* labels and inputs */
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
.st-key-left_panel  { animation: slideToLeft 0.8s cubic-bezier(.22,.8,.3,1); }
.st-key-right_panel { animation: slideFromRight 0.9s ease-out 0.2s both; }
.st-key-form_panel  { animation: fadeIn 0.6s ease-out; }
.st-key-about_panel {
    animation: fadeIn 0.6s ease-out;
    padding-bottom: 3rem;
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
.stat-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 14px;
}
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

/* ---------- Mobile ---------- */
@media (max-width: 768px) {
    .block-container {
    padding-left: 1rem;
    padding-right: 1rem;
    padding-top: 3rem;
    padding-bottom: 4rem;
}
    .brand-title { font-size: 2rem; letter-spacing: 3px; }
    .brand-tagline { font-size: 0.85rem; letter-spacing: 0.5px; margin-bottom: 0.8rem; }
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

    div[data-testid="stHorizontalBlock"] > div:has(.st-key-right_panel) { order: -1; }

    .st-key-left_panel, .st-key-right_panel { animation: fadeIn 0.6s ease-out; }

    /* about page */
    .stat-grid { grid-template-columns: repeat(2, 1fr); }
    .two-col { grid-template-columns: 1fr; }
    .about-hero { font-size: 0.95rem; }
    .about-h { font-size: 1.15rem; }
    .stat .num { font-size: 1.5rem; }
    .arrow { display: none; }
}
</style>
""", unsafe_allow_html=True)


def render_header(button_label, callback):
    """Top-left nav button + centered brand."""
    nav_l, nav_c, nav_r = st.columns([1.2, 2, 1.2])
    with nav_l:
        st.button(button_label, on_click=callback,
                  key="nav_btn", use_container_width=True)
        if GITHUB_URL:
            st.link_button("View on GitHub", GITHUB_URL,
                           use_container_width=True)
    with nav_c:
        st.markdown(
            "<div class='brand-title'>TRIBELY</div>"
            "<div class='brand-tagline'>Every customer belongs to a tribe.</div>",
            unsafe_allow_html=True
        )


# ---------- About page ----------
def render_about():
    render_header("← Back to App", go_app)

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
            "<div class='stat'><div class='num'>17</div><div class='lbl'>Input features</div></div>"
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
            "<li>Interactive cluster visualisations</li>"
            "<li>Cluster stability checks and other algorithms</li>"
            "<li>Retention and loyalty insights</li>"
            "</ul></div>"
            "</div>",
            unsafe_allow_html=True
        )


# ---------- Load model ----------
@st.cache_resource
def load_model():
    return joblib.load("tribely_model.pkl")


artifacts = load_model()
scaler = artifacts["scaler"]
pca = artifacts["pca"]
knn = artifacts["knn"]
ohe = artifacts["ohe"]
feature_columns = artifacts["feature_columns"]

tribe_names = {
    0: "Value-Conscious Browsers",
    1: "Campaign-Responsive Premium Shoppers",
    2: "Low-Spending Explorers",
    3: "Premium Multichannel Shoppers",
}

tribe_profiles = {
    0: {"income": 39788.60, "spending": 230.37, "web": 3.17, "store": 4.20, "response": 8.99,
        "description": "Customers with relatively lower spending and frequent website visits.",
        "strategy": "Consider affordable offers, discounts and personalized product recommendations."},
    1: {"income": 68801.12, "spending": 1124.11, "web": 5.71, "store": 8.20, "response": 30.85,
        "description": "High-value customers with strong purchasing activity across multiple channels.",
        "strategy": "Consider personalized campaigns, loyalty rewards and premium product recommendations."},
    2: {"income": 36037.70, "spending": 139.02, "web": 2.53, "store": 3.44, "response": 13.83,
        "description": "Customers with relatively low purchasing activity and frequent website visits.",
        "strategy": "Consider product discovery campaigns and introductory offers."},
    3: {"income": 72010.37, "spending": 1208.58, "web": 5.61, "store": 8.48, "response": 14.23,
        "description": "High-spending customers who actively purchase through multiple shopping channels.",
        "strategy": "Consider premium recommendations, exclusive collections and loyalty benefits."},
}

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


def render_form(ncols):
    saved = st.session_state.saved_inputs
    with st.form("customer_form"):
        cols = st.columns(ncols)
        for i, (kind, label, key, kw) in enumerate(FIELDS):
            kw = dict(kw)
            # About page se wapas aane par pichli values restore karo
            if key in saved and key not in st.session_state:
                if kind == "num":
                    kw["value"] = saved[key]
                elif saved[key] in kw["options"]:
                    kw["index"] = kw["options"].index(saved[key])
            with cols[i % ncols]:
                if kind == "num":
                    st.number_input(label, key=key, **kw)
                else:
                    st.selectbox(label, key=key, **kw)
        st.form_submit_button(
            "Discover Customer Tribe",
            use_container_width=True,
            on_click=go_results,
        )


def predict():
    s = st.session_state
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
    customer_df = pd.DataFrame([customer_data])
    cat_cols = ["Education", "Living_With"]

    encoded = ohe.transform(customer_df[cat_cols])
    if hasattr(encoded, "toarray"):
        encoded = encoded.toarray()
    encoded_df = pd.DataFrame(
        encoded, columns=ohe.get_feature_names_out(cat_cols))

    processed = pd.concat(
        [customer_df.drop(columns=cat_cols).reset_index(drop=True),
         encoded_df.reset_index(drop=True)],
        axis=1,
    )[feature_columns]

    pca_customer = pca.transform(scaler.transform(processed))
    return int(knn.predict(pca_customer)[0])


# ---------- Animated metrics (old value -> new value) ----------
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

// mobile: scroll to the result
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
    ("income",   "Customer Income",     "₹", "",  0, "income"),
    ("spending", "Customer Spending",   "₹", "",  0, "spending"),
    ("response", "Historical Tribe Response Rate", "",  "%", 2, None),
    ("web",      "Web Purchases",       "",  "",  0, "web"),
    ("store",    "Store Purchases",     "",  "",  0, "store"),
]


def animated_metrics(profile):
    s = st.session_state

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
            "from": float(prev.get(key, 0)),
            "to": float(curr[key]),
        })

    html = (METRICS_HTML
            .replace("__DATA__", json.dumps(items))
            .replace("__RUN__", str(s.run_id)))
    components.html(html, height=230)


# ---------- Main app page ----------
def render_app():
    render_header("About this Project", go_about)

    if not st.session_state.submitted:
        # STATE 1: full-width form
        with st.container(key="form_panel"):
            st.subheader("Customer Intelligence")
            st.write(
                "Enter customer details to discover their purchasing behaviour segment.")
            render_form(ncols=4)

    else:
        # STATE 2: form left, result right
        left, right = st.columns([1.1, 0.9], gap="large")

        with left:
            with st.container(key="left_panel"):
                st.subheader("Customer Intelligence")
                render_form(ncols=3)

        with right:
            with st.container(key="right_panel"):
                try:
                    cluster = predict()
                    tribe = tribe_names[cluster]
                    profile = tribe_profiles[cluster]

                    head, new_btn = st.columns([2, 1])
                    head.subheader("Customer Analysis Result")
                    new_btn.button("New Customer", on_click=go_back,
                                   use_container_width=True)

                    st.success("Customer Tribe Identified")

                    st.subheader(tribe)
                    st.caption(f"Cluster {cluster}")
                    st.write(profile["description"])

                    animated_metrics(profile)

                    st.markdown("**Business Recommendation**")
                    st.write(profile["strategy"])

                    st.caption(
                        "Insights are based on historical cluster averages. "
                        "Response rates describe past behaviour, not guaranteed future responses."
                    )

                except Exception as e:
                    st.error(f"Prediction Error: {e}")
                    st.button("Back", on_click=go_back)


# ---------- Router ----------
if st.session_state.page == "about":
    render_about()
else:
    render_app()
