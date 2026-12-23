# Vehicle and aerospace asset inventory
Measured on 22 December 2026 from the source files of the Demo_v18 project and the v19 work. Triangle counts are for the full model before distance models.

This is the first stage of the vehicle overhaul: the audit. **Nothing listed as an improvement below has been done yet** unless another report says so.

## What the audit shows
- The lunar lander is far ahead of everything else, with about 120,000 triangles and 1K to 2K texture sets.
- The rocket's upper stages, the escape tower, the recovery ship and the helicopter are the weakest.
- The rocket and the ground vehicles have **no texture maps at all**. Their surfaces are calculated in the shader. They stay sharp at any distance and cost no texture memory, but they have no rivets, labels or stringers.
- The game has **no space shuttle, no space station and no Saturn IB**. The historical archive names them, but no model exists.

## Launch vehicle
| Asset | Origin | Triangles | Size, m | Now | Work |
|---|---|---|---|---|---|
| SM_ED_Kademe1 | NASA model, own engines | 32,486 | 17.1 x 17.1 x 42.5 | Good shape. No text, rivets or stringers | Keep shape; panel detail and markings |
| SM_ED_Kademe2 | NASA model, cut | 2,664 | 11.0 x 11.0 x 32.2 | Smooth wall, simple engines | High: stringers, cable tunnels, ullage motors, engine detail |
| SM_ED_Kademe3 | NASA model, cut | 1,224 | 7.5 x 7.5 x 16.6 | Smooth wall, one simple engine | High: same |
| SM_ED_Adaptor | NASA model, cut | 312 | 7.5 x 7.5 x 6.7 | 312 triangles | High: panel joints |
| SM_ED_Gemi | NASA model, cut | 992 | 5.1 x 5.1 x 3.2 | Very coarse next to the re-entry capsule | High: use the detailed service module and capsule |
| SM_ED_KacisKulesi | NASA model, cut | 672 | 4.0 x 3.9 x 12.4 | Coarse truss | Medium: real truss and nozzles |

## Capsule and service module
| Asset | Origin | Triangles | Size, m | Now | Work |
|---|---|---|---|---|---|
| SM_ER_Kapsul | Own model | 2,632 | 3.9 x 3.9 x 3.3 | Windows, hatch and thrusters are not modelled | High |
| SM_ER_IsiKalkani | Own model, own shader | 2,048 | 3.9 x 3.9 x 0.4 | Heat glow and charring work | Keep |
| SM_ER_ServisModulu | NASA model | 9,192 | 3.9 x 3.9 x 6.8 | Good | Material only |

## Lander
| Asset | Origin | Triangles | Size, m | Now | Work |
|---|---|---|---|---|---|
| SM_A9_LM_Govde | Own model | 85,785 | 6.0 x 4.7 x 6.5 | The best vehicle in the project | Keep; dust on the lower part |
| SM_A9_LM_Bacak_On | Own model | 8,814 | 2.8 x 2.7 x 3.1 | Good | Keep |
| SM_EX_LM_Alt | Cut from the lander | 51,051 | 6.0 x 4.7 x 2.8 | Good | Keep |
| SM_EX_LM_Cikis | Cut from the lander | 35,054 | 4.5 x 4.1 x 4.5 | Good | Keep |

## Surface vehicles (new in the v19 source)
| Asset | Origin | Triangles | Size, m | Now | Work |
|---|---|---|---|---|---|
| SM_EX_Arac_Govde | Own model | 2,872 | 3.2 x 2.1 x 2.1 | Fits the Apollo rover layout; no decals or small bolts | Medium |
| SM_EX_Arac_Teker | Own model | 1,760 | 0.8 x 0.2 x 0.8 | Wire tyre is a texture | Medium |
| SM_MB_Yazici | Own model | 344 | 2.7 x 1.6 x 1.3 | Simple boxes | High: cables, joints, hydraulics |
| SM_MB_Kazici | Own model | 292 | 3.3 x 1.6 x 1.4 | Simple boxes | High |
| SM_MB_Tasiyici | Own model | 356 | 3.0 x 1.9 x 2.4 | Simple boxes | High |
| SM_MB_Kargo_K | Own model | 1,220 | 5.1 x 3.4 x 3.9 | Readable shape, little detail | Medium |
| SM_MB_Kargo_O | Own model | 1,508 | 9.1 x 6.1 x 5.8 | Readable shape, little detail | Medium |
| SM_MB_Kargo_B | Own model | 1,652 | 13.1 x 8.6 x 7.7 | Readable shape, little detail | Medium |

## Launch site
| Asset | Origin | Triangles | Size, m | Now | Work |
|---|---|---|---|---|---|
| SM_ED_Kule | NASA model | 17,474 | 57.1 x 48.6 x 138.0 | Good truss; no lamps, pipes or cabins | Medium |
| SM_ED_Kol | NASA model | 1,822 | 21.2 x 8.6 x 8.9 | Fair | Low |
| SM_ED_Paletli | NASA model, reduced to 7.5 % | 20,985 | 40.0 x 32.8 x 7.8 | Good from a distance | Low |
| SM_ED_Tanker | Own model | 1,744 | 9.6 x 2.3 x 3.1 | Box shapes | Medium |
| SM_ED_Itfaiye | Own model | 1,116 | 8.4 x 2.4 x 3.2 | Box shapes | Medium |
| SM_ED_Minibus | Own model | 972 | 5.6 x 2.1 x 2.5 | Box shapes | High: seen close before launch |
| SM_ED_Vinc | Own model | 1,608 | 12.7 x 2.4 x 3.5 | Box shapes | Medium |

## Recovery
| Asset | Origin | Triangles | Size, m | Now | Work |
|---|---|---|---|---|---|
| SM_ER_Helikopter | Own placeholder | 1,708 | 18.8 x 4.1 x 5.9 | Placeholder | High |
| SM_ER_Gemi | Own placeholder | 328 | 269.0 x 46.0 x 80.0 | 328 triangles | High |
| SM_ER_Sal | Own model | 1,308 | 4.1 x 2.6 x 0.5 | Simple | Medium |
| SM_ER_Parasut | Own model | 2,400 | 17.2 x 17.2 x 35.6 | Good, shape follows the simulation | Keep |

## 1957 chapter
| Asset | Origin | Triangles | Size, m | Now | Work |
|---|---|---|---|---|---|
| SM_PR_Roket | Own model | 3,928 | 4.4 x 4.4 x 37.1 | Film only | Medium |
| SM_PR_Motor | Own model | 19,056 | 4.4 x 4.4 x 2.1 | Good | Keep |
| SM_ZR_Kabin | Own model | 30,704 | 2.2 x 2.2 x 2.2 | Good | Keep |

## Texture resolution
| Set | Resolution | Used on |
|---|---|---|
| T_A9_MLI (gold foil) normal / mask | 2048 / 1024 | Lander, foil |
| T_A9_Alu | 1024 | Lander, metal |
| T_A9_Apollo_* (paint, fabric, handling marks) | 1024 | Cabin |
| Metal plate, painted shutter, fabric, brushed metal | 2048 | Cabin |
| Panel lettering T_IM_Etiket | 2048 x 1024 | Cabin |
| Heat shield before and after entry | 1344 x 756 | Capsule |
| Rocket, launch site, ground vehicles, rover, robots | none, calculated | see above |

No vehicle texture in the project is 4K today.

## Memory
A 4096 x 4096 map takes about 21 MB compressed with its smaller copies, an 8192 x 8192 map about 85 MB. A full set of three 8K maps would use 256 MB of the 450 MB target for one vehicle. The plan is therefore:

- one shared 4K detail set (seams, rivets, stringers) for all rocket and spacecraft skins
- one 4K sheet of labels and markings, in one channel
- 2K sets elsewhere, streamed by distance
- no 8K map until a measurement shows room for it
