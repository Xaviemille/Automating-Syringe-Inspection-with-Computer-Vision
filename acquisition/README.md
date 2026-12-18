# Acquisition

Scripts for the capture rig: a Basler acA800-510uc colour camera and a stepper motor that turns
the syringe, driven through a National Instruments DAQ card. Each run saves 48 PNG frames at 7.5°
steps (a full turn), 800×600 pixels, into its own `run_<date>_<time>` folder.

| File | What it is |
|---|---|
| `capture_syringe.py` | **The script used to collect the dataset.** Small GUI: Start, Stop, direction and speed. Fixed exposure (3000 µs) and gain, auto modes off, gamma 0.45 applied to match the Pylon viewer. |
| `stepper_motor_test.py` | Turns the motor without the camera, for testing the rig. |
| `y2daq.py` | DAQ wrapper from the School of Physics and Astronomy year 2 lab, University of Nottingham, included with permission. |

These need the hardware and NI-DAQmx drivers, so they only run on the lab PC.
