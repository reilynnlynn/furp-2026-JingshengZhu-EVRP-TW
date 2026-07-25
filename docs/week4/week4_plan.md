# Week 4 Plan: Extend, Read More, and Explore New Experiments

## Project Context

This project studies the Electric Vehicle Routing Problem with Time Windows (EVRP-TW). By the end of Week 3, the project had implemented a baseline genetic algorithm and an enhanced genetic algorithm, generated benchmark instances, and compared their performance using repeated trials.

The Week 3 experiments showed that both methods were able to serve all customers, but both had a feasible rate of 0 under the strict EVRP-TW checker. Error analysis showed that the main sources of infeasibility were battery-related violations and time-window violations.

## Week 4 Objective

The goal of Week 4 is to extend the project beyond the Week 3 baseline comparison by reading related work and testing a more feasibility-oriented improvement.

The main research question for Week 4 is:

Can stronger constraint-handling strategies reduce EVRP-TW infeasibility, especially battery and time-window violations, compared with the Week 3 baseline and enhanced genetic algorithms?

## Planned Work

### 1. Read Related Work

Read at least one paper or technical source about EVRP, EVRP-TW, or constraint handling in vehicle routing heuristics.

The reading will focus on:

- how EVRP-TW solutions are represented;
- how charging stations are inserted;
- how time-window constraints are handled;
- how infeasible solutions are penalized or repaired;
- how experiments are designed and evaluated.

Deliverable:

- `docs/week4/paper_notes_template.md`
- one completed paper note, to be added after selecting a paper

### 2. Improve the Existing Method

Based on the Week 3 results, the next method should focus less on customer coverage and more on feasibility.

The planned improvement is a feasibility-oriented genetic algorithm variant, tentatively called Enhanced GA v2.

Possible improvements include:

- increasing penalties for battery violations;
- increasing penalties for time-window violations;
- adding route-level repair after decoding;
- inserting charging stations more aggressively;
- splitting long routes into shorter feasible routes;
- using a feasibility-first objective before minimizing distance.

Deliverables:

- `src/baselines/ga_enhanced_v2.py`
- `scripts/run_week4_enhanced_v2.py`
- `scripts/summarize_week4_enhanced_v2.py`

### 3. Run New Experiments

Run the new method on the same benchmark instances used in Week 3.

The experiments should compare:

- baseline GA;
- enhanced GA v1;
- enhanced GA v2.

The main metrics will be:

- feasible rate;
- average total violations;
- average battery violations;
- average time-window violations;
- average route count;
- average total distance;
- runtime.

Deliverables:

- `results/week4/enhanced_v2_results.csv`
- `results/week4/enhanced_v2_summary.csv`
- `results/week4/baseline_vs_enhanced_v1_vs_v2.csv`

### 4. Analyze Results

The analysis will focus on whether the new method improves feasibility-related metrics.

Important questions:

- Does Enhanced GA v2 reduce total violations?
- Does it reduce battery violations?
- Does it reduce time-window violations?
- Does it produce any fully feasible solutions?
- If feasible rate is still 0, which constraints remain the bottleneck?
- What tradeoff appears between distance minimization and feasibility?

Deliverable:

- `docs/week4/week4_summary.md`

## Expected Outcome

The expected outcome is not necessarily a perfect feasible solver. The main goal is to show a meaningful research iteration:

1. identify weaknesses in the Week 3 method;
2. read related work to understand possible improvements;
3. implement a targeted method extension;
4. evaluate whether the extension improves feasibility-related metrics;
5. explain the remaining limitations clearly.

## Success Criteria

Week 4 will be considered successful if the project can show at least one of the following:

- Enhanced GA v2 achieves a higher feasible rate than Week 3 methods;
- Enhanced GA v2 reduces average total violations;
- Enhanced GA v2 reduces battery violations;
- Enhanced GA v2 reduces time-window violations;
- the project produces a clear explanation of why feasibility remains difficult.

## Current Baseline From Week 3

The Week 3 experiments provide the reference point for Week 4.

Observed results:

- baseline GA feasible rate: 0;
- enhanced GA v1 feasible rate: 0;
- both methods served all customers;
- major infeasibility sources: battery violations and time-window violations;
- enhanced GA v1 reduced violations only slightly.

This suggests that the next improvement should not focus on customer coverage. It should focus on EVRP-TW constraint handling.