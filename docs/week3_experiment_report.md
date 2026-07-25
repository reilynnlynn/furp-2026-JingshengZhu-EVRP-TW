# Week 3 Experiment Report: Baseline and Enhanced GA for EVRP-TW

## 1. Objective

The objective of Week 3 is to implement and evaluate genetic algorithm based methods for the Electric Vehicle Routing Problem with Time Windows (EVRP-TW).

The main goals are:

1. Build a baseline GA solver for EVRP-TW.
2. Run experiments on benchmark instances with different customer sizes.
3. Implement an enhanced GA variant with more constraint-aware evaluation.
4. Compare the baseline and enhanced methods using distance, feasibility, constraint violations, and runtime.
5. Analyze failed cases and identify the main causes of infeasibility.

## 2. Problem Setting

EVRP-TW extends the classical vehicle routing problem by adding electric vehicle related constraints and customer service time windows.

A solution must satisfy several requirements:

- Each customer should be served exactly once.
- Vehicle capacity should not be exceeded.
- Vehicles must have enough battery energy to travel between nodes.
- Charging stations may be used to restore battery energy.
- Each customer must be visited within its time window.
- Vehicles should start from and return to the depot.

A solution is considered feasible only if all these constraints are satisfied simultaneously.


## 3. Benchmark Instances

The experiments use Week 3 benchmark instances with three customer scales:

| Customer Count | Station Count | Number of Runs |
| -------------: | ------------: | -------------: |
|             20 |             4 |              9 |
|             50 |             8 |              9 |
|            100 |            15 |              9 |

For each customer size, experiments were run with three random seeds and multiple instance variants, resulting in 9 runs per size for each algorithm.

The tested algorithms are:

1. **Baseline GA**
2. **Enhanced GA**

Both algorithms were evaluated using the same checker and the same output metrics.

## 4. Baseline GA

The baseline GA uses a customer permutation representation. Each chromosome is a permutation of customer IDs. The algorithm includes standard GA components:

- Initial population generation
- Fitness evaluation
- Tournament selection
- Ordered crossover
- Swap or inversion mutation
- Elitism
- Route decoding
- Basic repair or penalty handling

The baseline GA is expected to serve all customers, but it does not guarantee full feasibility under strict EVRP-TW constraints.

### Baseline Summary

| Customers | Runs | Feasible Rate | Avg Served Customers | Avg Distance | Avg Total Violations | Avg Battery Violations | Avg Time-Window Violations |
| --------: | ---: | ------------: | -------------------: | -----------: | -------------------: | ---------------------: | -------------------------: |
|        20 |    9 |         0.000 |               20.000 |      545.271 |                7.778 |                  5.556 |                      7.778 |
|        50 |    9 |         0.000 |               50.000 |     1148.940 |               15.778 |                  9.222 |                     15.778 |
|       100 |    9 |         0.000 |              100.000 |     1898.282 |               23.000 |                 11.667 |                     23.000 |

The baseline GA successfully served all customers on average for all tested sizes. However, the feasible rate was 0. This means that although the algorithm could construct complete routes, the routes violated at least one strict EVRP-TW constraint.

The main violations were time-window violations and battery violations.


## 5. Enhanced GA

The enhanced GA was implemented to improve constraint handling compared with the baseline GA. It uses a more constraint-aware evaluation strategy and gives more attention to infeasibility during search.

The purpose of the enhanced version is not necessarily to solve all instances perfectly, but to test whether stronger constraint awareness can reduce the number of violations.

### Enhanced GA Summary

| Customers | Runs | Feasible Rate | Avg Served Customers | Avg Distance | Avg Total Violations | Avg Battery Violations | Avg Time-Window Violations |
| --------: | ---: | ------------: | -------------------: | -----------: | -------------------: | ---------------------: | -------------------------: |
|        20 |    9 |         0.000 |               20.000 |      572.240 |                7.444 |                  5.222 |                      7.444 |
|        50 |    9 |         0.000 |               50.000 |     1171.130 |               15.778 |                  9.333 |                     15.778 |
|       100 |    9 |         0.000 |              100.000 |     1903.618 |               22.333 |                 11.556 |                     22.333 |

The enhanced GA also served all customers on average. Compared with the baseline, it slightly reduced violations on the 20-customer and 100-customer instances, but the improvement was modest.

The feasible rate remained 0 under the strict feasibility checker.

## 6. Baseline vs Enhanced Comparison

The following table compares the average violation counts and distance changes between the baseline and enhanced GA.

| Customers | Baseline Total Viol. | Enhanced Total Viol. | Change | Battery Change | Time-Window Change | Distance Change | Interpretation                                                |
| --------: | -------------------: | -------------------: | -----: | -------------: | -----------------: | --------------: | ------------------------------------------------------------- |
|        20 |                7.778 |                7.444 | -0.334 |         -0.334 |             -0.334 |          26.969 | Enhanced reduces violations, but increases distance.          |
|        50 |               15.778 |               15.778 |  0.000 |          0.111 |              0.000 |          22.190 | Enhanced has similar violation level to baseline.             |
|       100 |               23.000 |               22.333 | -0.667 |         -0.111 |             -0.667 |           5.336 | Enhanced reduces violations slightly, but increases distance. |

The enhanced GA reduced total violations for the 20-customer and 100-customer cases. However, the reduction was small. For the 50-customer case, the total violation level was the same as the baseline.

The enhanced GA also produced slightly longer routes on average. This suggests a trade-off between reducing constraint violations and minimizing travel distance.


## 7. Error Analysis

The error analysis shows that the dominant failure type is time-window violation for all tested customer sizes and both algorithms.

| Algorithm | Customers | Feasible Rate | Avg Total Violations | Battery Viol. | Time-Window Viol. | Dominant Failure |
| --------- | --------: | ------------: | -------------------: | ------------: | ----------------: | ---------------- |
| baseline  |        20 |         0.000 |                7.778 |         5.556 |             7.778 | time_window      |
| enhanced  |        20 |         0.000 |                7.444 |         5.222 |             7.444 | time_window      |
| baseline  |        50 |         0.000 |               15.778 |         9.222 |            15.778 | time_window      |
| enhanced  |        50 |         0.000 |               15.778 |         9.333 |            15.778 | time_window      |
| baseline  |       100 |         0.000 |               23.000 |        11.667 |            23.000 | time_window      |
| enhanced  |       100 |         0.000 |               22.333 |        11.556 |            22.333 | time_window      |

The failed cases are mainly caused by two coupled constraints:

1. **Time-window constraint**

   Vehicles may arrive at customers too late because routes are long or because charging station visits increase travel and service time.

2. **Battery constraint**

   Vehicles may not have enough remaining energy to complete route segments or return to the depot without better charging station insertion.

These two constraints interact with each other. Adding charging stations can improve battery feasibility, but it may also increase arrival time and cause time-window violations. On the other hand, aggressively minimizing travel time may reduce lateness but can make battery feasibility harder.

Therefore, simple GA operators and penalty-based evaluation are not sufficient to guarantee feasible EVRP-TW solutions.


## 8. Discussion

The experimental results show that both baseline and enhanced GA can construct complete routes that serve all customers. This means the permutation-based representation is useful for customer coverage.

However, the zero feasible rate indicates that strict EVRP-TW feasibility is much harder than simply serving all customers. The algorithms need to satisfy customer coverage, capacity, battery, charging, and time-window constraints at the same time.

The enhanced GA provides only limited improvement. This suggests that changing the fitness function alone is not enough. More EVRP-TW-specific mechanisms are needed, such as:

- Better route decoding
- Time-window-aware customer insertion
- Battery-aware charging station insertion
- Route splitting based on both time and energy feasibility
- Local search operators that reduce lateness
- Repair operators for infeasible routes

The results are still useful because they clearly identify the main bottleneck of the current solver: time-window feasibility and battery feasibility.

---

## 9. Limitations

This Week 3 implementation has several limitations:

1. The GA representation is based mainly on customer permutations, so charging and timing decisions are not directly encoded in the chromosome.
2. The repair mechanism is still relatively simple.
3. The enhanced GA improves constraint awareness, but it does not fully repair infeasible solutions.
4. The current methods achieve zero feasible rate under the strict checker.
5. Runtime increases with instance size, especially for 100-customer instances.

These limitations motivate future work on stronger decoding, repair, and hybrid local search methods.


## 10. Conclusion

In Week 3, a baseline GA and an enhanced GA were implemented and evaluated for EVRP-TW. Both methods successfully served all customers on average across 20-, 50-, and 100-customer benchmark instances.

However, both methods had zero feasible rate under the strict EVRP-TW checker. The error analysis shows that the main causes of infeasibility are time-window violations and battery violations.

The enhanced GA slightly reduced total violations on some instance sizes, especially the 20-customer and 100-customer cases, but the improvement was modest and came with slightly longer travel distances.

Overall, the experiments show that simple GA-based methods can generate complete routes, but stronger EVRP-TW-specific repair and decoding strategies are necessary to obtain fully feasible solutions.


## 11. Next Steps

Future work should focus on:

1. Designing a better EVRP-TW decoder.
2. Inserting charging stations based on both battery and time-window feasibility.
3. Splitting routes when time-window or battery constraints are likely to be violated.
4. Adding local search operators to reduce lateness.
5. Testing stronger hybrid methods that combine GA with repair heuristics.
