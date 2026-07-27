# Week 4 Method Extension Plan
## 1. Why Extend the Method

In Week 3, I completed experiments for the baseline GA and the enhanced GA, and also performed comparison and error analysis. The main findings were:

- both methods can serve all customers;
- however, under the strict EVRP-TW checker, the feasible rate is still 0;
- the main failures come from battery violations and time-window violations;
- therefore, the main problem is not customer coverage, but constraint feasibility.

This shows that ordinary GA operators such as random crossover, swap mutation, and simple repair are still not enough for EVRP-TW.

## 2. Goal of Week 4

The goal of Week 4 is not only to reduce distance, but more importantly to improve feasibility.

The method should try to:

1. reduce constraint violations first;
2. increase the feasible rate if possible;
3. keep distance competitive after feasibility improves;
4. make the algorithm more suitable for EVRP-TW, where feasibility is strongly constrained by battery and time windows.


## 3. Current Limitation of the Week 3 GA

From Week 3 results, the current GA has the following limitations:

- it can generate customer permutations, but it does not always produce feasible routes after decoding;
- it does not explicitly reason about battery feasibility during route construction;
- it does not strongly account for time-window compatibility;
- the repair strategy is too weak to consistently fix infeasible solutions.

So, even though the algorithm is able to produce full-service solutions, the strict checker still marks all solutions as infeasible.


## 4. Proposed Extension Idea

For Week 4, I will extend the GA into a more feasibility-oriented version.

The main idea is:

- keep the same GA framework;
- improve the decoding and repair process;
- add stronger feasibility-aware route construction;
- give higher priority to battery and time-window constraints.

A possible direction is:

- insert charging-station decisions more intelligently;
- repair routes when the vehicle cannot safely continue;
- avoid route segments that obviously violate time windows;
- use penalty terms or heuristic rules that discourage infeasible segments.

## 5. What I Need to Learn From the Papers

The two papers I read are used for inspiration, not for exact reproduction.

From them, I want to learn:

- how EVRP feasibility is handled in heuristic methods;
- how genetic algorithms can be adapted for routing with charging constraints;
- how constraint-aware construction or repair can improve solution quality;
- what kind of operators are useful for electric vehicle routing problems.

I do not need to reproduce the exact algorithm from the papers.  
I only need to extract ideas that can help me design a better GA for my project.

## 6. Week 4 Expected Output

By the end of Week 4, I expect to have:

- a clearer understanding of the main feasibility bottleneck in EVRP-TW;
- a new GA variant or improved decoding/repair strategy;
- new experiments comparing baseline, enhanced, and the new method;
- a short report explaining whether the extension improves feasibility.

## 7. Next Step

The next step is to design the first improved version of the GA and decide:

- what should be changed in the decoding process;
- what should be changed in the repair process;
- how to evaluate whether the new method is better.

This will be the basis for the Week 4 implementation.