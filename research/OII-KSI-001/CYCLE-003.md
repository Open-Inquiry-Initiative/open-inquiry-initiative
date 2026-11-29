# OII-KSI-001 Cycle 003

The common verification interface accepted a transient heat-equation solution and rejected the same computation with a 1% diffusivity bias. The test uses a fixed interval, homogeneous Dirichlet boundaries, initial sine mode, diffusivity 0.2 and final time 0.1. An explicit Euler finite-difference evolution was compared against the continuum solution, the exact semidiscrete mode and the Euler modal amplification factor.

Spatial convergence orders were 1.99895 and 1.99974. Halving the time step at fixed spatial resolution reduced the time error by a factor of 2.00001. On the finest grid, temporal error was 1.95e-6 and 9.76e-7 for the two time steps versus a spatial error of 3.25e-5. The biased run disagreed with the pinned Euler solution by 1.62e-3 on the first grid, exceeding the 1e-10 tolerance. Raw fields for both runs are preserved.

G07 is **PASS WITH DOCUMENTED LIMITATIONS** for transfer from the steady Poisson benchmark to the transient heat benchmark. Comparative RAMI measurements, parameter sensitivity, physical validation and independent-party replication remain open. This is a single synthetic mode with fixed boundary and initial conditions. The other gate dispositions are recorded in Cycle 002. [Cycle 002](CYCLE-002.md)

Run `python -B thermal.py thermal-replay` from this directory with Python 3.11 or newer. The output directory must be new. The OCC packet records the reported outcome and artifact digests in the v1 format.
