# Paper Note: The Electric Vehicle Routing Problem with Time Windows and Recharging Stations

## Basic Information

- Title: The Electric Vehicle Routing Problem with Time Windows and Recharging Stations
- Authors: Michael Schneider, Andreas Stenger, Dominik Goeke
- Year: 2012 technical report / later published version
- Topic: Electric Vehicle Routing Problem with Time Windows and Recharging Stations
- Role in this project: Problem background and EVRP-TW formulation reference

## Research Problem

This paper studies the Electric Vehicle Routing Problem with Time Windows and Recharging Stations. The problem is motivated by last-mile delivery using battery electric vehicles. Compared with conventional vehicle routing problems, electric vehicles have limited battery capacity and may need to visit recharging stations during delivery routes.

The problem combines several constraints:

- each customer must be visited;
- vehicles have limited freight capacity;
- vehicles have limited battery capacity;
- customer service must respect time windows;
- vehicles may visit recharging stations;
- recharging takes time and affects the schedule.

This makes the problem more difficult than a standard VRPTW because route feasibility depends not only on the customer sequence, but also on charging station decisions and recharging time.

## Main Contribution

The paper introduces an E-VRPTW model that explicitly includes recharging stations and customer time windows. It also proposes a hybrid heuristic combining Variable Neighborhood Search and Tabu Search.

The main contributions are:

1. It formulates the E-VRPTW with battery capacity, vehicle capacity, time windows, and recharging stations.
2. It models recharging time as depending on the current battery level.
3. It proposes a hybrid VNS/TS heuristic for solving the problem.
4. It designs benchmark instances for E-VRPTW.
5. It shows that explicit constraint handling is important for producing feasible EV routes.

## Important Ideas for My Project

The most important idea for my project is that EVRP-TW feasibility depends on the interaction between battery constraints and time-window constraints.

In my Week 3 experiments, the baseline GA and enhanced GA served all customers, but the feasible rate remained zero. This observation is consistent with the paper's discussion: serving all customers is not enough for EVRP-TW. A solution must also satisfy battery feasibility, time-window feasibility, route structure, and capacity constraints.

Another useful idea is the use of a generalized cost function. Schneider et al. allow infeasible solutions during the search, but add penalty terms for constraint violations:

- capacity violation;
- time-window violation;
- battery violation;
- diversification penalty.

This suggests that my GA should not evaluate solutions only by distance. It should explicitly penalize battery and time-window violations.

## Relation to My Current Results

My current Week 3 results show:

- customer service coverage is high;
- feasible rate is zero;
- battery violations and time-window violations are the main causes of infeasibility.

This paper helps explain why this happens. A permutation-based GA can easily generate an ordering of customers, but EVRP-TW requires additional decisions about when and where to recharge. If charging station insertion and timing are not handled carefully, the route can still be infeasible even if every customer is visited.

Therefore, the Week 4 improvement should focus on stronger constraint handling rather than only reducing travel distance.

## Possible Method Inspiration

The paper motivates the following possible extensions for my project:

1. Add stronger penalty terms for battery and time-window violations.
2. Add a repair or decoder that inserts charging stations more carefully.
3. Evaluate solutions using a feasibility-oriented objective rather than only total distance.
4. Track separate violation categories during experiments.

For Week 4, I plan to use these ideas to design a Feasibility-Oriented GA v2.

## Limitations for My Project

The paper's full method is a hybrid VNS/TS algorithm, which is more complex than my current GA framework. Fully implementing VNS/TS is outside the scope of my current project stage.

Instead, I will use the paper mainly as a conceptual reference for EVRP-TW constraint handling. The most useful part for my implementation is the penalty-based evaluation idea, especially for battery and time-window violations.

## Short Takeaway

EVRP-TW is difficult because battery, charging, and time-window constraints interact with each other. A solution that visits all customers can still be infeasible. Therefore, a GA for EVRP-TW needs explicit constraint-aware evaluation or repair mechanisms.