"""
Generate visualizations from RISC-V profiling data
"""

import matplotlib.pyplot as plt
import seaborn as sns
import argparse
from profiler import RISCVProfiler

sns.set_style("whitegrid")

def plot_instruction_mix(profiler, output='instruction_mix.png'):
    """Bar chart of instruction type distribution"""
    mix = profiler.instruction_mix()
    
    plt.figure(figsize=(10, 6))
    colors = sns.color_palette("husl", len(mix))
    plt.bar(mix.keys(), mix.values(), color=colors)
    plt.title('Instruction Type Distribution', fontsize=16, fontweight='bold')
    plt.xlabel('Instruction Type', fontsize=12)
    plt.ylabel('Count', fontsize=12)
    plt.grid(axis='y', alpha=0.3)
    
 
    for i, (key, value) in enumerate(mix.items()):
        plt.text(i, value + max(mix.values())*0.02, str(value), 
                ha='center', va='bottom', fontweight='bold')
    
    plt.tight_layout()
    plt.savefig(output, dpi=300, bbox_inches='tight')
    print(f"Saved instruction mix chart to {output}")
    plt.close()

def plot_stall_breakdown(profiler, output='stall_breakdown.png'):
    """Pie chart of stall types"""
    stall_breakdown, stall_pct = profiler.stall_analysis()
    
    if not stall_breakdown:
        print("No stalls detected - skipping stall breakdown chart")
        return
    
    plt.figure(figsize=(10, 8))
    colors = sns.color_palette("Set2", len(stall_breakdown))
    
    plt.pie(stall_breakdown.values(), 
            labels=stall_breakdown.keys(), 
            autopct='%1.1f%%',
            colors=colors,
            startangle=90,
            textprops={'fontsize': 12, 'fontweight': 'bold'})
    
    plt.title('Pipeline Stall Breakdown', fontsize=16, fontweight='bold')
    plt.tight_layout()
    plt.savefig(output, dpi=300, bbox_inches='tight')
    print(f"Saved stall breakdown chart to {output}")
    plt.close()

def plot_performance_summary(profiler, output='performance_summary.png'):
    """Combined performance metrics visualization"""
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    
    # Left: Instruction mix
    mix = profiler.instruction_mix()
    colors = sns.color_palette("husl", len(mix))
    axes[0].bar(mix.keys(), mix.values(), color=colors)
    axes[0].set_title('Instruction Distribution', fontweight='bold')
    axes[0].set_xlabel('Type')
    axes[0].set_ylabel('Count')
    axes[0].grid(axis='y', alpha=0.3)
    
    # Right: Stall breakdown
    stall_breakdown, _ = profiler.stall_analysis()
    if stall_breakdown:
        colors = sns.color_palette("Set2", len(stall_breakdown))
        axes[1].pie(stall_breakdown.values(), 
                   labels=stall_breakdown.keys(),
                   autopct='%1.1f%%',
                   colors=colors,
                   startangle=90)
        axes[1].set_title('Stall Breakdown', fontweight='bold')
    else:
        axes[1].text(0.5, 0.5, 'No stalls detected!', 
                    ha='center', va='center', fontsize=14)
        axes[1].set_title('Stall Breakdown', fontweight='bold')
    
    plt.suptitle(f'Performance Summary - CPI: {profiler.calculate_cpi():.2f}', 
                fontsize=16, fontweight='bold')
    plt.tight_layout()
    plt.savefig(output, dpi=300, bbox_inches='tight')
    print(f"Saved performance summary to {output}")
    plt.close()

def main():
    parser = argparse.ArgumentParser(
        description='Generate performance visualizations from RISC-V traces'
    )
    parser.add_argument('trace_file', help='Path to execution trace CSV file')
    parser.add_argument('-o', '--output-dir', default='outputs', 
                       help='Output directory for charts')
    
    args = parser.parse_args()
    
    import os
    os.makedirs(args.output_dir, exist_ok=True)
    
    profiler = RISCVProfiler(args.trace_file)
    
    # Generate all visualizations
    plot_instruction_mix(profiler, 
                        f'{args.output_dir}/instruction_mix.png')
    plot_stall_breakdown(profiler, 
                        f'{args.output_dir}/stall_breakdown.png')
    plot_performance_summary(profiler, 
                            f'{args.output_dir}/performance_summary.png')
    

if __name__ == "__main__":
    main()
