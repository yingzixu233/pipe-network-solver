# Hydraulic Network Simulation (C++)

[![build-and-test](https://github.com/yingzixu233/Hydraulic-Network-Simulation/actions/workflows/build.yml/badge.svg)](https://github.com/yingzixu233/Hydraulic-Network-Simulation/actions/workflows/build.yml)

A C++ library and console program that computes how water distributes through a pipe network, for example a village water-supply grid. Given the node positions, the water entering or leaving at each node, and the tube diameters, it assembles a linear system for the hydraulic head at every node and returns the flow in every tube.

*Computation in Engineering I, Technical University of Munich, pipe network assignment. The task sheet is in [docs/](docs/assignment_cie1_pipenetwork.pdf).*

![Solved example network: tube fluxes and flow directions](docs/figures/network_fluxes.png)

*The assignment's example network: 150 m³/s enter at nodes 0, 1 and 5 and leave at node 7. The solver's fluxes satisfy mass conservation at every node to 7 × 10⁻¹⁵ m³/s.*

## Method

**Single tube.** For laminar flow (Hagen–Poiseuille), the flow in a tube is proportional to the head difference between its ends:

$$q = B\,(h_a - h_b), \qquad B = \frac{\pi\, g\, d^4}{128\, \nu\, l}$$

with diameter $d$, length $l$, $g = 9.81\ \text{m/s}^2$ and kinematic viscosity $\nu = 10^{-6}\ \text{m}^2/\text{s}$ (water). $B$ is the tube's permeability.

**Network.** Mass conservation at every node gives one equation per node, $\mathbf{B}\,\mathbf{h} = \mathbf{Q}$, where each tube adds its $B$ to the global permeability matrix like a 1-D finite element:

| step | code in `PipeNetwork::computeFluxes` |
|---|---|
| 1. assemble $\mathbf B$: for every tube, $+B$ on both diagonal entries, $-B$ on the two off-diagonals | `B(id1,id1) += B_i; B(id1,id2) -= B_i; …` |
| 2. load vector: $Q_i = -$ (prescribed outflow at node $i$) | `Q[i] -= node.flow()` |
| 3. $\mathbf B$ is singular (heads are only defined up to a constant), so fix $h_0 = 0$ | zero row/column 0, `B(0,0) = 1`, `Q[0] = 0` |
| 4. solve for the heads $\mathbf h$ | `linalg::solve(B, Q)` |
| 5. flux in tube $(a,b)$: $q = B\,(h_a - h_b)$; positive means flow from $a$ to $b$ | post-processing loop |

## Input format

Plain text: number of nodes, number of tubes, then one line per node (`x y Q`, outflow positive, inflow negative) and one line per tube (`node1 node2 diameter`). Node ids are the 0-based line order. See [`data/pipedata.txt`](data/pipedata.txt):

```
8                  number of nodes
11                 number of tubes
   0    0  -50     node 0: x, y [m], Q [m³/s]   (inflow)
...
2000 1000  150     node 7                        (outflow)
0 1 0.5            tube 0: from node 0 to node 1, d = 0.5 m
...
```

## Build and run

Requirements: CMake ≥ 3.10 and a C++11 compiler (GCC, Clang or Visual Studio). Python with `matplotlib` only for the plot.

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release --parallel
ctest --test-dir build -C Release --output-on-failure    # unit tests: Node, Tube, PipeNetwork, linalg

./build/bin/main                                   # solves data/pipedata.txt, prints B, Q, h, q, writes fluxes.csv
./build/bin/main my_network.txt my_fluxes.csv      # any other network
python scripts/plot_network.py data/pipedata.txt fluxes.csv   # redraws docs/figures/network_fluxes.png
```

On Windows with Visual Studio the program is `build\bin\Release\main.exe`.

**Tested:** Ubuntu 24.04 with GCC 13 (96 assertions in 13 test cases pass). The CI builds and tests on Linux and Windows on every push.

### Example output (`fluxes.csv`)

| tube | 0→1 | 1→2 | 0→3 | 3→4 | 4→1 | 1→7 | 2→7 | 3→5 | 5→6 | 4→6 | 6→7 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| q [m³/s] | 30.64 | 36.54 | 19.36 | 31.18 | 7.59 | 51.68 | 36.54 | −11.82 | 38.18 | 23.59 | 61.77 |

The negative value means water in tube 3→5 actually flows from node 5 to node 3.

## Repository layout

```
├── library/
│   ├── inc/, src/      # Node, Tube, PipeNetwork, and the course's small linalg library
│   └── test/           # Catch2 unit tests (incl. a 9-node reference network)
├── drivers/main.cpp    # console program
├── data/pipedata.txt   # the assignment's example network
├── scripts/plot_network.py
├── external/catch/     # Catch2 single header
├── docs/               # task sheet, figure
└── CMakeLists.txt
```

## Library use

```cpp
#include "PipeNetwork.hpp"

cie::pipenetwork::PipeNetwork network("data/pipedata.txt");   // pass true as 2nd argument to print every step
std::vector<double> q = network.computeFluxes();              // one flux per tube, in input order
```

## Screenshots

<img width="1917" alt="screenshot 1" src="https://github.com/user-attachments/assets/596964a1-780e-430e-ad81-8f227198efe6" />
<img width="1923" alt="screenshot 2" src="https://github.com/user-attachments/assets/7621860b-7ba7-44ab-909e-501b15786033" />
<img width="1917" alt="screenshot 3" src="https://github.com/user-attachments/assets/87a5b8f5-7780-4afe-b31b-03c72d230751" />
