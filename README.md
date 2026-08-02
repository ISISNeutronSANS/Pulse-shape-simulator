# Pulse-shape-simulator

This repository contains a Python script for simulating time-of-flight neutron pulse broadening and the resulting reconstructed wavelength spectra for a neutron instrument.

## Purpose

The script models the propagation of neutrons from a source to a detector at several flight-path distances. It generates a realistic distribution of neutron wavelengths and emission times, then computes the arrival-time distribution at each distance using the time-of-flight relation. The output is used to illustrate how moderator pulse shape and flight path length influence the observed pulse width and the reconstructed wavelength spectrum.

## What the script does

- Samples neutron wavelengths from a log-normal distribution to mimic a cold/thermal-like spectrum.
- Introduces emission-time jitter to represent moderator pulse broadening.
- Computes arrival times for different detector distances.
- Plots:
  - the arrival-time distributions at each distance
  - the reconstructed wavelength spectra obtained from the time-of-flight conversion
- Saves text files containing the histogram data for each distance as spectrum_L*.txt.

## Requirements

The script requires Python 3 with the following packages installed:

- numpy
- matplotlib

These can typically be installed with:

```bash
pip install numpy matplotlib
```

## Usage

Run the script from the repository root:

```bash
python time_of_flight_pulseshape_simulation.py
```

This will generate:

- a figure with two panels showing pulse broadening and reconstructed spectra
- text files named spectrum_L*.txt for each flight-path distance

## Notes

The main simulation parameters are defined near the top of the script, including:

- the number of simulated neutrons
- the list of detector distances
- the wavelength distribution parameters
- the emission-time width model

These values can be adjusted to match a specific instrument or experimental scenario.
