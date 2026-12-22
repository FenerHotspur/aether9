---
title: Every switch that can move, works
date: 2026-12-07
milestone: Switch inventory
category: COCKPIT
summary: An inventory of the cockpit switches and a live test — all 9 separate switches and all 19 DSKY keys are wired to the right systems.
media: breaker-panel
commit: 0b6783b
order: 2
---
A full count of the switches in the cockpit, and a test that each one does something real.

## Result

- **9 of 9** separate switches are live and connected to the right system: Bus A (avionics and
  backlight), Bus B (RCS authority and oxygen pump), RCS Quads 1–4, Engine Arm, Radar and O2.
- **19 of 19** DSKY keys are live.
- No switch is a dead prop. The remaining switches are moulded into the cockpit model itself;
  making them move would need new geometry, so they were left as they are for now.

## Checked

Tested by script in the editor's play mode (`Tools/a9_h1_salter.py`).
