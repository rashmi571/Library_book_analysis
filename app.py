
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Book Inventory Dashboard",
    page_icon="📚",
    layout="wide"
)

# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #FFFFFF;
    color: #0F2147;
}

[data-testid="stSidebar"] {
    background-color: #EEF4FF;
}

.main-title {
    color: #0F2147;
    font-size: 32px;
    font-weight: 750;
}

.subtitle {
    color: #64748B;
    font-size: 15px;
}

.kpi-card {
    background-color: #EEF4FF;
    padding: 22px;
    border-radius: 14px;
    border: 1px solid #DCE8FF;
    box-shadow: 0 3px 12px rgba(30, 94, 255, 0.07);
}

.kpi-title {
    color: #64748B;
    font-size: 14px;
    font-weight: 600;
}

.kpi-value {
    color: #0F2147;
    font-size: 26px;
    font-weight: 750;
    margin-top: 8px;
}

h1, h2, h3 {
    color: #0F2147;
}

div.stButton > button {
    background-color: #1E5EFF;
    color: white;
    border-radius: 8px;
    border: none;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# REQUIRED COLUMNS
# ==========================================

REQUIRED_COLUMNS = [
    "book_name",
    "author",
    "category",
    "price",
    "copies"
]


# ==========================================
# LOAD DATA
# ==========================================

@st.cache_data
def load_data(file):
    df = pd.read_csv(file)

    # Remove spaces from column names
    df.columns = df.columns.str.strip()

    # Check required columns
    missing_columns = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            "Missing columns: " +
            ", ".join(missing_columns)
        )

    # Clean text columns
    for col in ["book_name", "author", "category"]:
        df[col] = df[col].fillna("").astype(str).str.strip()

    # Convert numeric columns safely
    df["price"] = pd.to_numeric(
        df["price"], errors="coerce"
    )

    df["copies"] = pd.to_numeric(
        df["copies"], errors="coerce"
    )

    # Handle missing numeric values
    df["price"] = df["price"].fillna(0)
    df["copies"] = df["copies"].fillna(0)

    # Calculate inventory value
    df["inventory_value"] = (
        df["price"] * df["copies"]
    )

    return df


# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("📚 Dashboard Filters")

uploaded_file = st.sidebar.file_uploader(
    "Upload your CSV file",
    type=["csv"]
)

try:
    if uploaded_file is not None:
        df = load_data(uploaded_file)
    else:
        df = load_data("book.csv")

except FileNotFoundError:
    st.error(
        "book.csv was not found. Please add book.csv "
        "to your project folder or upload a CSV."
    )
    st.stop()

except (ValueError, pd.errors.ParserError) as e:
    st.error(f"Unable to load data: {e}")
    st.stop()

except Exception as e:
    st.error(f"Something went wrong: {e}")
    st.stop()

if df.empty:
    st.warning("The uploaded CSV contains no books.")
    st.stop()


# ==========================================
# FILTERS
# ==========================================

st.sidebar.subheader("Filter Books")

categories = sorted(
    df["category"].unique().tolist()
)

selected_categories = st.sidebar.multiselect(
    "Select Category",
    categories,
    default=categories
)

book_search = st.sidebar.text_input(
    "Search Book Name"
)

author_search = st.sidebar.text_input(
    "Search Author"
)

min_price = float(df["price"].min())
max_price = float(df["price"].max())

if min_price == max_price:
    price_range = (min_price, max_price)
else:
    price_range = st.sidebar.slider(
        "Price Range (₹)",
        min_value=min_price,
        max_value=max_price,
        value=(min_price, max_price)
    )


# ==========================================
# APPLY ALL FILTERS
# ==========================================

filtered_df = df[
    df["category"].isin(selected_categories)
]

filtered_df = filtered_df[
    filtered_df["book_name"].str.contains(
        book_search,
        case=False,
        na=False,
        regex=False
    )
]

filtered_df = filtered_df[
    filtered_df["author"].str.contains(
        author_search,
        case=False,
        na=False,
        regex=False
    )
]

filtered_df = filtered_df[
    filtered_df["price"].between(
        price_range[0],
        price_range[1]
    )
]


# ==========================================
# HEADER
# ==========================================

st.markdown(
    '<div class="main-title">📚 Book Inventory Dashboard</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Monitor your books, stock levels, pricing and inventory value.'
    '</div>',
    unsafe_allow_html=True
)

st.write("")


# ==========================================
# KPI CALCULATIONS
# ==========================================

total_titles = len(filtered_df)

total_copies = filtered_df["copies"].sum()

average_price = (
    filtered_df["price"].mean()
    if not filtered_df.empty else 0
)

total_inventory = filtered_df["inventory_value"].sum()


# ==========================================
# KPI CARDS
# ==========================================

col1, col2, col3, col4 = st.columns(4)


def show_kpi(column, title, value):
    with column:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-title">{title}</div>
                <div class="kpi-value">{value}</div>
            </div>
            """,
            unsafe_allow_html=True
        )


show_kpi(col1, "Total Titles", f"{total_titles:,}")

show_kpi(col2, "Total Copies", f"{total_copies:,.0f}")

show_kpi(col3, "Average Price", f"₹{average_price:,.2f}")

show_kpi(col4, "Inventory Value", f"₹{total_inventory:,.2f}")


st.write("")


# ==========================================
# CHECK FILTER RESULTS
# ==========================================

if filtered_df.empty:

    st.warning(
        "No books match your selected filters. "
        "Try changing the filters."
    )
    st.stop()


# ==========================================
# TABS
# ==========================================

tab1, tab2, tab3 = st.tabs([
    "📖 Books",
    "📊 Charts",
    "📋 Data Summary"
])


# ==========================================
# TAB 1: BOOKS
# ==========================================

with tab1:

    st.subheader("Book Inventory")

    sort_option = st.selectbox(
        "Sort books by price",
        ["High to Low", "Low to High"]
    )

    ascending = sort_option == "Low to High"

    sort_df = filtered_df.sort_values(
        by="price",
        ascending=ascending
    )

    st.dataframe(
        sort_df,
        use_container_width=True,
        hide_index=True
    )

    # Download filtered data
    csv_data = sort_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="⬇ Download Books CSV",
        data=csv_data,
        file_name="filtered_books.csv",
        mime="text/csv"
    )


# ==========================================
# TAB 2: CHARTS
# ==========================================

with tab2:

    st.subheader("Inventory Analytics")

    # Books per category
    category_books = (
        filtered_df.groupby("category")
        .size()
        .reset_index(name="total_books")
    )

    fig1 = px.bar(
        category_books,
        x="category",
        y="total_books",
        title="Number of Books per Category",
        color="total_books",
        color_continuous_scale=["#BFD4FF", "#1E5EFF"]
    )

    fig1.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        font_color="#0F2147",
        showlegend=False
    )

    st.plotly_chart(
        fig1,
        use_container_width=True
    )

    # Copies per category
    category_copies = (
        filtered_df.groupby("category", as_index=False)
        ["copies"].sum()
    )

    fig2 = px.bar(
        category_copies,
        x="category",
        y="copies",
        title="Total Copies per Category",
        color="copies",
        color_continuous_scale=["#C9DCFF", "#1749CC"]
    )

    fig2.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        font_color="#0F2147",
        showlegend=False
    )

    st.plotly_chart(
        fig2,
        use_container_width=True
    )

    # Inventory value per category
    category_value = (
        filtered_df.groupby("category", as_index=False)
        ["inventory_value"].sum()
    )

    fig3 = px.bar(
        category_value,
        x="category",
        y="inventory_value",
        title="Inventory Value per Category",
        color="inventory_value",
        color_continuous_scale=["#D6E4FF", "#0B3FAE"]
    )

    fig3.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        font_color="#0F2147",
        showlegend=False
    )

    st.plotly_chart(
        fig3,
        use_container_width=True
    )


# ==========================================
# TAB 3: DATA SUMMARY
# ==========================================

with tab3:

    st.subheader("Data Overview")

    st.markdown("### First 5 Rows")
    st.dataframe(
        filtered_df.head(),
        use_container_width=True
    )

    st.markdown("### Last 5 Rows")
    st.dataframe(
        filtered_df.tail(),
        use_container_width=True
    )

    st.markdown("### Statistical Description")
    st.dataframe(
        filtered_df.describe(),
        use_container_width=True
    )

    st.markdown("### Dataset Shape")

    shape_col1, shape_col2 = st.columns(2)

    shape_col1.metric(
        "Rows",
        filtered_df.shape[0]
    )

    shape_col2.metric(
        "Columns",
        filtered_df.shape[1]
    )

    st.markdown("### Column Data Types")

    dtype_df = pd.DataFrame({
        "Column": filtered_df.columns,
        "Data Type": filtered_df.dtypes.astype(str).values
    })

    st.dataframe(
        dtype_df,
        use_container_width=True,
        hide_index=True
    )

    st.markdown("### Missing Values")

    missing_df = pd.DataFrame({
        "Column": filtered_df.columns,
        "Missing Values": filtered_df.isnull().sum().values
    })

    st.dataframe(
        missing_df,
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# FOOTER
# ==========================================

st.markdown("---")

st.caption(
    "Book Inventory Dashboard | Built with Python, "
    "Streamlit, Pandas and Plotly"
)
