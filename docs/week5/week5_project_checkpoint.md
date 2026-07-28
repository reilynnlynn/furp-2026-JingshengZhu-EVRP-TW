# Week 5 Project Checkpoint

## 1. Current Project Status

This project studies the Electric Vehicle Routing Problem with Time Windows, or EVRP-TW. The goal is to generate vehicle routes that serve all customers while satisfying vehicle capacity, battery capacity, charging-station access, and customer time-window constraints.

By Week 5, the project has completed the main foundation, baseline reproduction, experiment pipeline, and an initial method extension.

The current repository includes:

- EVRP-TW instance and solution data structures;
- benchmark instance generation;
- feasibility checking and evaluation tools;
- baseline GA implementation;
- enhanced GA implementation;
- Week 3 experiment runner and summary scripts;
- baseline vs enhanced comparison scripts;
- error analysis scripts;
- Week 4 literature notes and method extension documentation.

The most important implemented method at this point is the enhanced GA in:

```text
src/baselines/ga_enhanced.py
```

The current enhanced GA includes:

- feasibility-aware fitness;
- feasibility-aware best solution selection;
- time-window-oriented initialization;
- battery-aware route decoding;
- charging-station insertion for battery repair;
- single-customer reinsertion;
- block reinsertion;
- final polishing of the best chromosome.

The reinsertion idea was inspired by the paper:

> Chunhui Li, Yanfei Zhu, and Kwang Y. Lee, "Route Optimization of Electric Vehicles Based on Reinsertion Genetic Algorithm," IEEE Transactions on Transportation Electrification, Vol. 9, No. 3, September 2023.

Instead of directly copying the full paper, the project adapted the main idea into a simplified EVRP-TW-compatible repair mechanism.

## 2. Evidence of Progress

The project has moved from a basic baseline implementation to a much stronger feasibility-oriented method.

The baseline GA had zero feasible rate on all tested Week 3 benchmark groups. It usually served customers, but failed strict EVRP-TW feasibility because of battery and time-window violations.

The enhanced GA was tested on 20-customer, 50-customer, and 100-customer instances using 3 instance seeds and 3 algorithm seeds.

The latest enhanced GA results are:

| Customers | Stations | Runs | Feasible Rate | Avg Served | Avg Distance | Avg Runtime (s) | Avg Violations |
| --------: | -------: | ---: | ------------: | ---------: | -----------: | --------------: | -------------: |
|        20 |        4 |    9 |         0.667 |     20.000 |      681.113 |          92.328 |          0.333 |
|        50 |        8 |    9 |         0.667 |     50.000 |     1318.233 |         431.246 |          0.889 |
|       100 |       15 |    9 |         1.000 |    100.000 |     2555.290 |        1578.348 |          0.000 |

Compared with the baseline GA:

| Customers | Baseline Feasible Rate | Enhanced Feasible Rate | Baseline Avg Violations | Enhanced Avg Violations | Violation Reduction |
| --------: | ---------------------: | ---------------------: | ----------------------: | ----------------------: | ------------------: |
|        20 |                  0.000 |                  0.667 |                   7.778 |                   0.333 |               0.957 |
|        50 |                  0.000 |                  0.667 |                  15.778 |                   0.889 |               0.944 |
|       100 |                  0.000 |                  1.000 |                  23.000 |                   0.000 |               1.000 |

These results show clear progress:

1. The enhanced GA significantly improves feasible rate.
2. The enhanced GA strongly reduces total violations.
3. Battery and time-window violations are reduced substantially.
4. The method can now find feasible solutions for tested 20-customer, 50-customer, and 100-customer instances.
5. The project now has a reproducible experiment pipeline for running, summarizing, comparing, and analyzing results.

The main experiment commands are:

```bash
python -m scripts.run_week3_enhanced --seeds 0,1,2 --population-size 80 --generations 80
python -m scripts.summarize_week3_enhanced
python -m scripts.compare_week3_baseline_enhanced
python -m scripts.analyze_week3_errors
```

The main result files are:

```text
results/week3/enhanced_results.csv
results/week3/enhanced_summary.md
results/week3/baseline_vs_enhanced_comparison.md
results/week3/week3_error_analysis.md
results/week5/week5_checkpoint_results.md
```

## 3. Problems and Limitations

Although the enhanced GA improves feasibility significantly, several limitations remain.

### 3.1 Runtime is high

The biggest current limitation is runtime. The enhanced GA uses feasibility checking, battery repair, and reinsertion-based local improvement. These operations improve solution quality, but they also make the algorithm much slower.

Average runtime from the latest enhanced GA summary:

| Customers | Avg Runtime (s) |
| --------: | --------------: |
|        20 |          92.328 |
|        50 |         431.246 |
|       100 |        1578.348 |

The 100-customer experiments are especially expensive. This means the current enhanced GA is useful for demonstrating feasibility improvement, but it is not yet efficient enough for large-scale parameter tuning.

### 3.2 Distance increases

The enhanced GA produces longer routes than the baseline GA.

This is expected because the enhanced GA prioritizes strict feasibility. It may use more routes, insert charging stations, or choose longer paths to satisfy battery and time-window constraints.

The current project should not evaluate the method only by distance. For EVRP-TW, a shorter route is not useful if it is infeasible.

### 3.3 Feasibility and efficiency are not yet balanced

The enhanced GA currently focuses more on feasibility than distance optimization. A better method should balance:

- feasible rate;
- total violations;
- total distance;
- runtime;
- number of routes;
- number of served customers.

### 3.4 Some generated narrative text needs correction

During Week 5 consolidation, one issue was found: some older generated Markdown explanations still describe earlier experimental results. For example, some text says that both methods still have zero feasible rate or that 100-customer instances remain infeasible.

These statements are outdated. The latest summary tables show that the enhanced GA achieves 0.667 feasible rate on 20-customer and 50-customer instances and 1.000 feasible rate on 100-customer instances.

This is a documentation issue, not an algorithm issue. The result tables should be treated as the trusted source.

## 4. Next Step

The next research question should be:

> How can we keep the feasibility improvement of the enhanced GA while reducing runtime and distance?

The next step should not be to add random complexity. Instead, the project should improve the current method in a controlled way.

Recommended next steps:

1. Profile the enhanced GA to identify which operations are most expensive.
2. Reduce unnecessary calls to the strict checker during reinsertion repair.
3. Cache distance calculations to avoid repeated distance computation.
4. Limit reinsertion repair to promising chromosomes instead of applying it too often.
5. Make charging-station insertion more selective.
6. Add a lighter reproducibility setting, such as population size 30 and generations 30, for quick testing.
7. Keep the full 80-generation setting only for final comparison experiments.
8. Update outdated narrative text in generated result Markdown files.
9. Add clear instructions so another team member can reproduce the main experiments.

For Week 6, the most realistic direction is to optimize the enhanced GA rather than create a completely new algorithm. The current method already demonstrates strong feasibility improvement, so the next important research contribution is to make it faster and more stable.