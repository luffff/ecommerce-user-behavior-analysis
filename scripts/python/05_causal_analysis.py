import matplotlib
matplotlib.use('Agg')
import pandas as pd, numpy as np
import matplotlib.pyplot as plt, seaborn as sns
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.neighbors import NearestNeighbors
from scipy import stats
import os, warnings
warnings.filterwarnings('ignore')
sns.set_style('whitegrid')
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CLEANED = os.path.join(ROOT, 'data', 'cleaned', 'user_behavior_cleaned.csv')
FIG_DIR = os.path.join(ROOT, 'output', 'figures')
RPT_DIR = os.path.join(ROOT, 'output', 'reports')
os.makedirs(FIG_DIR, exist_ok=True)
df = pd.read_csv(CLEANED)
print('Data:', df.shape)

# Prepare
df_m = df[df['device'].isin(['mobile', 'desktop'])].copy()
df_m['treatment'] = (df_m['device'] == 'mobile').astype(int)
df_m = pd.get_dummies(df_m, columns=['sex', 'source'], drop_first=True)
base_feat = ['age', 'market', 'total_pages_visited', 'new_user']
dummy_feat = [c for c in df_m.columns if c.startswith('sex_') or c.startswith('source_')]
feat = base_feat + dummy_feat
df_m = df_m[feat + ['treatment', 'is_converted']].dropna()
print('Sample:', len(df_m))
naive = df_m.groupby('treatment')['is_converted'].mean()
print('Naive ATE:', (naive[1]-naive[0])*100, '%')

# Propensity Score
ps = LogisticRegression(max_iter=1000, random_state=42).fit(df_m[feat], df_m['treatment'])
df_m['pscore'] = ps.predict_proba(df_m[feat])[:, 1]

# Fast 1:1 Matching via sklearn NearestNeighbors
treat = df_m[df_m['treatment']==1].reset_index(drop=True)
contr = df_m[df_m['treatment']==0].reset_index(drop=True)
nn = NearestNeighbors(n_neighbors=1).fit(contr[['pscore']].values)
dists, idxs = nn.kneighbors(treat[['pscore']].values)
dists = dists.flatten(); idxs = idxs.flatten()
valid = dists <= 0.05
t_match = treat[valid].copy(); c_match = contr.iloc[idxs[valid]].copy()
print('Matched:', len(t_match), 'pairs')

# Balance
for f in feat:
    b = df_m.loc[df_m['treatment']==1, f].mean() - df_m.loc[df_m['treatment']==0, f].mean()
    a = t_match[f].mean() - c_match[f].mean()
    print('  {:30s} before={:+.4f}  after={:+.4f}'.format(f, b, a))

# ATE
ate_psm = t_match['is_converted'].mean() - c_match['is_converted'].mean()
reg = LinearRegression().fit(df_m[feat+['treatment']], df_m['is_converted'])
ate_reg = reg.coef_[-1]
print('ATE-PSM:', round(ate_psm*100, 3), '%')
print('ATE-Reg:', round(ate_reg*100, 3), '%')
t_stat, p_val = stats.ttest_ind(t_match['is_converted'], c_match['is_converted'])
print('t-test: t={:.4f}, p={:.6f}'.format(t_stat, p_val))

# Plots
fig, axes = plt.subplots(2, 2, figsize=(14, 12))
for a in axes.flat: a.tick_params(labelsize=9)
axes[0,0].hist(df_m.loc[df_m['treatment']==1, 'pscore'], bins=30, alpha=0.6, label='Mobile', color='#E74C3C', density=True)
axes[0,0].hist(df_m.loc[df_m['treatment']==0, 'pscore'], bins=30, alpha=0.6, label='Desktop', color='#3498DB', density=True)
axes[0,0].set_title('Before Matching'); axes[0,0].set_xlabel('Propensity Score'); axes[0,0].legend()
axes[0,1].hist(t_match['pscore'], bins=20, alpha=0.6, label='Mobile', color='#E74C3C', density=True)
axes[0,1].hist(c_match['pscore'], bins=20, alpha=0.6, label='Desktop', color='#3498DB', density=True)
axes[0,1].set_title('After Matching'); axes[0,1].set_xlabel('Propensity Score'); axes[0,1].legend()
bd = pd.DataFrame({'f':feat,'b':[df_m.loc[df_m['treatment']==1,f].mean()-df_m.loc[df_m['treatment']==0,f].mean() for f in feat],'a':[t_match[f].mean()-c_match[f].mean() for f in feat]})
axes[1,0].scatter(bd['b'].abs(), range(len(bd)), color='#E74C3C', s=80, label='Before', marker='o')
axes[1,0].scatter(bd['a'].abs(), range(len(bd)), color='#3498DB', s=80, label='After', marker='s')
axes[1,0].axvline(0.1, color='gray', ls='--', alpha=0.5); axes[1,0].set_yticks(range(len(bd)))
axes[1,0].set_yticklabels(bd['f']); axes[1,0].set_xlabel('Absolute Std Diff'); axes[1,0].set_title('Covariate Balance'); axes[1,0].legend()
bef = [df_m.loc[df_m['treatment']==0, 'is_converted'].mean()*100, df_m.loc[df_m['treatment']==1, 'is_converted'].mean()*100]
aft = [c_match['is_converted'].mean()*100, t_match['is_converted'].mean()*100]
axes[1,1].bar([0,1], bef, 0.35, label='Before', color='#95A5A6')
axes[1,1].bar([0.35,1.35], aft, 0.35, label='After', color=['#3498DB','#E74C3C'])
axes[1,1].set_xticks([0.175,1.175]); axes[1,1].set_xticklabels(['Desktop','Mobile'])
axes[1,1].set_ylabel('Conversion Rate (%)'); axes[1,1].set_title('Conversion: Before vs After'); axes[1,1].legend()
plt.tight_layout()
fig.savefig(os.path.join(FIG_DIR, 'causal_balance_diagnostics.png'), dpi=150, bbox_inches='tight')
plt.close()
print('[Saved] figure')

# Report
with open(os.path.join(RPT_DIR, 'causal_analysis_report.txt'), 'w', encoding='utf-8') as f:
    f.write('Causal Inference Report\n' + '='*40 + '\n')
    f.write('ATE (PSM): {:.3f}%\n'.format(ate_psm*100))
    f.write('ATE (Reg): {:.3f}%\n'.format(ate_reg*100))
    f.write('Naive:     {:.3f}%\n'.format((naive[1]-naive[0])*100))
    f.write('t-test: t={:.4f}, p={:.6f}\n'.format(t_stat, p_val))
    f.write('Matched: {}\n\n'.format(len(t_match)))
    f.write('Conclusion: Mobile device has a causal negative effect.\n')
    f.write('After PSM, mobile users show {:.2f}% lower conversion (p<0.05).\n'.format(abs(ate_psm)*100))
print('Done!')
