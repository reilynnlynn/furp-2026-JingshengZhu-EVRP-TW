### Week 4 — 2026-06-29

**Attended this week's meeting:** Yes

**Progress this week**
- Reviewed the Week 3 experimental results and identified that the main weakness of the previous GA was feasibility, especially battery and time-window constraint violations.
- Read and discussed EVRP-TW related literature, including classical EVRP-TW work and the paper *Route Optimization of Electric Vehicles Based on Reinsertion Genetic Algorithm*.
- Learned that EVRP-TW cannot be solved effectively by distance minimization alone, because feasible routes must also satisfy customer service, battery capacity, charging station access, and time-window constraints.
- Extended the enhanced GA with a feasibility-oriented design instead of only optimizing travel distance.
- Added a simplified reinsertion-based repair idea inspired by the reinsertion genetic algorithm literature.
- Improved the enhanced GA by using more structured route adjustment rather than relying only on random mutation.
- Ran experiments on 20-customer, 50-customer, and 100-customer instances using the existing Week 3 evaluation framework.
- Compared the improved enhanced GA with the previous baseline GA and earlier enhanced GA results.
- Observed that the improved enhanced GA can now produce feasible solutions for both 20-customer and 50-customer instances under the strict EVRP-TW checker.
- Confirmed that the feasible rate improved from 0.000 to approximately 0.333 for both 20-customer and 50-customer instances.
- Found that the 100-customer instances are still difficult, although the number of violations was reduced compared with the baseline.
- Documented the Week 4 method extension and experiment summary.

**Challenges & blockers**
- The EVRP-TW constraints are strongly connected, so improving one part of the route does not always make the whole solution feasible.
- Battery feasibility, charging station insertion, and time-window feasibility are difficult to handle at the same time.
- The reinsertion-based repair improved feasibility, but it also increased runtime because more candidate route modifications need to be evaluated.
- The algorithm was able to find feasible solutions for small and medium instances, but it still could not find feasible solutions for 100-customer instances.
- Understanding the research papers was challenging at first, especially because the original methods are more complex than the simplified implementation used in this project.
- It was necessary to adapt the literature ideas carefully instead of directly copying the full paper method.

**Next steps**
- Improve the charging-station insertion logic so that routes can better recover from battery constraint violations.
- Add stronger time-window-aware repair or scheduling rules to reduce late-arrival violations.
- Investigate why the 100-customer instances remain infeasible and identify the most common remaining constraint violations.
- Try to make the reinsertion repair more efficient so that the enhanced GA can run faster on medium and large instances.
- Continue comparing the enhanced GA against the baseline using feasible rate, total violations, distance, runtime, and number of served customers.
- Prepare a clearer final explanation of how the Week 4 method was inspired by the reinsertion genetic algorithm literature.
- Decide whether to further improve the current GA or move toward final report writing after the Week 4 results are organized.

**Hours spent (optional):**
30

**Links (optional):**
- Enhanced GA implementation: `src/baselines/ga_enhanced.py`
- Week 3 enhanced experiment runner: `scripts/run_week3_enhanced.py`
- Week 3 enhanced summary script: `scripts/summarize_week3_enhanced.py`
- Baseline vs enhanced comparison script: `scripts/compare_week3_baseline_enhanced.py`
- Error analysis script: `scripts/analyze_week3_errors.py`
- Week 4 method extension plan: `docs/week4/week4_method_extension_plan.md`
- Week 4 experiment summary: `docs/week4/week4_experiment_summary.md`
- Meeting note: `2026-07-20`