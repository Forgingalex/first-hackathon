import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.ensemble import RandomForestRegressor, IsolationForest
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_absolute_error
from sklearn.preprocessing import StandardScaler
import warnings
warnings.filterwarnings('ignore')

plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['font.size'] = 10

data_file = "10Alytics Hackathon- Fiscal Data.xlsx"
df_raw = pd.read_excel(data_file, sheet_name='Data')

df = df_raw.copy()
df['year'] = pd.to_datetime(df['Time'], errors='coerce').dt.year
df = df[df['year'].notna()].copy()
df['year'] = df['year'].astype(int)
df['Amount'] = pd.to_numeric(df['Amount'], errors='coerce')

indicator_mapping = {
    'Budget Deficit/Surplus': 'budget_balance',
    'Capital Expenditure': 'capital_expenditure',
    'Health Expenditure': 'health_expenditure',
    'Nominal GDP': 'nominal_gdp',
    'Real GDP': 'real_gdp',
    'Inflation Rate': 'inflation',
    'Inflation Rate ': 'inflation',
    'Consumer Price Index (CPI)': 'cpi',
    'Value Added Tax (VAT)': 'vat_revenue',
    'Exports': 'exports',
    'Imports': 'imports',
    'Unemployment Rate': 'unemployment',
    'Government Debt': 'government_debt',
    'Population': 'population',
    'Revenue': 'revenue',
    'Expenditure': 'total_expenditure',
    'Tax Revenue': 'tax_revenue',
    'GDP Growth Rate': 'gdp_growth',
    'Interest Rate': 'interest_rate',
    'Food Inflation': 'food_inflation',
    'Food Inflation YoY': 'food_inflation_yoy',
    'Labour Force': 'labour_force',
    'Defence Expenditure': 'defence_expenditure',
    'Education Expenditure': 'education_expenditure'
}

df['indicator_clean'] = df['Indicator'].map(indicator_mapping)
df = df[df['indicator_clean'].notna()].copy()

country_code_map = df[['Country', 'Country Code']].drop_duplicates().set_index('Country')['Country Code'].to_dict()
df['country_code'] = df['Country'].map(country_code_map)

df_pivot = df.pivot_table(
    index=['Country', 'country_code', 'year'],
    columns='indicator_clean',
    values='Amount',
    aggfunc='first'
).reset_index()

for col in df_pivot.columns:
    if col not in ['Country', 'country_code', 'year']:
        if df_pivot[col].dtype in ['float64', 'int64']:
            df_pivot[col] = df_pivot.groupby('Country')[col].transform(
                lambda x: x.ffill().bfill().fillna(x.median())
            )

df_pivot = df_pivot.sort_values(['Country', 'year']).reset_index(drop=True)

print("1) Dataframe Shape:")
print(f"   {df_pivot.shape[0]} rows × {df_pivot.shape[1]} columns\n")

print("2) First 10 Rows:")
print(df_pivot.head(10).to_string())
print("\n")

print("3) Indicator Column Names:")
indicator_cols = [col for col in df_pivot.columns if col not in ['Country', 'country_code', 'year']]
for i, col in enumerate(indicator_cols, 1):
    print(f"   {i:2d}. {col}")

print("\n" + "="*80)
print("CREATING DERIVED INDICATORS")
print("="*80 + "\n")

derived_indicators = []

if 'government_debt' in df_pivot.columns and 'nominal_gdp' in df_pivot.columns:
    df_pivot['debt_to_gdp_ratio'] = df_pivot['government_debt'] / df_pivot['nominal_gdp']
    derived_indicators.append('debt_to_gdp_ratio')

if 'budget_balance' in df_pivot.columns and 'nominal_gdp' in df_pivot.columns:
    df_pivot['budget_balance_ratio'] = df_pivot['budget_balance'] / df_pivot['nominal_gdp']
    derived_indicators.append('budget_balance_ratio')

if 'capital_expenditure' in df_pivot.columns and 'total_expenditure' in df_pivot.columns:
    df_pivot['capital_expenditure_share'] = df_pivot['capital_expenditure'] / df_pivot['total_expenditure']
    derived_indicators.append('capital_expenditure_share')

if 'health_expenditure' in df_pivot.columns and 'population' in df_pivot.columns:
    df_pivot['health_expenditure_per_capita'] = df_pivot['health_expenditure'] / df_pivot['population']
    derived_indicators.append('health_expenditure_per_capita')

if 'exports' in df_pivot.columns and 'imports' in df_pivot.columns and 'nominal_gdp' in df_pivot.columns:
    df_pivot['trade_openness'] = (df_pivot['exports'] + df_pivot['imports']) / df_pivot['nominal_gdp']
    derived_indicators.append('trade_openness')

if 'tax_revenue' in df_pivot.columns and 'nominal_gdp' in df_pivot.columns:
    df_pivot['tax_effort'] = df_pivot['tax_revenue'] / df_pivot['nominal_gdp']
    derived_indicators.append('tax_effort')

if 'real_gdp' in df_pivot.columns and 'population' in df_pivot.columns:
    df_pivot['real_gdp_per_capita'] = df_pivot['real_gdp'] / df_pivot['population']
    derived_indicators.append('real_gdp_per_capita')

for col in derived_indicators:
    df_pivot[col] = df_pivot[col].replace([np.inf, -np.inf], np.nan)
    df_pivot[col] = df_pivot.groupby('Country')[col].transform(
        lambda x: x.fillna(x.median())
    )

print("1) Updated Dataframe Shape:")
print(f"   {df_pivot.shape[0]} rows × {df_pivot.shape[1]} columns\n")

print("2) Derived Indicator Columns:")
for i, col in enumerate(derived_indicators, 1):
    print(f"   {i}. {col}")
print("\n")

print("3) First 10 Rows (with derived indicators):")
display_cols = ['Country', 'country_code', 'year'] + derived_indicators
print(df_pivot[display_cols].head(10).to_string())

print("\n" + "="*80)
print("GENERATING VISUALIZATIONS")
print("="*80 + "\n")

africa_avg = df_pivot.groupby('year').agg({
    'debt_to_gdp_ratio': 'mean',
    'budget_balance_ratio': 'mean',
    'inflation': 'mean',
    'capital_expenditure_share': 'mean'
}).reset_index()

nigeria_data = df_pivot[df_pivot['Country'] == 'Nigeria'].copy()

fig, axes = plt.subplots(2, 2, figsize=(16, 12))
fig.suptitle('Nigeria vs African Average: Key Fiscal Indicators', fontsize=16, fontweight='bold', y=0.995)

indicators_compare = [
    ('debt_to_gdp_ratio', 'Debt-to-GDP Ratio', axes[0, 0]),
    ('budget_balance_ratio', 'Budget Balance Ratio', axes[0, 1]),
    ('inflation', 'Inflation Rate (%)', axes[1, 0]),
    ('capital_expenditure_share', 'Capital Expenditure Share', axes[1, 1])
]

for indicator, title, ax in indicators_compare:
    if indicator in nigeria_data.columns and indicator in africa_avg.columns:
        nigeria_clean = nigeria_data[['year', indicator]].dropna()
        africa_clean = africa_avg[['year', indicator]].dropna()
        
        if len(nigeria_clean) > 0:
            ax.plot(nigeria_clean['year'], nigeria_clean[indicator], 
                   marker='o', linewidth=3, markersize=5, label='Nigeria', color='#1f77b4')
        if len(africa_clean) > 0:
            ax.plot(africa_clean['year'], africa_clean[indicator], 
                   marker='s', linewidth=2.5, markersize=4, label='African Average', 
                   color='#ff7f0e', linestyle='--', alpha=0.8)
        
        ax.set_title(title, fontsize=12, fontweight='bold', pad=10)
        ax.set_xlabel('Year', fontsize=11)
        ax.set_ylabel(title, fontsize=11)
        ax.legend(loc='best', frameon=True, shadow=True, fontsize=10)
        ax.grid(True, alpha=0.3)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)

plt.tight_layout()
plt.savefig('1_nigeria_vs_africa_trends.png', dpi=300, bbox_inches='tight')
print("Saved: 1_nigeria_vs_africa_trends.png")
plt.close()

sdg_1_2_data = df_pivot[['Country', 'real_gdp_per_capita', 'unemployment']].dropna()
if len(sdg_1_2_data) > 0:
    plt.figure(figsize=(12, 8))
    countries = sdg_1_2_data['Country'].unique()
    colors = plt.cm.Set3(np.linspace(0, 1, len(countries)))
    color_map = dict(zip(countries, colors))
    
    for country in countries:
        country_data = sdg_1_2_data[sdg_1_2_data['Country'] == country]
        color = color_map[country]
        label = 'Nigeria' if country == 'Nigeria' else None
        alpha = 1.0 if country == 'Nigeria' else 0.6
        size = 120 if country == 'Nigeria' else 80
        plt.scatter(country_data['real_gdp_per_capita'], country_data['unemployment'],
                   c=[color], label=label, alpha=alpha, s=size, edgecolors='black' if country == 'Nigeria' else 'none', linewidth=2)
    
    if 'Nigeria' in sdg_1_2_data['Country'].values:
        nigeria_sdg = sdg_1_2_data[sdg_1_2_data['Country'] == 'Nigeria']
        if len(nigeria_sdg) > 0:
            plt.annotate('Nigeria', 
                        xy=(nigeria_sdg['real_gdp_per_capita'].iloc[-1], 
                            nigeria_sdg['unemployment'].iloc[-1]),
                        xytext=(10, 10), textcoords='offset points',
                        fontsize=11, fontweight='bold',
                        bbox=dict(boxstyle='round,pad=0.5', facecolor='yellow', alpha=0.7),
                        arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=0'))
    
    plt.xlabel('Real GDP per Capita', fontsize=12, fontweight='bold')
    plt.ylabel('Unemployment Rate (%)', fontsize=12, fontweight='bold')
    plt.title('SDG 1 & 2: Poverty and Hunger Proxy\nReal GDP per Capita vs Unemployment Rate', 
             fontsize=14, fontweight='bold', pad=15)
    plt.grid(True, alpha=0.3)
    plt.legend(loc='best', fontsize=10)
    plt.tight_layout()
    plt.savefig('2_sdg_1_2_poverty_hunger.png', dpi=300, bbox_inches='tight')
    print("Saved: 2_sdg_1_2_poverty_hunger.png")
    plt.close()

health_latest = df_pivot[['Country', 'year', 'health_expenditure_per_capita']].dropna()
if len(health_latest) > 0:
    health_latest_year = health_latest.groupby('Country')['year'].max().reset_index()
    health_latest = health_latest.merge(health_latest_year, on=['Country', 'year'], how='inner')
    health_avg = health_latest.groupby('Country')['health_expenditure_per_capita'].mean().sort_values()
    
    top5 = health_avg.tail(5)
    bottom5 = health_avg.head(5)
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))
    fig.suptitle('SDG 3: Health and Economic Strength\nHealth Expenditure per Capita (Latest Available Year)', 
                fontsize=16, fontweight='bold', y=0.995)
    
    colors_top = plt.cm.Greens(np.linspace(0.5, 0.9, 5))
    colors_bottom = plt.cm.Reds(np.linspace(0.5, 0.9, 5))
    
    ax1.barh(range(len(top5)), top5.values, color=colors_top, edgecolor='black', linewidth=1.5)
    ax1.set_yticks(range(len(top5)))
    ax1.set_yticklabels(top5.index, fontsize=10)
    ax1.set_xlabel('Health Expenditure per Capita', fontsize=12, fontweight='bold')
    ax1.set_title('Top 5 Countries', fontsize=12, fontweight='bold')
    ax1.grid(axis='x', alpha=0.3)
    ax1.spines['top'].set_visible(False)
    ax1.spines['right'].set_visible(False)
    
    ax2.barh(range(len(bottom5)), bottom5.values, color=colors_bottom, edgecolor='black', linewidth=1.5)
    ax2.set_yticks(range(len(bottom5)))
    ax2.set_yticklabels(bottom5.index, fontsize=10)
    ax2.set_xlabel('Health Expenditure per Capita', fontsize=12, fontweight='bold')
    ax2.set_title('Bottom 5 Countries', fontsize=12, fontweight='bold')
    ax2.grid(axis='x', alpha=0.3)
    ax2.spines['top'].set_visible(False)
    ax2.spines['right'].set_visible(False)
    
    plt.tight_layout()
    plt.savefig('3_sdg_3_health_expenditure.png', dpi=300, bbox_inches='tight')
    print("Saved: 3_sdg_3_health_expenditure.png")
    plt.close()

sdg_8_9_data = df_pivot[['Country', 'capital_expenditure_share', 'real_gdp_per_capita']].dropna()
if len(sdg_8_9_data) > 0:
    plt.figure(figsize=(12, 8))
    
    countries = sdg_8_9_data['Country'].unique()
    for country in countries:
        country_data = sdg_8_9_data[sdg_8_9_data['Country'] == country]
        if country == 'Nigeria':
            plt.scatter(country_data['capital_expenditure_share'], country_data['real_gdp_per_capita'],
                       s=150, alpha=0.8, color='#d62728', edgecolors='black', linewidth=2.5,
                       label='Nigeria', zorder=5)
        else:
            plt.scatter(country_data['capital_expenditure_share'], country_data['real_gdp_per_capita'],
                       s=80, alpha=0.5, color='gray', edgecolors='none', zorder=1)
    
    z = np.polyfit(sdg_8_9_data['capital_expenditure_share'], sdg_8_9_data['real_gdp_per_capita'], 1)
    p = np.poly1d(z)
    x_trend = np.linspace(sdg_8_9_data['capital_expenditure_share'].min(), 
                         sdg_8_9_data['capital_expenditure_share'].max(), 100)
    plt.plot(x_trend, p(x_trend), "r--", alpha=0.8, linewidth=2, label='Trend Line')
    
    if 'Nigeria' in sdg_8_9_data['Country'].values:
        nigeria_sdg89 = sdg_8_9_data[sdg_8_9_data['Country'] == 'Nigeria']
        if len(nigeria_sdg89) > 0:
            plt.annotate('Nigeria', 
                        xy=(nigeria_sdg89['capital_expenditure_share'].iloc[-1], 
                            nigeria_sdg89['real_gdp_per_capita'].iloc[-1]),
                        xytext=(10, 10), textcoords='offset points',
                        fontsize=11, fontweight='bold',
                        bbox=dict(boxstyle='round,pad=0.5', facecolor='yellow', alpha=0.7),
                        arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=0'))
    
    plt.xlabel('Capital Expenditure Share', fontsize=12, fontweight='bold')
    plt.ylabel('Real GDP per Capita', fontsize=12, fontweight='bold')
    plt.title('SDG 8 & 9: Growth, Jobs, Infrastructure\nCapital Expenditure Share vs Real GDP per Capita', 
             fontsize=14, fontweight='bold', pad=15)
    plt.grid(True, alpha=0.3)
    plt.legend(loc='best', fontsize=10)
    plt.tight_layout()
    plt.savefig('4_sdg_8_9_growth_infrastructure.png', dpi=300, bbox_inches='tight')
    print("Saved: 4_sdg_8_9_growth_infrastructure.png")
    plt.close()

risk_indicators = ['debt_to_gdp_ratio', 'inflation', 'budget_balance_ratio', 'unemployment']
heatmap_data = df_pivot[['Country', 'year'] + risk_indicators].copy()
heatmap_data = heatmap_data.dropna(subset=risk_indicators)

if len(heatmap_data) > 0:
    fig, axes = plt.subplots(2, 2, figsize=(20, 16))
    fig.suptitle('Fiscal Risk Indicators Heatmap Across Countries and Years', 
                fontsize=16, fontweight='bold', y=0.995)
    
    indicator_titles = {
        'debt_to_gdp_ratio': 'Debt-to-GDP Ratio',
        'inflation': 'Inflation Rate (%)',
        'budget_balance_ratio': 'Budget Balance Ratio',
        'unemployment': 'Unemployment Rate (%)'
    }
    
    for idx, indicator in enumerate(risk_indicators):
        ax = axes[idx // 2, idx % 2]
        indicator_subset = heatmap_data[['Country', 'year', indicator]].dropna()
        if len(indicator_subset) > 0:
            indicator_pivot = indicator_subset.pivot_table(
                index='Country',
                columns='year',
                values=indicator,
                aggfunc='mean'
            )
            if len(indicator_pivot) > 0 and len(indicator_pivot.columns) > 0:
                sns.heatmap(indicator_pivot, annot=False, fmt='.1f', cmap='RdYlGn_r', 
                           center=indicator_pivot.values.mean(), ax=ax, 
                           cbar_kws={'label': indicator_titles[indicator]})
                ax.set_title(indicator_titles[indicator], fontsize=12, fontweight='bold')
                ax.set_xlabel('Year', fontsize=10)
                ax.set_ylabel('Country', fontsize=10)
    
    plt.tight_layout()
    plt.savefig('5_fiscal_risk_heatmap.png', dpi=300, bbox_inches='tight')
    print("Saved: 5_fiscal_risk_heatmap.png")
    plt.close()

print("\nAll visualizations generated successfully.")

print("\n" + "="*80)
print("ISOLATION FOREST ANOMALY DETECTION")
print("="*80 + "\n")

feature_cols = ['debt_to_gdp_ratio', 'budget_balance_ratio', 'inflation', 
                'unemployment', 'capital_expenditure_share', 'tax_effort', 
                'trade_openness', 'real_gdp_per_capita']

model_data = df_pivot[['Country', 'country_code', 'year'] + feature_cols].copy()
model_data = model_data.dropna(subset=feature_cols, how='all')

print(f"Data shape after dropping rows with all features missing: {model_data.shape}")

X = model_data[feature_cols].fillna(model_data[feature_cols].median())

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

iso_forest = IsolationForest(n_estimators=300, contamination='auto', random_state=42)
iso_forest.fit(X_scaled)

model_data['anomaly_score'] = iso_forest.decision_function(X_scaled)
model_data['anomaly_label'] = iso_forest.predict(X_scaled)

n_anomalies = (model_data['anomaly_label'] == -1).sum()
print(f"\nNumber of anomalies detected: {n_anomalies}")

print("\nTop 10 Anomalous Country-Year Observations (most negative scores first):")
anomalies = model_data[model_data['anomaly_label'] == -1].sort_values('anomaly_score').head(10)
display_cols = ['Country', 'year', 'anomaly_score'] + feature_cols
print(anomalies[display_cols].to_string(index=False))

plt.figure(figsize=(14, 10))
normal_data = model_data[model_data['anomaly_label'] == 1]
anomaly_data = model_data[model_data['anomaly_label'] == -1]

plt.scatter(normal_data['debt_to_gdp_ratio'], normal_data['budget_balance_ratio'],
           c='green', alpha=0.6, s=50, label='Normal', edgecolors='none')
plt.scatter(anomaly_data['debt_to_gdp_ratio'], anomaly_data['budget_balance_ratio'],
           c='red', alpha=0.8, s=80, label='Anomaly', edgecolors='black', linewidth=1)

if 'Nigeria' in model_data['Country'].values:
    nigeria_data = model_data[model_data['Country'] == 'Nigeria']
    plt.scatter(nigeria_data['debt_to_gdp_ratio'], nigeria_data['budget_balance_ratio'],
               c='blue', marker='*', s=400, label='Nigeria', edgecolors='yellow', 
               linewidth=2, zorder=5)

plt.xlabel('Debt-to-GDP Ratio', fontsize=12, fontweight='bold')
plt.ylabel('Budget Balance Ratio', fontsize=12, fontweight='bold')
plt.title('Fiscal Risk Anomaly Detection: Debt-to-GDP vs Budget Balance Ratio', 
         fontsize=14, fontweight='bold', pad=15)
plt.legend(loc='best', fontsize=11, frameon=True, shadow=True)
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('6_anomaly_detection.png', dpi=300, bbox_inches='tight')
print("\nSaved: 6_anomaly_detection.png")
plt.close()

print("\nAnomaly detection model completed.")
