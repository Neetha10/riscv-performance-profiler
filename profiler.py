"""
RISC-V Performance Profiler
Analyzes execution traces to identify performance bottlenecks
"""

import pandas as pd
import argparse
from collections import Counter
import sys

class RISCVProfiler:
    def __init__(self, trace_file):
        """Initialize profiler with trace file"""
        try:
            self.trace = pd.read_csv(trace_file)
            self.metrics = {}
        except FileNotFoundError:
            print(f"Error: Trace file '{trace_file}' not found")
            sys.exit(1)
        except pd.errors.EmptyDataError:
            print(f"Error: Trace file '{trace_file}' is empty")
            sys.exit(1)
    
    def calculate_cpi(self):
        """Calculate Cycles Per Instruction"""
        if len(self.trace) == 0:
            return 0
        total_cycles = self.trace['cycle'].max()
        total_instructions = len(self.trace)
        self.metrics['cpi'] = total_cycles / total_instructions
        self.metrics['total_cycles'] = total_cycles
        self.metrics['total_instructions'] = total_instructions
        return self.metrics['cpi']
    
    def instruction_mix(self):
        """Get instruction type distribution"""
        return dict(Counter(self.trace['type']))
    
    def stall_analysis(self):
        """Analyze pipeline stalls by type"""
        stalls = self.trace[self.trace['stall'] != 'none']
        total_stalls = len(stalls)
        stall_breakdown = dict(Counter(stalls['stall']))
        
        # Calculate percentages
        if total_stalls > 0:
            stall_percentages = {k: (v/total_stalls)*100 for k, v in stall_breakdown.items()}
        else:
            stall_percentages = {}
        
        return stall_breakdown, stall_percentages
    
    def identify_bottlenecks(self):
        """Identify performance bottlenecks"""
        bottlenecks = []
        
        # Check for high data hazard rate
        stall_breakdown, stall_pct = self.stall_analysis()
        if 'RAW' in stall_pct and stall_pct['RAW'] > 30:
            bottlenecks.append(f"High data hazard rate ({stall_pct['RAW']:.1f}%) - Consider loop unrolling or register renaming")
        
        # Check for high control hazard rate
        if 'CONTROL' in stall_pct and stall_pct['CONTROL'] > 20:
            bottlenecks.append(f"High control hazard rate ({stall_pct['CONTROL']:.1f}%) - Consider branch prediction optimization")
        
        # Check for high CPI
        cpi = self.calculate_cpi()
        if cpi > 2.0:
            bottlenecks.append(f"High CPI ({cpi:.2f}) - Pipeline inefficiency detected")
        
        return bottlenecks
    
    def generate_report(self):
        """Generate comprehensive text report"""
        print("=" * 50)
        print("RISC-V PERFORMANCE ANALYSIS REPORT")
        print("=" * 50)
        
        # Basic metrics
        cpi = self.calculate_cpi()
        print(f"\n EXECUTION SUMMARY")
        print(f"Total Cycles:        {self.metrics['total_cycles']}")
        print(f"Total Instructions:  {self.metrics['total_instructions']}")
        print(f"CPI:                 {cpi:.2f}")
        
        # Instruction mix
        print(f"\nINSTRUCTION MIX")
        mix = self.instruction_mix()
        for inst_type, count in sorted(mix.items()):
            percentage = (count / len(self.trace)) * 100
            print(f"{inst_type:10s}: {count:5d} ({percentage:5.1f}%)")
        
        # Stall analysis
        print(f"\nPIPELINE STALLS")
        stall_breakdown, stall_pct = self.stall_analysis()
        total_stalls = sum(stall_breakdown.values())
        print(f"Total Stalls:        {total_stalls}")
        for stall_type, count in sorted(stall_breakdown.items()):
            print(f"{stall_type:10s}: {count:5d} ({stall_pct[stall_type]:5.1f}%)")
        
        # Bottlenecks
        print(f"\nIDENTIFIED BOTTLENECKS")
        bottlenecks = self.identify_bottlenecks()
        if bottlenecks:
            for i, bottleneck in enumerate(bottlenecks, 1):
                print(f"{i}. {bottleneck}")
        else:
            print("No major bottlenecks detected - performance is good!")
        
        print("\n" + "=" * 50)

def main():
    parser = argparse.ArgumentParser(
        description='Analyze RISC-V execution traces for performance bottlenecks'
    )
    parser.add_argument('trace_file', help='Path to execution trace CSV file')
    parser.add_argument('-o', '--output', help='Save report to file', default=None)
    
    args = parser.parse_args()
    
    profiler = RISCVProfiler(args.trace_file)
    
    if args.output:
        import sys
        original_stdout = sys.stdout
        with open(args.output, 'w') as f:
            sys.stdout = f
            profiler.generate_report()
            sys.stdout = original_stdout
        print(f"Report saved to {args.output}")
    else:
        profiler.generate_report()

if __name__ == "__main__":
    main()
