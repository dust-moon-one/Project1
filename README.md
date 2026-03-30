# Graph Bridge Finding - CSCE500 Project

This project implements an efficient **$O(V+E)$** algorithm to find all bridges in an undirected graph, as part of the CSCE500 Algorithm Design & Analysis course.

## 🚀 Performance

- **Vertex Constraint ($n$):** Up to 10,000
- **Edge Constraint ($m$):** Up to 1,000,000
- **Execution Time:** ~1.29s for 1M edges (Python 3.11)

## 🛠️ Features

- **Tarjan's Algorithm:** Linear time complexity using DFS discovery and low-link values.
- **Interactive Visualizer:** A Pygame-based GUI to step through the algorithm logic.
- **Lexicographical Output:** Results are sorted according to project specifications.

## 📦 Usage

1. Run the core algorithm: `python code.py test.txt`
2. Run the visualizer: `python visualizer.py --complex`
