import joblib
import pandas as pd
import streamlit as st

st.set_page_config(page_title="TRIBELY", layout="wide")

# ---------- State ----------
if "submitted" not in st.session_state:
    st.session_state.submitted = False


def go_results():
    st.session_state.submitted = True


def go_back():
    st.session_state.submitted = False


# ---------- CSS ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@500;600&family=Poppins:wght@600;700;800&display=swap');

.stApp { background-color: #101114; color: white; }
header[data-testid="stHeader"] { background: transparent; }

.block-container {
    max-width: 1400px;
    padding-top: 1.5rem;
    padding-bottom: 1rem;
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

/* metrics */
[data-testid="stMetricLabel"] p { font-size: 0.85rem; line-height: 1.4; }
[data-testid="stMetricValue"] { font-size: 1.5rem; line-height: 1.4; }

/* simple orange buttons */
div.stButton > button,
div[data-testid="stFormSubmitButton"] > button {
    background-color: #ff8c42;
    color: white;
    border: none;
    border-radius: 6px;
    padding: 0.5rem 1.5rem;
    font-weight: 600;
}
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
</style>
""", unsafe_allow_html=True)

# ---------- Header ----------
st.markdown(
    "<div class='brand-title'>TRIBELY</div>"
    "<div class='brand-tagline'>Every customer belongs to a tribe.</div>",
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
    3: "Premium Multichannel Shoppers"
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
    ("sel", "Education", "education", dict(options=[
     "Undergraduate", "Graduate", "Postgraduate"], index=1)),
    ("sel", "Living With", "living_with", dict(
        options=["Alone", "Partner"], index=1)),
    ("num", "Total Children", "total_children", dict(min_value=0, value=0)),
    ("num", "Deal Purchases", "deals", dict(min_value=0, value=2)),
    ("num", "Web Purchases", "web", dict(min_value=0, value=5)),
    ("num", "Catalog Purchases", "catalog", dict(min_value=0, value=4)),
    ("num", "Store Purchases", "store", dict(min_value=0, value=7)),
    ("num", "Web Visits Per Month", "visits", dict(min_value=0, value=4)),
    ("num", "Total Spending", "spending", dict(min_value=0, value=1200)),
    ("sel", "Customer Complaint", "complain", dict(options=[0, 1])),
    ("num", "Customer Tenure (Days)", "tenure", dict(min_value=0, value=500)),
]


def render_form(ncols):
    with st.form("customer_form"):
        cols = st.columns(ncols)
        for i, (kind, label, key, kw) in enumerate(FIELDS):
            with cols[i % ncols]:
                if kind == "num":
                    st.number_input(label, key=key, **kw)
                else:
                    st.selectbox(label, key=key, **kw)
        st.form_submit_button(
            "Discover Customer Tribe",
            use_container_width=True,
            on_click=go_results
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
        axis=1
    )[feature_columns]

    pca_customer = pca.transform(scaler.transform(processed))
    return int(knn.predict(pca_customer)[0])


# ---------- Layout ----------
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

                head, new_btn = st.columns([3, 1])
                head.subheader("Customer Analysis Result")
                new_btn.button("New Customer", on_click=go_back,
                               use_container_width=True)

                st.success("Customer Tribe Identified")

                st.subheader(tribe)
                st.caption(f"Cluster {cluster}")
                st.write(profile["description"])

                m1, m2, m3 = st.columns(3)
                m1.metric("Avg Income", f"₹{profile['income']:,.0f}")
                m2.metric("Avg Spending", f"₹{profile['spending']:,.0f}")
                m3.metric("Response Rate", f"{profile['response']}%")

                m4, m5, _ = st.columns(3)
                m4.metric("Avg Web Purchases", profile["web"])
                m5.metric("Avg Store Purchases", profile["store"])

                st.markdown("**Business Recommendation**")
                st.write(profile["strategy"])

                st.caption(
                    "Insights are based on historical cluster averages. "
                    "Response rates describe past behaviour, not guaranteed future responses."
                )

            except Exception as e:
                st.error(f"Prediction Error: {e}")
                st.button("Back", on_click=go_back)
