# Paper Notes Template

## Paper Information

Title:

Authors:

Year:

Venue or Source:

Link:

## Why This Paper Is Relevant

Explain why this paper is useful for the EVRP-TW project.

Possible points:

- it studies EVRP or EVRP-TW;
- it discusses charging station decisions;
- it handles time-window constraints;
- it uses metaheuristics such as genetic algorithms, tabu search, local search, or variable neighborhood search;
- it provides useful experimental metrics or benchmark design ideas.

## Problem Studied

Briefly describe the optimization problem studied in the paper.

Include:

- vehicle type;
- customer constraints;
- battery or energy constraints;
- charging station assumptions;
- time-window assumptions;
- objective function.

## Method Summary

Summarize the main method used in the paper.

Focus on:

- solution representation;
- initialization strategy;
- neighborhood or genetic operators;
- repair mechanisms;
- penalty function;
- charging station insertion;
- route construction;
- feasibility handling.

## Useful Ideas For This Project

List ideas that could be adapted into this project.

Possible ideas:

- stronger penalty weights for infeasible solutions;
- feasibility-first evaluation;
- repair step after route decoding;
- charging station insertion between distant nodes;
- route splitting when battery or time windows fail;
- local search after GA crossover and mutation;
- separate evaluation of distance and constraint violations.

## Experimental Design Notes

Summarize how the paper evaluates its method.

Include:

- benchmark instances;
- number of trials;
- compared methods;
- metrics;
- tables or figures used;
- runtime reporting;
- statistical comparison if available.

## What I Can Reuse In Week 4

Write concrete items that can be used in this project.

Examples:

- add battery violation penalty to GA fitness;
- add time-window violation penalty to GA fitness;
- compare methods by feasible rate and violation categories;
- report failed-case analysis instead of only best distance;
- test repeated random seeds.

## Limitations Or Questions

List things that are unclear, hard to implement, or different from this project.

Examples:

- the paper uses a different EVRP variant;
- the paper assumes full recharging only;
- the paper uses benchmark data not available in this project;
- the method is too complex for the current project timeline;
- the paper does not provide source code.

## Short Takeaway

Write a short summary of what this paper contributes to the project.

Example:

This paper suggests that EVRP-TW feasibility is difficult to obtain through distance-based optimization alone. Constraint-aware repair and penalty mechanisms are important for reducing battery and time-window violations.