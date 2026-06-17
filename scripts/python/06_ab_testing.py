# -*- coding: utf-8 -*-
"""
06_ab_testing.py
A/B Testing Design and Simulation for Payment Page Optimization
Using the funnel analysis finding: 86.2% drop at payment page
Output: output/figures/abtest_*.png, output/reports/ab_testing_report.txt
"""
import pandas as pd, numpy as np, matplotlib, os, warnings
import matplotlib.pyplot as plt, seaborn as sns
from scipy import stats
matplotlib.use('Agg')
warnings.filterwarnings('ignore')
sns.set_style('whitegrid')
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FIG_DIR = os.path.join(ROOT, 'output', 'figures')
RPT_DIR = os.path.join(ROOT, 'output', 'reports')
os.makedirs(FIG_DIR, exist_ok=True)

print('='*70)
print('A/B Testing Design: Payment Page Optimization')
print('='*70)

# Step 1: Business Context
current_payment_conversion = 0.138  # 13.8% (from payment to confirmation)
current_overall = 0.024  # 2.40%
target_improvement = 0.30  # 30% relative improvement in payment conversion
target_payment_conversion = current_payment_conversion * (1 + target_improvement)
print(f'Current payment-to-confirmation rate: {current_payment_conversion*100:.1f}%')
print(f'Target: {target_improvement*100:.0f}% relative improvement -> {target_payment_conversion*100:.1f}%')

# Step 2: Power Analysis
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize

effect_size = proportion_effectsize(current_payment_conversion, target_payment_conversion)
power_analysis = NormalIndPower()
required_n = int(np.ceil(power_analysis.solve_power(
    effect_size=effect_size, power=0.80, alpha=0.05, ratio=1.0, alternative='two-sided')))
print(f'Required sample size per group: {required_n:,}')
print(f'Total sample needed: {required_n*2:,}')

# Estimate experiment duration
daily_visitors = 5000  # estimated daily visitors reaching payment page
traffic_per_day = daily_visitors * 0.5  # 50% traffic allocated to test
days_needed = int(np.ceil(required_n * 2 / traffic_per_day))
print(f'Estimated experiment duration: {days_needed} days')

# Step 3: Simulate A/B Test Results
np.random.seed(42)
n_per_group = required_n
control_conversions = np.random.binomial(1, current_payment_conversion, n_per_group)
treatment_conversions = np.random.binomial(1, target_payment_conversion, n_per_group)

control_rate = control_conversions.mean()
treatment_rate = treatment_conversions.mean()
print(f'\nSimulated Results:')
print(f'  Control (current):     {control_rate*100:.2f}%')
print(f'  Treatment (new page):  {treatment_rate*100:.2f}%')
print(f'  Absolute lift:         {(treatment_rate-control_rate)*100:.2f}%')
print(f'  Relative lift:         {(treatment_rate/control_rate-1)*100:.1f}%')

# Step 4: Statistical Tests
from statsmodels.stats.proportion import proportions_ztest
count = np.array([treatment_conversions.sum(), control_conversions.sum()])
nobs = np.array([n_per_group, n_per_group])
z_stat, p_value = proportions_ztest(count, nobs, alternative='larger')
print(f'\nHypothesis Test:')
print(f'  H0: Payment page has no effect')
print(f'  H1: New payment page increases conversion')
print(f'  Z-statistic: {z_stat:.4f}')
print(f'  P-value:     {p_value:.6f}')
significant = p_value < 0.05
print(f'  Result:      {"Statistically significant! Launch new page." if significant else "Not significant. Need more data."}')

# Step 5: Confidence Interval
from statsmodels.stats.proportion import confint_proportions_2indep
ci_low, ci_upp = confint_proportions_2indep(
    treatment_conversions.sum(), n_per_group,
    control_conversions.sum(), n_per_group,
    compare='diff', alpha=0.05)
print(f'  95% CI for lift: [{ci_low*100:.2f}%, {ci_upp*100:.2f}%]')

# Step 6: Business Impact Projection
monthly_visitors = daily_visitors * 30
current_monthly_conversions = monthly_visitors * current_overall
if significant:
    new_overall = current_overall * (1 + (treatment_rate - control_rate) / current_payment_conversion * 0.5)
else:
    new_overall = current_overall
extra_conversions_monthly = int(monthly_visitors * (new_overall - current_overall))
avg_order_value = 150  # assumed average order value in yuan
monthly_revenue_lift = extra_conversions_monthly * avg_order_value
print(f'\nBusiness Impact (monthly, estimated):')
print(f'  Additional conversions: {extra_conversions_monthly:,}')
print(f'  Additional revenue:     {monthly_revenue_lift:,} yuan')
print(f'  Annual revenue impact:  {monthly_revenue_lift*12:,} yuan')

# Step 7: Visualization
fig, axes = plt.subplots(2, 2, figsize=(16, 12))

# 7a. Conversion rate comparison
ax = axes[0,0]
bars = ax.bar(['Control (Current)', 'Treatment (New)'],
              [control_rate*100, treatment_rate*100],
              color=['#95A5A6', '#2ECC71'], width=0.5, edgecolor='white')
ax.set_ylabel('Payment-to-Confirmation Rate (%)')
ax.set_title('A/B Test Results: Conversion Rate Comparison')
for bar, val in zip(bars, [control_rate*100, treatment_rate*100]):
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.3, f'{val:.2f}%',
            ha='center', fontsize=12, fontweight='bold')
if significant:
    ax.text(0.5, 0.9, f'p = {p_value:.4f} *', transform=ax.transAxes,
            ha='center', fontsize=14, color='#E74C3C', fontweight='bold')

# 7b. Power curve
ax = axes[0,1]
effect_sizes = np.linspace(0.01, 0.15, 50)
powers = [NormalIndPower().solve_power(effect_size=proportion_effectsize(current_payment_conversion,
                    current_payment_conversion+es), power=None, alpha=0.05, ratio=1.0, nobs1=required_n)
          for es in effect_sizes]
ax.plot(effect_sizes*100, powers, 'b-', linewidth=2)
ax.axhline(0.8, color='r', ls='--', alpha=0.5, label='80% Power')
ax.axvline((target_payment_conversion - current_payment_conversion)*100, color='g', ls='--', alpha=0.5, label='Expected Lift')
ax.set_xlabel('Absolute Lift in Payment Conversion (%)')
ax.set_ylabel('Statistical Power')
ax.set_title('Power Analysis')
ax.legend(); ax.grid(True, alpha=0.3)

# 7c. Sample size vs Power
ax = axes[1,0]
sample_sizes = np.arange(100, required_n*3, 500)
powers_ss = [NormalIndPower().solve_power(effect_size=effect_size, power=None, alpha=0.05,
                    ratio=1.0, nobs1=n) for n in sample_sizes]
ax.plot(sample_sizes, powers_ss, 'b-', linewidth=2)
ax.axhline(0.8, color='r', ls='--', alpha=0.5, label='80% Power')
ax.axvline(required_n, color='g', ls='--', alpha=0.5, label=f'Required n={required_n:,}')
ax.set_xlabel('Sample Size per Group')
ax.set_ylabel('Statistical Power')
ax.set_title('Sample Size vs Power')
ax.legend(); ax.grid(True, alpha=0.3)

# 7d. Revenue impact
ax = axes[1,1]
impact_data = {
    'Current\nMonthly': [current_monthly_conversions * current_overall],
    'With New\nPage': [current_monthly_conversions * new_overall],
}
impact_df = pd.DataFrame(impact_data).T
ax.bar(impact_df.index, impact_df.values.flatten(), color=['#95A5A6', '#2ECC71'], width=0.4, edgecolor='white')
ax.set_ylabel('Monthly Conversions')
ax.set_title('Estimated Business Impact')
for i, v in enumerate(impact_df.values.flatten()):
    ax.text(i, v + max(impact_df.values.flatten())*0.02, f'{int(v):,}',
            ha='center', fontsize=12, fontweight='bold')

plt.suptitle(f'A/B Test Design: Payment Page Optimization  |  n={required_n:,} per group  |  Duration={days_needed} days',
             fontsize=15, fontweight='bold', y=1.01)
plt.tight_layout()
fig.savefig(os.path.join(FIG_DIR, 'abtest_results.png'), dpi=150, bbox_inches='tight')
plt.close()
print(f'[Saved] abtest_results.png')

# Step 8: Full Report
with open(os.path.join(RPT_DIR, 'ab_testing_report.txt'), 'w', encoding='utf-8') as f:
    f.write('='*70 + '\n')
    f.write('A/B Testing Report: Payment Page Optimization\n')
    f.write('='*70 + '\n\n')
    f.write(f'Current payment conversion: {current_payment_conversion*100:.1f}%\n')
    f.write(f'Target: {target_improvement*100:.0f}% relative lift\n')
    f.write(f'Required sample per group: {required_n:,}\n')
    f.write(f'Estimated duration: {days_needed} days\n\n')
    f.write('Simulated Results:\n')
    f.write(f'  Control:     {control_rate*100:.2f}%\n')
    f.write(f'  Treatment:   {treatment_rate*100:.2f}%\n')
    f.write(f'  Lift:        {(treatment_rate-control_rate)*100:.2f}%\n')
    f.write(f'  Z-stat:      {z_stat:.4f}\n')
    f.write(f'  P-value:     {p_value:.6f}\n')
    f.write(f'  95% CI:      [{ci_low*100:.2f}%, {ci_upp*100:.2f}%]\n')
    f.write(f'  Significant: {"YES" if significant else "NO"}\n\n')
    f.write(f'Estimated Impact:\n')
    f.write(f'  Extra conversions/month: {extra_conversions_monthly:,}\n')
    f.write(f'  Revenue lift/month: {monthly_revenue_lift:,} yuan\n')
    f.write(f'  Annual revenue lift: {monthly_revenue_lift*12:,} yuan\n')
print('Report saved!')
print('\n>>> 06_ab_testing.py completed!')
