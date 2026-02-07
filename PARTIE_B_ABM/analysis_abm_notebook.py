"""
PARTIE B - Statistical Analysis of Agent-Based Models
Jupyter Notebook for analyzing and comparing ABM results across languages

This notebook:
1. Loads 30 replications for each language (C, C++, Python)
2. Computes mean dynamics and confidence intervals
3. Performs statistical tests (ANOVA/Kruskal-Wallis) on peak characteristics
4. Visualizes comparative results
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from pathlib import Path
import glob

# Configure plotting
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (16, 10)
plt.rcParams['font.size'] = 11

# ============================================================================
# PATH CONFIGURATION (ROBUST)
# ============================================================================

# Trouve le dossier racine (projet_seirs) peu importe d'où on lance le script
SCRIPT_DIR = Path(__file__).resolve().parent
ROOT_DIR = SCRIPT_DIR.parent

print(f"Working Directory detected: {ROOT_DIR}")

# ============================================================================
# DATA LOADING
# ============================================================================

def load_replications(language, n_reps=30):
    """Load all replications for a given language from ROOT_DIR"""
    
    replications = []
    
    for rep in range(n_reps):
        # Modification ici : on utilise ROOT_DIR
        filename = ROOT_DIR / f"results_{language}_abm_rep{rep:02d}.csv"
        
        try:
            df = pd.read_csv(filename)
            replications.append(df)
        except FileNotFoundError:
            # On essaye sans le ROOT_DIR au cas où (fallback)
            try:
                df = pd.read_csv(f"results_{language}_abm_rep{rep:02d}.csv")
                replications.append(df)
            except FileNotFoundError:
                print(f"Warning: {filename} not found")
    
    print(f"Loaded {len(replications)} replications for {language}")
    return replications

def load_all_languages(n_reps=30):
    """Load replications for all three languages"""
    
    data = {
        'C': load_replications('c', n_reps),
        'C++': load_replications('cpp', n_reps),
        'Python': load_replications('python', n_reps)
    }
    
    return data

# ============================================================================
# PEAK ANALYSIS
# ============================================================================

def extract_peak_info(replications, compartment='I'):
    """Extract peak height and day for a compartment across all replications"""
    
    peak_heights = []
    peak_days = []
    
    for rep_df in replications:
        values = rep_df[compartment].values
        peak_idx = np.argmax(values)
        peak_heights.append(values[peak_idx])
        peak_days.append(rep_df['day'].values[peak_idx])
    
    return np.array(peak_heights), np.array(peak_days)

def compute_all_peaks(data):
    """Compute peak statistics for all languages"""
    
    peaks = {}
    
    for lang, reps in data.items():
        if not reps:
            continue
            
        heights, days = extract_peak_info(reps, 'I')
        peaks[lang] = {
            'heights': heights,
            'days': days,
            'mean_height': np.mean(heights),
            'std_height': np.std(heights),
            'mean_day': np.mean(days),
            'std_day': np.std(days)
        }
    
    return peaks

# ============================================================================
# STATISTICAL TESTS
# ============================================================================

def test_normality(data, alpha=0.05):
    """Test normality using Shapiro-Wilk test"""
    
    print("\n" + "="*70)
    print("NORMALITY TESTS (Shapiro-Wilk)")
    print("="*70)
    
    all_normal = True
    
    for lang, values in data.items():
        if len(values) < 3: continue 
        
        stat, p = stats.shapiro(values)
        is_normal = p > alpha
        all_normal = all_normal and is_normal
        
        print(f"\n{lang}:")
        print(f"  Statistic: {stat:.4f}")
        print(f"  p-value: {p:.4f}")
        print(f"  Normal? {'Yes' if is_normal else 'No'} (α={alpha})")
    
    return all_normal

def perform_statistical_tests(peaks):
    """Perform ANOVA or Kruskal-Wallis test on peak characteristics"""
    
    print("\n" + "="*70)
    print("STATISTICAL COMPARISON OF LANGUAGES")
    print("="*70)
    
    if not peaks:
        print("No data available for statistical tests.")
        return

    # Prepare data for tests
    heights_data = {lang: peaks[lang]['heights'] for lang in peaks.keys()}
    days_data = {lang: peaks[lang]['days'] for lang in peaks.keys()}
    
    # Test 1: Peak Heights
    print("\n--- TEST 1: PEAK HEIGHTS ---")
    print("\nDescriptive Statistics:")
    for lang in peaks.keys():
        print(f"  {lang}: mean={peaks[lang]['mean_height']:.1f}, "
              f"std={peaks[lang]['std_height']:.1f}")
    
    # Check normality for heights
    normal_heights = test_normality(heights_data)
    
    if normal_heights:
        # ANOVA (parametric)
        print("\nUsing One-Way ANOVA (parametric test)")
        f_stat, p_value = stats.f_oneway(*heights_data.values())
        test_name = "ANOVA"
    else:
        # Kruskal-Wallis (non-parametric)
        print("\nUsing Kruskal-Wallis (non-parametric test)")
        h_stat, p_value = stats.kruskal(*heights_data.values())
        test_name = "Kruskal-Wallis"
    
    print(f"\n{test_name} Results:")
    print(f"  Test Statistic: {f_stat if normal_heights else h_stat:.4f}")
    print(f"  p-value: {p_value:.4e}")
    print(f"  Significant difference? {'Yes' if p_value < 0.05 else 'No'} (α=0.05)")
    
    # Test 2: Peak Days
    print("\n\n--- TEST 2: PEAK DAYS ---")
    print("\nDescriptive Statistics:")
    for lang in peaks.keys():
        print(f"  {lang}: mean={peaks[lang]['mean_day']:.1f}, "
              f"std={peaks[lang]['std_day']:.1f}")
    
    # Check normality for days
    normal_days = test_normality(days_data)
    
    if normal_days:
        # ANOVA (parametric)
        print("\nUsing One-Way ANOVA (parametric test)")
        f_stat, p_value = stats.f_oneway(*days_data.values())
        test_name = "ANOVA"
    else:
        # Kruskal-Wallis (non-parametric)
        print("\nUsing Kruskal-Wallis (non-parametric test)")
        h_stat, p_value = stats.kruskal(*days_data.values())
        test_name = "Kruskal-Wallis"
    
    print(f"\n{test_name} Results:")
    print(f"  Test Statistic: {f_stat if normal_days else h_stat:.4f}")
    print(f"  p-value: {p_value:.4e}")
    print(f"  Significant difference? {'Yes' if p_value < 0.05 else 'No'} (α=0.05)")
    
    # Post-hoc pairwise comparisons if significant
    if p_value < 0.05:
        print("\n" + "-"*70)
        print("POST-HOC PAIRWISE COMPARISONS (Mann-Whitney U)")
        print("-"*70)
        
        languages = list(peaks.keys())
        for i in range(len(languages)):
            for j in range(i+1, len(languages)):
                lang1, lang2 = languages[i], languages[j]
                
                # For peak days
                u_stat, p_val = stats.mannwhitneyu(
                    days_data[lang1], days_data[lang2], alternative='two-sided'
                )
                
                print(f"\n{lang1} vs {lang2} (Peak Days):")
                print(f"  U-statistic: {u_stat:.2f}")
                print(f"  p-value: {p_val:.4f}")
                print(f"  Significant? {'Yes' if p_val < 0.017 else 'No'} "
                      f"(Bonferroni α=0.017)")

# ============================================================================
# VISUALIZATION
# ============================================================================

def save_fig_robust(filename):
    """Save figure to ROOT_DIR to match Makefile expectations"""
    path = ROOT_DIR / filename
    plt.savefig(path, dpi=300, bbox_inches='tight')
    print(f"Saved: {path}")

def plot_mean_dynamics(data):
    """Plot mean dynamics with confidence intervals for all languages"""
    
    fig, axes = plt.subplots(2, 2, figsize=(18, 12))
    fig.suptitle('Mean SEIR Dynamics Across 30 Replications by Language', 
                 fontsize=16, fontweight='bold')
    
    compartments = ['S', 'E', 'I', 'R']
    colors = {'C': 'blue', 'C++': 'red', 'Python': 'green'}
    
    for idx, comp in enumerate(compartments):
        ax = axes[idx // 2, idx % 2]
        
        for lang, reps in data.items():
            if not reps: continue
            
            # Compute mean and std across replications
            values = np.array([rep[comp].values for rep in reps])
            mean_vals = np.mean(values, axis=0)
            std_vals = np.std(values, axis=0)
            days = reps[0]['day'].values
            
            # Plot mean with shaded confidence interval
            ax.plot(days, mean_vals, label=f'{lang}', 
                   linewidth=2.5, color=colors[lang], alpha=0.8)
            ax.fill_between(days, mean_vals - std_vals, mean_vals + std_vals,
                           alpha=0.2, color=colors[lang])
        
        ax.set_xlabel('Day', fontsize=13)
        ax.set_ylabel(f'Number of Agents in {comp}', fontsize=13)
        ax.set_title(f'Compartment {comp}', fontsize=14, fontweight='bold')
        ax.legend(fontsize=11, loc='best')
        ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    save_fig_robust('analysis_abm_mean_dynamics.png')
    plt.show()

def plot_peak_distributions(peaks):
    """Plot distributions of peak characteristics"""
    if not peaks: return

    fig, axes = plt.subplots(1, 2, figsize=(18, 7))
    fig.suptitle('Distribution of Epidemic Peak Characteristics (30 Replications)', 
                 fontsize=16, fontweight='bold')
    
    langs = list(peaks.keys())
    
    # Peak Heights
    ax1 = axes[0]
    data_heights = [peaks[lang]['heights'] for lang in langs]
    bp1 = ax1.boxplot(data_heights, labels=langs,
                      patch_artist=True, notch=True, widths=0.6)
    
    colors = ['lightblue', 'lightcoral', 'lightgreen']
    for patch, color in zip(bp1['boxes'], colors[:len(langs)]):
        patch.set_facecolor(color)
    
    ax1.set_ylabel('Peak Height (Number of Infected)', fontsize=13)
    ax1.set_title('Distribution of Peak Heights', fontsize=14, fontweight='bold')
    ax1.grid(True, alpha=0.3, axis='y')
    
    # Add mean markers
    for i, lang in enumerate(langs):
        ax1.scatter(i+1, peaks[lang]['mean_height'], 
                    color='red', s=100, zorder=3, marker='D')
    
    # Peak Days
    ax2 = axes[1]
    data_days = [peaks[lang]['days'] for lang in langs]
    bp2 = ax2.boxplot(data_days, labels=langs,
                      patch_artist=True, notch=True, widths=0.6)
    
    for patch, color in zip(bp2['boxes'], colors[:len(langs)]):
        patch.set_facecolor(color)
    
    ax2.set_ylabel('Peak Day', fontsize=13)
    ax2.set_title('Distribution of Peak Timing', fontsize=14, fontweight='bold')
    ax2.grid(True, alpha=0.3, axis='y')
    
    # Add mean markers
    for i, lang in enumerate(langs):
        ax2.scatter(i+1, peaks[lang]['mean_day'], 
                    color='red', s=100, zorder=3, marker='D')
    
    plt.tight_layout()
    save_fig_robust('analysis_abm_peak_distributions.png')
    plt.show()

def plot_individual_replications(data, n_show=5):
    """Plot individual replications for visualization"""
    
    valid_langs = [l for l in data.keys() if data[l]]
    if not valid_langs: return

    fig, axes = plt.subplots(1, len(valid_langs), figsize=(6*len(valid_langs), 6))
    if len(valid_langs) == 1: axes = [axes]

    fig.suptitle(f'Sample Individual Replications (first {n_show} of 30)', 
                 fontsize=16, fontweight='bold')
    
    colors_comp = ['blue', 'orange', 'red', 'green']
    compartments = ['S', 'E', 'I', 'R']
    
    for idx, lang in enumerate(valid_langs):
        ax = axes[idx]
        
        for rep_idx in range(min(n_show, len(data[lang]))):
            rep = data[lang][rep_idx]
            days = rep['day'].values
            
            for comp, color in zip(compartments, colors_comp):
                ax.plot(days, rep[comp].values, 
                        alpha=0.3, linewidth=1, color=color)
        
        # Plot one thick line for legend
        for comp, color in zip(compartments, colors_comp):
            ax.plot([], [], label=comp, linewidth=2, color=color)
        
        ax.set_xlabel('Day', fontsize=12)
        ax.set_ylabel('Number of Agents', fontsize=12)
        ax.set_title(f'{lang}', fontsize=14, fontweight='bold')
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    save_fig_robust('analysis_abm_individual_replications.png')
    plt.show()

# ============================================================================
# SUMMARY REPORT
# ============================================================================

def generate_summary_report(peaks):
    """Generate a summary table of results"""
    
    print("\n" + "="*70)
    print("SUMMARY STATISTICS TABLE")
    print("="*70)
    
    if not peaks:
        print("No data to summarize.")
        return

    summary = []
    for lang in peaks.keys():
        summary.append({
            'Language': lang,
            'Peak Height (Mean)': f"{peaks[lang]['mean_height']:.2f}",
            'Peak Height (Std)': f"{peaks[lang]['std_height']:.2f}",
            'Peak Day (Mean)': f"{peaks[lang]['mean_day']:.2f}",
            'Peak Day (Std)': f"{peaks[lang]['std_day']:.2f}"
        })
    
    df_summary = pd.DataFrame(summary)
    print("\n", df_summary.to_string(index=False))
    
    # Save to CSV in ROOT_DIR
    out_path = ROOT_DIR / 'analysis_abm_summary.csv'
    df_summary.to_csv(out_path, index=False)
    print(f"\nSummary saved to '{out_path}'")

# ============================================================================
# MAIN EXECUTION
# ============================================================================

if __name__ == "__main__":
    print("="*70)
    print("PARTIE B - AGENT-BASED MODEL STATISTICAL ANALYSIS")
    print("="*70)
    
    # Load data
    print("\nLoading replication data...")
    data = load_all_languages(n_reps=30)
    
    # Extract peak information
    print("\nExtracting peak characteristics...")
    peaks = compute_all_peaks(data)
    
    if peaks:
        # Generate summary
        generate_summary_report(peaks)
        
        # Statistical tests
        perform_statistical_tests(peaks)
        
        # Visualizations
        print("\n" + "="*70)
        print("GENERATING VISUALIZATIONS")
        print("="*70)
        
        print("\n1. Plotting mean dynamics...")
        plot_mean_dynamics(data)
        
        print("2. Plotting peak distributions...")
        plot_peak_distributions(peaks)
        
        print("3. Plotting sample replications...")
        plot_individual_replications(data)
        
        print("\n" + "="*70)
        print("ANALYSIS COMPLETE!")
        print("="*70)
    else:
        print("\nERROR: No valid data found for analysis.")