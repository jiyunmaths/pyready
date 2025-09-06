# Ready: A Python Reaction–Diffusion Simulation

This project is a Python implementation of the Ready GUI using wxPython. It provides a lightweight translation of the original C++ application, offering a starting point for experiments and gradual feature additions.

## Overview

- **GUI Framework:** Built using wxPython. The main application bootstrap is implemented in [`src/app.py`](src/app.py) and the main window in [`src/frame.py`](src/frame.py).
- **Core Simulation:** The abstract base for reaction–diffusion systems is available in [`src/abstract_rd.py`](src/abstract_rd.py).
- **XML Data Handling:** XML utilities for reading and writing simulation data can be found in [`src/io_xml.py`](src/io_xml.py).
- **Panels:** Placeholder panels for various views are provided in [`src/panels.py`](src/panels.py).

## Getting Started

1. Install Python and wxPython.
2. Run the application using:
    ```sh
    python -m src.app
    ```

## Project Structure

## This project is still in development. 