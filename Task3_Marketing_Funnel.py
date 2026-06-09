# ============================================================
# FUTURE INTERNS — Task 3: Marketing Funnel & Conversion Analysis
# Author : Kavya Trivedi | B.Tech DS & AI | SRMU Lucknow
# Tools  : Python + Power BI
# Repo   : FUTURE_DS_03
# ============================================================

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

sns.set_theme(style='whitegrid', palette='muted')
plt.rcParams['figure.dpi'] = 150

# ============================================================
# CELL 1 — LOAD DATA
# ============================================================
df = pd.read_csv('marketing_funnel.csv')
print("=" * 50)
print("DATASET OVERVIEW")
print("=" * 50)
print(f"Shape          : {df.shape}")
print(f"Channels       : {df['Channel'].unique().tolist()}")
print(f"Funnel Stages  : {df['Funnel_Stage'].unique().tolist()}")
print(f"\nSample Data:\n{df.head(5)}")

# ============================================================
# CELL 2 — OVERALL FUNNEL ANALYSIS
# ============================================================
# Aggregate across all channels and months
funnel_overall = (df.groupby(['Stage_Order','Funnel_Stage'])['Users']
                    .sum()
                    .reset_index()
                    .sort_values('Stage_Order'))

# Calculate drop-off and conversion rates
funnel_overall['Drop_Off']   = funnel_overall['Users'].shift(1) - funnel_overall['Users']
funnel_overall['Drop_Off_%'] = (funnel_overall['Drop_Off'] / funnel_overall['Users'].shift(1) * 100).round(2)
funnel_overall['CVR_%']      = (funnel_overall['Users'] / funnel_overall['Users'].iloc[0] * 100).round(2)
funnel_overall['Stage_CVR_%']= (funnel_overall['Users'] / funnel_overall['Users'].shift(1).fillna(funnel_overall['Users'].iloc[0]) * 100).round(2)

print("\n📊 OVERALL FUNNEL PERFORMANCE:")
print(funnel_overall[['Funnel_Stage','Users','Drop_Off_%','CVR_%','Stage_CVR_%']].to_string(index=False))

top_dropoff = funnel_overall.dropna().loc[funnel_overall['Drop_Off_%'].idxmax(),'Funnel_Stage']
print(f"\n🔴 Highest drop-off stage: {top_dropoff}")

# ============================================================
# CELL 3 — CHANNEL PERFORMANCE ANALYSIS
# ============================================================
# Conversion rate per channel (Awareness → Conversion)
awareness   = df[df['Funnel_Stage']=='Awareness'].groupby('Channel')['Users'].sum().reset_index()
conversion  = df[df['Funnel_Stage']=='Conversion'].groupby('Channel')['Users'].sum().reset_index()
ad_spend    = df[df['Funnel_Stage']=='Awareness'].groupby('Channel')['Ad_Spend'].sum().reset_index()

channel_df = awareness.merge(conversion, on='Channel', suffixes=('_Awareness','_Conversion'))
channel_df = channel_df.merge(ad_spend, on='Channel')
channel_df.columns = ['Channel','Awareness','Conversions','Ad_Spend']
channel_df['CVR_%']      = (channel_df['Conversions']/channel_df['Awareness']*100).round(2)
channel_df['CAC']        = (channel_df['Ad_Spend']/channel_df['Conversions'].replace(0,1)).round(2)
channel_df['ROI_Score']  = (channel_df['CVR_%'] / channel_df['CAC'] * 1000).round(3)
channel_df = channel_df.sort_values('CVR_%', ascending=False)

print("\n📣 CHANNEL PERFORMANCE:")
print(channel_df.to_string(index=False))

best_channel  = channel_df.iloc[0]['Channel']
worst_channel = channel_df.iloc[-1]['Channel']
best_cvr      = channel_df.iloc[0]['CVR_%']
worst_cvr     = channel_df.iloc[-1]['CVR_%']

# ============================================================
# CELL 4 — MONTHLY CONVERSION TREND
# ============================================================
monthly_conv = (df[df['Funnel_Stage'].isin(['Awareness','Conversion'])]
                  .groupby(['Month','Month_Name','Funnel_Stage'])['Users']
                  .sum()
                  .reset_index())
monthly_pivot = monthly_conv.pivot(index=['Month','Month_Name'], columns='Funnel_Stage', values='Users').reset_index()
monthly_pivot['CVR_%'] = (monthly_pivot['Conversion']/monthly_pivot['Awareness']*100).round(2)
monthly_pivot = monthly_pivot.sort_values('Month')
print("\n📅 MONTHLY CONVERSION RATE TREND:")
print(monthly_pivot[['Month_Name','Awareness','Conversion','CVR_%']].to_string(index=False))

# ============================================================
# CELL 5 — CHANNEL × STAGE HEATMAP
# ============================================================
channel_stage = (df.groupby(['Channel','Funnel_Stage','Stage_Order'])['Users']
                   .sum()
                   .reset_index())
# Normalize to % of Awareness per channel
awareness_by_channel = channel_stage[channel_stage['Funnel_Stage']=='Awareness'][['Channel','Users']].rename(columns={'Users':'Awareness_Total'})
channel_stage = channel_stage.merge(awareness_by_channel, on='Channel')
channel_stage['Pct_of_Awareness'] = (channel_stage['Users']/channel_stage['Awareness_Total']*100).round(1)

pivot_heat = channel_stage.pivot_table(
    index='Channel', columns='Funnel_Stage', values='Pct_of_Awareness')
stage_order = ['Awareness','Interest','Consideration','Intent','Conversion']
pivot_heat  = pivot_heat[stage_order]
print("\n🔥 CHANNEL × STAGE HEATMAP (% of Awareness):")
print(pivot_heat.to_string())

# ============================================================
# CELL 6 — VISUALIZATIONS
# ============================================================
fig = plt.figure(figsize=(18, 14))
fig.suptitle('Marketing Funnel & Conversion Analysis', fontsize=16, fontweight='bold')

# Chart 1: Funnel Waterfall (top left)
ax1 = fig.add_subplot(2, 3, 1)
colors_funnel = ['#3B82F6','#6366F1','#8B5CF6','#A855F7','#10B981']
bars = ax1.barh(funnel_overall['Funnel_Stage'][::-1],
                funnel_overall['Users'][::-1], color=colors_funnel)
ax1.set_title('Overall Funnel — Users per Stage', fontweight='bold')
ax1.set_xlabel('Total Users')
ax1.xaxis.set_major_formatter(mtick.FuncFormatter(lambda x,_: f'{x/1e3:.0f}K'))
for bar,v,cvr in zip(bars, funnel_overall['Users'][::-1], funnel_overall['CVR_%'][::-1]):
    ax1.text(bar.get_width()+100, bar.get_y()+bar.get_height()/2,
             f'{v:,.0f}  ({cvr}%)', va='center', fontsize=9)

# Chart 2: Channel CVR (top middle)
ax2 = fig.add_subplot(2, 3, 2)
clrs = ['#10B981' if c==best_channel else '#3B82F6' for c in channel_df['Channel']]
bars2 = ax2.bar(channel_df['Channel'], channel_df['CVR_%'], color=clrs)
ax2.set_title('Conversion Rate by Channel\n(Green = Best)', fontweight='bold')
ax2.set_ylabel('CVR (%)')
ax2.tick_params(axis='x', rotation=20)
for bar,v in zip(bars2, channel_df['CVR_%']):
    ax2.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.1,
             f'{v}%', ha='center', fontweight='bold', fontsize=9)

# Chart 3: Drop-off % per stage (top right)
ax3 = fig.add_subplot(2, 3, 3)
dropoff = funnel_overall.dropna(subset=['Drop_Off_%'])
clrs3 = ['#EF4444' if v == dropoff['Drop_Off_%'].max() else '#F59E0B' for v in dropoff['Drop_Off_%']]
bars3 = ax3.bar(dropoff['Funnel_Stage'], dropoff['Drop_Off_%'], color=clrs3)
ax3.set_title('Stage Drop-off Rate\n(Red = Biggest Leak)', fontweight='bold')
ax3.set_ylabel('Drop-off (%)')
ax3.tick_params(axis='x', rotation=20)
for bar,v in zip(bars3, dropoff['Drop_Off_%']):
    ax3.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.2,
             f'{v}%', ha='center', fontsize=9)

# Chart 4: Monthly CVR Trend (bottom left)
ax4 = fig.add_subplot(2, 3, 4)
ax4.plot(monthly_pivot['Month_Name'], monthly_pivot['CVR_%'],
         marker='o', linewidth=2, color='#6366F1', markersize=6)
ax4.fill_between(range(len(monthly_pivot)), monthly_pivot['CVR_%'],
                 alpha=0.12, color='#6366F1')
ax4.set_title('Monthly Conversion Rate Trend', fontweight='bold')
ax4.set_ylabel('CVR (%)')
ax4.set_xticks(range(len(monthly_pivot)))
ax4.set_xticklabels(monthly_pivot['Month_Name'], rotation=45, ha='right')

# Chart 5: Heatmap (bottom middle + right)
ax5 = fig.add_subplot(2, 3, (5, 6))
sns.heatmap(pivot_heat, annot=True, fmt='.1f', cmap='Blues',
            ax=ax5, linewidths=0.5, cbar_kws={'label': '% of Awareness'})
ax5.set_title('Channel × Funnel Stage Heatmap\n(% of Awareness reaching each stage)', fontweight='bold')
ax5.set_xlabel('')
ax5.set_ylabel('')

plt.tight_layout()
plt.savefig('chart_funnel_analysis.png', dpi=150, bbox_inches='tight')
plt.show()
print("✅ Saved: chart_funnel_analysis.png")

# ============================================================
# CELL 7 — EXPORT FOR POWER BI
# ============================================================
df.to_csv('marketing_funnel_cleaned.csv', index=False)
funnel_overall.to_csv('funnel_overall.csv', index=False)
channel_df.to_csv('channel_performance.csv', index=False)
monthly_pivot.to_csv('monthly_conversion.csv', index=False)
channel_stage.to_csv('channel_stage_heatmap.csv', index=False)

print("\n" + "="*50)
print("✅ ALL FILES EXPORTED — Ready for Power BI!")
print("="*50)
print("  marketing_funnel_cleaned.csv ← Main dashboard source")
print("  funnel_overall.csv           ← Funnel stage summary")
print("  channel_performance.csv      ← Channel CVR & CAC")
print("  monthly_conversion.csv       ← Monthly CVR trend")
print("  channel_stage_heatmap.csv    ← Heatmap data")

# ============================================================
# CELL 8 — ACTIONABLE RECOMMENDATIONS
# ============================================================
overall_cvr  = funnel_overall[funnel_overall['Funnel_Stage']=='Conversion']['CVR_%'].values[0]
intent_drop  = funnel_overall[funnel_overall['Funnel_Stage']=='Conversion']['Drop_Off_%'].values[0]

print("\n" + "="*50)
print("ACTIONABLE RECOMMENDATIONS")
print("="*50)
print(f"""
1. PLUG THE BIGGEST FUNNEL LEAK — Stage: {top_dropoff}
   → {intent_drop:.1f}% of users drop off at this stage.
   → A/B test retargeting emails & urgency-based CTAs here.

2. SCALE '{best_channel}' CHANNEL (CVR: {best_cvr}%)
   → Best converting channel — increase budget allocation by 25%.

3. FIX OR DROP '{worst_channel}' CHANNEL (CVR: {worst_cvr}%)
   → Lowest CVR — audit landing pages, ad copy & audience targeting.

4. Q4 SEASONAL PUSH (Oct–Dec shows peak awareness volume)
   → Align conversion-stage campaigns with Q4 awareness surge.

5. IMPROVE INTEREST → CONSIDERATION CONVERSION
   → Add social proof, testimonials & comparison content at this stage.
   → Nurture email sequences between Interest and Consideration
     reduce this drop-off and improve overall funnel efficiency.
""")
