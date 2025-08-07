import streamlit as st
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import plotly.express as px
import geopandas as gpd
import io

st.set_page_config(layout="wide", page_title="Shopping Trends EDA Dashboard", page_icon="🛒")

st.markdown(
    """
    <h1 style='text-align: center; color: #4F8BF9;'>🛍️ Shopping Trends EDA Dashboard</h1>
    <p style='text-align: center; color: #555; font-size: 18px;'>
        Explore customer shopping trends, demographics, and purchase behaviors with interactive visualizations.
    </p>
    """,
    unsafe_allow_html=True,
)

# Load the data
@st.cache_data
def load_data():
    df = pd.read_csv("shopping_trends.csv")
    return df

df = load_data()

st.markdown("---")

# Show dataframe
with st.expander("🔍 View Raw Data"):
    st.dataframe(df, use_container_width=True)

# Info and describe
with st.expander("ℹ️ Show Data Info & Description"):
    buffer = io.StringIO()
    df.info(buf=buffer)
    st.text(buffer.getvalue())
    st.write(df.describe())

st.markdown("---")
st.markdown("## 📊 Outlier Detector")
numeric_cols = ['Age', 'Purchase Amount (USD)', 'Previous Purchases', 'Review Rating']
fig_box, axis = plt.subplots(1, 4, figsize=(18, 7))
fig_box.suptitle('Outlier detector ;p', fontsize=16)
for i, col in enumerate(numeric_cols):
    sns.boxplot(y=col, data=df, ax=axis[i], palette='Set2')
    axis[i].set_title(f'Boxplot of {col}', fontsize=14)
    axis[i].set_xlabel('')
st.pyplot(fig_box)
st.markdown("---")

# Gender distribution pie chart and Age min/max side by side
col1, col2 = st.columns([2, 1])
with col1:
    st.markdown("### 👩‍🦰 Gender Distribution")
    fig_pie = px.pie(df, names='Gender', title="Gender distribution of the customers", color_discrete_sequence=px.colors.sequential.RdBu)
    st.plotly_chart(fig_pie, use_container_width=True)
with col2:
    st.markdown("### 🎂 Age Range")
    st.metric("Max Age", int(df['Age'].max()))
    st.metric("Min Age", int(df['Age'].min()))

st.markdown("---")

# Age distribution histogram
st.markdown("### 📈 Age Distribution")
fig_hist = px.histogram(df, x="Age", nbins=30, title="Distribution of Age", color="Gender", opacity=0.8, color_discrete_sequence=px.colors.sequential.RdBu)
st.plotly_chart(fig_hist, use_container_width=True)

st.markdown("---")

# Average Review Ratings by Category and Average Previous Purchases by Gender side by side
col3, col4 = st.columns(2)
with col3:
    st.markdown("### ⭐ Average Review Ratings by Category")
    Category_ratings = df.groupby('Category')['Review Rating'].mean().reset_index()
    fig_bar1 = px.bar(df, x='Category', y='Review Rating', title='Average Review Ratings by Category',
                 color='Category', text='Review Rating', labels={'Review Rating': 'Average Rating (1-5)'})
    fig_bar1.update_traces(texttemplate='%{text:.2f}', textposition='outside')
    fig_bar1.update_layout(yaxis_range=[0, 5], showlegend=True, xaxis_title="Category", yaxis_title="Average Review Rating")
    st.plotly_chart(fig_bar1, use_container_width=True)
with col4:
    st.markdown("### 🔄 Average Previous Purchases by Gender")
    fig_bar2 = px.bar(df, x='Gender', y='Previous Purchases', title='Average Previous Purchases by Gender',
                 color='Gender', text='Previous Purchases')
    st.plotly_chart(fig_bar2, use_container_width=True)

st.markdown("---")

# Number of Items Purchased by Season and Gender
st.markdown("### 🕒 Number of Items Purchased by Season and Gender")
season_purchases = df.groupby(['Season', 'Gender']).size().reset_index(name='Number of Purchases')
fig_line = px.line(season_purchases, x='Season', y='Number of Purchases', color='Gender',
              title='Number of Items Purchased by Season and Gender', markers=True,
              labels={'Number of Purchases': 'Number of Items Purchased'})
fig_line.update_layout(xaxis_title="Season", yaxis_title="Number of Items Purchased",
                  xaxis={'categoryorder':'array', 'categoryarray':['Winter','Spring','Summer','Fall']})
st.plotly_chart(fig_line, use_container_width=True)

st.markdown("---")

# Clothing Size Distribution: Men vs. Women and Category Popularity by Season side by side
col5, col6 = st.columns(2)
with col5:
    st.markdown("### 👕 Clothing Size Distribution: Men vs. Women")
    size_distribution = df.groupby(['Gender', 'Size']).size().reset_index(name='Count')
    fig_bar3 = px.bar(size_distribution, x='Size', y='Count', color='Gender', barmode='group',
                 title='Clothing Size Distribution: Men vs. Women',
                 labels={'Count': 'Number of Purchases', 'Size': 'Clothing Size'},
                 category_orders={'Size': ['S', 'M', 'L', 'XL']})
    fig_bar3.update_layout(xaxis_title="Clothing Size", yaxis_title="Number of Purchases")
    st.plotly_chart(fig_bar3, use_container_width=True)
with col6:
    st.markdown("### 🏷️ Category Popularity by Season")
    category_season = df.groupby(['Season', 'Category']).size().reset_index(name='Count')
    fig_bar4 = px.bar(category_season, x='Season', y='Count', color='Category',
                 title='Category Popularity by Season', barmode='group',
                 category_orders={'Season': ['Winter', 'Spring', 'Summer', 'Fall']})
    fig_bar4.update_layout(xaxis_title="Season", yaxis_title="Number of Purchases")
    st.plotly_chart(fig_bar4, use_container_width=True)

st.markdown("---")

# Customer Purchases by State (Plotly Choropleth)
st.markdown("### 🗺️ Customer Purchases by State (Plotly)")
state_abbr = {
    'Alabama': 'AL', 'Alaska': 'AK', 'Arizona': 'AZ', 'Arkansas': 'AR',
    'California': 'CA', 'Colorado': 'CO', 'Connecticut': 'CT', 'Delaware': 'DE',
    'Florida': 'FL', 'Georgia': 'GA', 'Hawaii': 'HI', 'Idaho': 'ID',
    'Illinois': 'IL', 'Indiana': 'IN', 'Iowa': 'IA', 'Kansas': 'KS',
    'Kentucky': 'KY', 'Louisiana': 'LA', 'Maine': 'ME', 'Maryland': 'MD',
    'Massachusetts': 'MA', 'Michigan': 'MI', 'Minnesota': 'MN', 'Mississippi': 'MS',
    'Missouri': 'MO', 'Montana': 'MT', 'Nebraska': 'NE', 'Nevada': 'NV',
    'New Hampshire': 'NH', 'New Jersey': 'NJ', 'New Mexico': 'NM', 'New York': 'NY',
    'North Carolina': 'NC', 'North Dakota': 'ND', 'Ohio': 'OH', 'Oklahoma': 'OK',
    'Oregon': 'OR', 'Pennsylvania': 'PA', 'Rhode Island': 'RI', 'South Carolina': 'SC',
    'South Dakota': 'SD', 'Tennessee': 'TN', 'Texas': 'TX', 'Utah': 'UT',
    'Vermont': 'VT', 'Virginia': 'VA', 'Washington': 'WA', 'West Virginia': 'WV',
    'Wisconsin': 'WI', 'Wyoming': 'WY'
}
df['State_Abbr'] = df['Location'].map(state_abbr)
state_counts = df['State_Abbr'].value_counts().reset_index()
state_counts.columns = ['State', 'Purchases']
fig_choropleth = px.choropleth(state_counts, locations='State', locationmode='USA-states', color='Purchases',
                    scope="usa", color_continuous_scale='reds',
                    range_color=[state_counts['Purchases'].min(), state_counts['Purchases'].max()],
                    title='Customer Purchases by State (Hover for Details)')
fig_choropleth.update_layout(margin={"r":0,"t":30,"l":0,"b":0}, geo=dict(bgcolor='rgba(0,0,0,0)'))
st.plotly_chart(fig_choropleth, use_container_width=True)

st.markdown("---")

# Subscription Status Pie and Subscription Status by Purchase Frequency side by side
col7, col8 = st.columns(2)
with col7:
    st.markdown("### 📝 Subscription Status Distribution")
    fig_pie2 = px.pie(df, names='Subscription Status', title="Subscription Status of customers distribution", hole=0.7)
    st.plotly_chart(fig_pie2, use_container_width=True)
with col8:
    st.markdown("### 📦 Subscription Status by Purchase Frequency")
    subscription_freq = pd.crosstab(index=df['Frequency of Purchases'], columns=df['Subscription Status'], normalize='index').reset_index()
    plot_data = subscription_freq.melt(id_vars='Frequency of Purchases', value_name='Percentage', var_name='Subscription')
    fig_bar5 = px.bar(plot_data, x='Frequency of Purchases', y='Percentage', color='Subscription',
                 title='Subscription Status by Purchase Frequency',
                 labels={'Percentage': 'Percentage of Customers'}, text_auto='.1%', barmode='stack')
    fig_bar5.update_layout(yaxis_tickformat=',.0%', uniformtext_minsize=8, uniformtext_mode='hide',
                      xaxis={'categoryorder':'total descending'})
    st.plotly_chart(fig_bar5, use_container_width=True)

st.markdown("---")

# Purchase Amount Distribution by Category (Seaborn Boxplot)
st.markdown("### 💰 Purchase Amount Distribution by Category")
fig_box2, ax2 = plt.subplots(figsize=(14, 7))
sns.boxplot(data=df, x='Category', y='Purchase Amount (USD)', palette='magma', ax=ax2)
ax2.set_title('Purchase Amount Distribution by Category')
plt.xticks(rotation=45)
st.pyplot(fig_box2)

# Subscription Status by Purchase Frequency (Seaborn Countplot)
st.markdown("### 📦 Subscription Status by Purchase Frequency (Countplot)")
fig_count, ax3 = plt.subplots(figsize=(10,6))
sns.countplot(data=df, x='Frequency of Purchases', hue='Subscription Status', ax=ax3)
ax3.set_title('Subscription Status by Purchase Frequency')
plt.xticks(rotation=45)
st.pyplot(fig_count)

# Age Distribution by Gender (Seaborn Histplot)
st.markdown("### 👵 Age Distribution by Gender")
fig_hist2, ax4 = plt.subplots(figsize=(10, 6))
sns.histplot(data=df, x='Age', hue='Gender', element='step', bins=20, palette=['#1f77b4', '#ff7f0e'], ax=ax4)
ax4.set_title('Age Distribution by Gender')
st.pyplot(fig_hist2)

# Payment Method Preferences (Bar)
st.markdown("### 💳 Payment Method Preferences")
fig_bar6, ax5 = plt.subplots(figsize=(10, 6))
df['Payment Method'].value_counts().plot(kind='bar', color=sns.color_palette('pastel'), ax=ax5)
ax5.set_title('Payment Method Preferences')
ax5.set_ylabel('Count')
plt.xticks(rotation=45)
st.pyplot(fig_bar6)

# Customer Purchases by State (Geopandas Choropleth)
st.markdown("### 🗺️ Customer Purchases by State (Geopandas)")
try:
    states = gpd.read_file('https://raw.githubusercontent.com/PublicaMundi/MappingAPI/master/data/geojson/us-states.json')
    state_counts2 = df['Location'].value_counts().reset_index()
    state_counts2.columns = ['name', 'count']
    merged = states.merge(state_counts2, on='name', how='left')
    fig_geo, ax6 = plt.subplots(figsize=(16, 8))
    merged.plot(column='count', cmap='Blues', linewidth=0.8, ax=ax6, edgecolor='0.8', legend=True, missing_kwds={'color': 'lightgrey'})
    ax6.set_title('Customer Purchases by State', fontsize=16)
    ax6.axis('off')
    st.pyplot(fig_geo)
except Exception as e:
    st.warning(f"Geopandas plot could not be rendered: {e}")

# Purchases by Season (Bar)
st.markdown("### 🌦️ Purchases by Season")
fig_bar7, ax7 = plt.subplots(figsize=(10, 6))
df['Season'].value_counts().plot(kind='bar', color='salmon', ax=ax7)
ax7.set_title('Purchases by Season')
ax7.set_xlabel('Season')
ax7.set_ylabel('Number of Purchases')
plt.xticks(rotation=0)
plt.grid(axis='y', linestyle='--', alpha=0.7)
st.pyplot(fig_bar7)

# Review Rating Distribution (Boxplot)
st.markdown("### ⭐ Review Rating Distribution")
fig_box3, ax8 = plt.subplots(figsize=(10, 6))
ax8.boxplot(df['Review Rating'], vert=False, patch_artist=True, boxprops=dict(facecolor='lightblue'))
ax8.set_title('Review Rating Distribution')
ax8.set_xlabel('Rating')
ax8.set_yticks([])
plt.grid(axis='x', linestyle='--', alpha=0.7)
st.pyplot(fig_box3)

# Shipping Type Distribution (Horizontal Bar)
st.markdown("### 🚚 Shipping Type Distribution")
shipping_counts = df['Shipping Type'].value_counts()
fig_bar8, ax9 = plt.subplots(figsize=(10, 6))
shipping_counts.plot(kind='barh', color='teal', ax=ax9)
ax9.set_title('Shipping Type Distribution')
ax9.set_xlabel('Count')
ax9.set_ylabel('Shipping Type')
plt.grid(axis='x', linestyle='--', alpha=0.7)
st.pyplot(fig_bar8)

st.markdown("---")
st.markdown(
    "<p style='text-align: center; color: #888;'>Did my best there <3 </p>",
    unsafe_allow_html=True,
)