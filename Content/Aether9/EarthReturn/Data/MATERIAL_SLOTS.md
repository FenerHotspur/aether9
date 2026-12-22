# Earth Return: material slots

Replace a mesh by importing the new one with the same slot names. `Tools/a9_er_kur.py` assigns the instances by slot name.

| Slot in the brief | Slot in project | Material |
|---|---|---|
| Command Module Exterior Albedo / Normal / Roughness | `CM_Exterior` | `MI_CommandModule_Exterior` (`Scorch`, `Glow`). No exterior normal or roughness map was supplied; roughness is derived |
| Command Module small parts | `CM_Detail` | `MI_CM_Detail` |
| Heat Shield Albedo / Normal / Roughness, Thermal Emissive | `HeatShield` | `MI_HeatShield_PreEntry`, `_DuringEntry`, `_PostEntry` (one master, driven live) |
| Window Material | none | Windows are part of the exterior image. Add a `CM_Window` slot when a detailed mesh arrives |
| Helicopter Body / Glass / Rotor / Exterior Detail | `Heli_Body`, `Heli_Glass`, `Heli_Rotor`, `Heli_Dark` | `MI_Heli_*` |
| Parachute Fabric | `Fabric` | `MI_Parachute_Main`, `MI_Parachute_Drogue` |
| Suspension Line | `Suspension_Line` | `MI_Suspension_Line` |
| Attachment | none | Lines meet at one point on the capsule top; no separate fitting is modelled |
| Service module | `SM_Body`, `SM_Panel`, `SM_Nozzle`, `SM_RCS`, `SM_Dark` | `MI_SM_*` |
