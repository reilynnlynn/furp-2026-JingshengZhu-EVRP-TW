# Paper Note: Route Optimization of Electric Vehicles Based on Reinsertion Genetic Algorithm

## Basic Information

- Title: Route Optimization of Electric Vehicles Based on Reinsertion Genetic Algorithm
- Authors: Chunhui Li, Yanfei Zhu, Kwang Y. Lee
- Venue: IEEE Transactions on Transportation Electrification
- Year: 2023
- Topic: Electric Vehicle Routing Problem with Time Windows using Remove-Reinsert Genetic Algorithm
- Role in this project: Method inspiration for improving my GA baseline

## Research Problem

This paper studies the Electric Vehicle Routing Problem with Time Windows. The authors focus on route optimization for electric vehicles under battery energy consumption, charging, vehicle capacity, and customer time-window constraints.

The paper argues that electric vehicle routing is harder than conventional vehicle routing because electric vehicles have limited battery capacity and may need charging during a route. In addition, customer time windows introduce service-quality requirements.

The goal of the paper is to reduce energy consumption and transportation cost while satisfying customer demand and route constraints.

## Main Method

The paper proposes a Remove-Reinsert Genetic Algorithm, called RI-GA.

The method improves the original GA mainly in three aspects:

1. Neighbor routing initialization
2. Relevance-based removal
3. Minimum energy consumption incremental reinsertion

The authors argue that the original GA can have poor random initialization and inefficient mutation. Random mutation can easily destroy useful route structures. RI-GA tries to make the mutation process more meaningful by removing selected customer nodes and reinserting them into better positions.

## Neighbor Routing Initialization

Instead of using fully random initialization, the paper uses a nearest-neighbor idea to generate higher-quality initial routes.

Starting from the depot, the algorithm selects one customer from a set of nearby customers as the next customer to visit. This keeps the initial route relatively short while preserving some randomness.

This is useful for my project because my baseline GA uses customer permutations. Better initialization may help produce better route structures earlier in the search.

## Remove-Reinsert Mutation

The core method of the paper is remove-reinsert mutation.

In the removal step, some customer nodes are removed from the route. Instead of removing customers completely at random, the paper uses a relevance measure. Customers that are close to each other or belong to the same route are considered more relevant and may be removed together.

In the reinsertion step, removed customers are inserted back into the route. The paper chooses insertion positions by considering the increase in energy consumption and feasibility constraints.

The key idea is that mutation should not be purely random. It should act more like a repair or local reconstruction operator.

## Experimental Findings

The paper reports that RI-GA performs better than the original GA.

Important reported results include:

- RI-GA converges faster than the original GA;
- RI-GA reduces routing cost;
- RI-GA reduces route distance on Solomon-type data;
- energy saving becomes more obvious when the number of customers increases;
- the improvement is more significant for larger and more complex routing problems.

These results support the idea that a standard GA needs problem-specific operators for EVRP-TW.

## Relation to My Project

This paper is directly related to my project because my current method is also based on GA.

In Week 3, my baseline and enhanced GA both served all customers, but the feasible rate remained zero. The main failures were battery violations and time-window violations. This suggests that the current GA operators are not strong enough for EVRP-TW feasibility.

The RI-GA paper suggests that a better GA should include:

- stronger initialization;
- repair-like mutation;
- removal and reinsertion of customer nodes;
- constraint-aware evaluation;
- energy or battery-aware objective terms.

This supports my Week 4 plan to develop a Feasibility-Oriented GA v2.

## Possible Ideas to Adapt

I do not plan to fully reproduce RI-GA in Week 4 because the full method includes a detailed energy consumption model, adaptive removal number, relevance removal, and minimum-energy reinsertion.

Instead, I can adapt a simplified version:

1. Add a nearest-neighbor-biased initialization.
2. Add stronger penalties for battery and time-window violations.
3. Add a simple remove-reinsert mutation that relocates one or several customers.
4. Prefer insertion positions that reduce battery and time-window violations.
5. Compare GA v2 against the baseline and enhanced GA from Week 3.

The most realistic Week 4 implementation is not a full RI-GA, but a simplified feasibility-oriented GA inspired by RI-GA.

## Limitations for My Project

The paper focuses strongly on energy consumption and uses a nonlinear energy consumption model. My current project uses a simpler EVRP-TW instance model and checker. Therefore, I should not directly copy the energy model.

Also, the paper uses MATLAB simulations and specific parameter settings, while my project uses Python and synthetic benchmark instances. Because of this, my goal should be methodological inspiration rather than direct reproduction.

## Short Takeaway

This paper shows that a standard GA can be improved for EVRP-TW by replacing purely random mutation with remove-reinsert operators. For my project, the main lesson is that GA should be constraint-aware. A useful Week 4 extension is to add a simplified remove-reinsert or repair mechanism to reduce battery and time-window violations.