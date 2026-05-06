# GeoChem-std run report

- Input: `/workspaces/geochem-std/data/DrillHoleAssays.csv`
- Output CSV: `out.csv`
- Rows: 138184
- Input columns: 101
- Encoding: `utf-8-sig`
- Delimiter: `','`
- BDL policy: `half-min`

## Fatal errors
- Multiple source columns map to Ni_ppm: Ni_Mineralization_Present, Ni_Best_ppm, Ni_ICP_ppm, Ni_OL_pct
- Multiple source columns map to Au_ppm: Au_Best_ppm, Au_PA_ppm, Au_FA_ppm, Au_ICP_ppm, Au_OL_ppm
- Multiple source columns map to Ag_ppm: Ag_Best_ppm, Ag_FA_ppm, Ag_ICP_ppm, Ag_OL_ppm
- Multiple source columns map to As_ppm: As_Best_ppm, As_ICP_ppm, As_OL_pct
- Multiple source columns map to Cu_ppm: Cu_Best_ppm, Cu_ICP_ppm, Cu_OL_pct
- Multiple source columns map to Pb_ppm: Pb_Best_ppm, Pb_ICP_ppm, Pb_OL_pct
- Multiple source columns map to Zn_ppm: Zn_Best_ppm, Zn_ICP_ppm, Zn_OL_pct

## Metadata header mappings
| Canonical | Source | Rule | Confidence |
| --- | --- | --- | --- |
| FROM_DEPTH | `From_m` | exact-alias | 1.00 |
| HOLE_ID | `Hole` | exact-alias | 1.00 |
| SAMPLE_ID | `Sample` | exact-alias | 1.00 |
| TO_DEPTH | `To_m` | exact-alias | 1.00 |

### Ambiguous metadata candidates (rejected)
| Canonical | Source | Rule | Confidence |
| --- | --- | --- | --- |
| SAMPLE_ID | `DHSample` | substring | 0.80 |
| SAMPLE_ID | `Sample_Type` | substring | 0.74 |
| SAMPLE_ID | `Lab` | substring | 0.74 |
| TO_DEPTH | `Stope_Fill_Material` | substring | 0.55 |

## Analyte conversions
| Canonical | Source | Species | Type | Source unit | Unit→ppm | Oxide factor |
| --- | --- | --- | --- | --- | --- | --- |
| Al_ppm | `Al_ICP_pct` | Al | element | pct | 10000 | — |
| B_ppm | `B_ICP_ppm` | B | element | ppm | 1 | — |
| Ba_ppm | `Ba_ICP_ppm` | Ba | element | ppm | 1 | — |
| Be_ppm | `Be_ICP_ppm` | Be | element | ppm | 1 | — |
| Bi_ppm | `Bi_ICP_ppm` | Bi | element | ppm | 1 | — |
| Ca_ppm | `Ca_ICP_pct` | Ca | element | pct | 10000 | — |
| Cd_ppm | `Cd_ICP_ppm` | Cd | element | ppm | 1 | — |
| Ce_ppm | `Ce_ICP_ppm` | Ce | element | ppm | 1 | — |
| Co_ppm | `Co_ICP_ppm` | Co | element | ppm | 1 | — |
| Cr_ppm | `Cr_ICP_ppm` | Cr | element | ppm | 1 | — |
| Cs_ppm | `Cs_ICP_ppm` | Cs | element | ppm | 1 | — |
| Fe_ppm | `Fe_ICP_pct` | Fe | element | pct | 10000 | — |
| Ga_ppm | `Ga_ICP_ppm` | Ga | element | ppm | 1 | — |
| Ge_ppm | `Ge_ICP_ppm` | Ge | element | ppm | 1 | — |
| Hf_ppm | `Hf_ICP_ppm` | Hf | element | ppm | 1 | — |
| Hg_ppm | `Hg_ICP_ppm` | Hg | element | ppm | 1 | — |
| In_ppm | `In_ICP_ppm` | In | element | ppm | 1 | — |
| K_ppm | `K_ICP_pct` | K | element | pct | 10000 | — |
| La_ppm | `La_ICP_ppm` | La | element | ppm | 1 | — |
| Li_ppm | `Li_ICP_ppm` | Li | element | ppm | 1 | — |
| Mg_ppm | `Mg_ICP_pct` | Mg | element | pct | 10000 | — |
| Mn_ppm | `Mn_ICP_ppm` | Mn | element | ppm | 1 | — |
| Mo_ppm | `Mo_ICP_ppm` | Mo | element | ppm | 1 | — |
| Na_ppm | `Na_ICP_pct` | Na | element | pct | 10000 | — |
| Nb_ppm | `Nb_ICP_ppm` | Nb | element | ppm | 1 | — |
| P_ppm | `P_ICP_ppm` | P | element | ppm | 1 | — |
| Pd_ppm | `Pd_ICP_ppm` | Pd | element | ppm | 1 | — |
| Po_ppm | `PO` | Po | element | _unknown_ | 1 | — |
| Pt_ppm | `Pt_ICP_ppm` | Pt | element | ppm | 1 | — |
| Rb_ppm | `Rb_ICP_ppm` | Rb | element | ppm | 1 | — |
| Re_ppm | `Re_ICP_ppm` | Re | element | ppm | 1 | — |
| S_ppm | `S_ICP_pct` | S | element | pct | 10000 | — |
| Sb_ppm | `Sb_ICP_ppm` | Sb | element | ppm | 1 | — |
| Sc_ppm | `Sc_ICP_ppm` | Sc | element | ppm | 1 | — |
| Se_ppm | `Se_ICP_ppm` | Se | element | ppm | 1 | — |
| Sn_ppm | `Sn_ICP_ppm` | Sn | element | ppm | 1 | — |
| Sr_ppm | `Sr_ICP_ppm` | Sr | element | ppm | 1 | — |
| Ta_ppm | `Ta_ICP_ppm` | Ta | element | ppm | 1 | — |
| Te_ppm | `Te_ICP_ppm` | Te | element | ppm | 1 | — |
| Th_ppm | `Th_ICP_ppm` | Th | element | ppm | 1 | — |
| Ti_ppm | `Ti_ICP_pct` | Ti | element | pct | 10000 | — |
| Tl_ppm | `Tl_ICP_ppm` | Tl | element | ppm | 1 | — |
| U_ppm | `U_ICP_ppm` | U | element | ppm | 1 | — |
| V_ppm | `V_ICP_ppm` | V | element | ppm | 1 | — |
| W_ppm | `W_ICP_ppm` | W | element | ppm | 1 | — |
| Y_ppm | `Y_ICP_ppm` | Y | element | ppm | 1 | — |
| Zr_ppm | `Zr_ICP_ppm` | Zr | element | ppm | 1 | — |

### Unresolved units
- `PO` — unit could not be inferred from header

### Duplicate analyte targets (FAIL — manual review required)
- `Ni_ppm` derived from multiple sources: `Ni_Mineralization_Present`, `Ni_Best_ppm`, `Ni_ICP_ppm`, `Ni_OL_pct`
- `Au_ppm` derived from multiple sources: `Au_Best_ppm`, `Au_PA_ppm`, `Au_FA_ppm`, `Au_ICP_ppm`, `Au_OL_ppm`
- `Ag_ppm` derived from multiple sources: `Ag_Best_ppm`, `Ag_FA_ppm`, `Ag_ICP_ppm`, `Ag_OL_ppm`
- `As_ppm` derived from multiple sources: `As_Best_ppm`, `As_ICP_ppm`, `As_OL_pct`
- `Cu_ppm` derived from multiple sources: `Cu_Best_ppm`, `Cu_ICP_ppm`, `Cu_OL_pct`
- `Pb_ppm` derived from multiple sources: `Pb_Best_ppm`, `Pb_ICP_ppm`, `Pb_OL_pct`
- `Zn_ppm` derived from multiple sources: `Zn_Best_ppm`, `Zn_ICP_ppm`, `Zn_OL_pct`

## Nullity and data quality
| Column | Total | OK | Missing | BDL | Invalid | Null % | BDL % |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Al_ppm | 138184 | 103073 | 35111 | 0 | 0 | 25.41% | 0.00% |
| B_ppm | 138184 | 0 | 138184 | 0 | 0 | 100.00% | 0.00% |
| Ba_ppm | 138184 | 95331 | 35111 | 7742 | 0 | 25.41% | 5.60% |
| Be_ppm | 138184 | 102157 | 35111 | 916 | 0 | 25.41% | 0.66% |
| Bi_ppm | 138184 | 83634 | 35111 | 19439 | 0 | 25.41% | 14.07% |
| Ca_ppm | 138184 | 103073 | 35111 | 0 | 0 | 25.41% | 0.00% |
| Cd_ppm | 138184 | 101008 | 35111 | 2065 | 0 | 25.41% | 1.49% |
| Ce_ppm | 138184 | 103073 | 35111 | 0 | 0 | 25.41% | 0.00% |
| Co_ppm | 138184 | 103073 | 35111 | 0 | 0 | 25.41% | 0.00% |
| Cr_ppm | 138184 | 102943 | 35111 | 130 | 0 | 25.41% | 0.09% |
| Cs_ppm | 138184 | 102958 | 35111 | 115 | 0 | 25.41% | 0.08% |
| Fe_ppm | 138184 | 103073 | 35111 | 0 | 0 | 25.41% | 0.00% |
| Ga_ppm | 138184 | 103073 | 35111 | 0 | 0 | 25.41% | 0.00% |
| Ge_ppm | 138184 | 70310 | 35111 | 32763 | 0 | 25.41% | 23.71% |
| Hf_ppm | 138184 | 101524 | 35111 | 1549 | 0 | 25.41% | 1.12% |
| Hg_ppm | 138184 | 0 | 138184 | 0 | 0 | 100.00% | 0.00% |
| In_ppm | 138184 | 102980 | 35111 | 93 | 0 | 25.41% | 0.07% |
| K_ppm | 138184 | 88734 | 35111 | 14339 | 0 | 25.41% | 10.38% |
| La_ppm | 138184 | 82130 | 35111 | 20943 | 0 | 25.41% | 15.16% |
| Li_ppm | 138184 | 103070 | 35111 | 3 | 0 | 25.41% | 0.00% |
| Mg_ppm | 138184 | 103073 | 35111 | 0 | 0 | 25.41% | 0.00% |
| Mn_ppm | 138184 | 103073 | 35111 | 0 | 0 | 25.41% | 0.00% |
| Mo_ppm | 138184 | 101382 | 35111 | 1691 | 0 | 25.41% | 1.22% |
| Na_ppm | 138184 | 100025 | 35111 | 3048 | 0 | 25.41% | 2.21% |
| Nb_ppm | 138184 | 99201 | 35111 | 3872 | 0 | 25.41% | 2.80% |
| P_ppm | 138184 | 101782 | 35111 | 1291 | 0 | 25.41% | 0.93% |
| Pd_ppm | 138184 | 483 | 137618 | 83 | 0 | 99.59% | 0.06% |
| Po_ppm | 138184 | 0 | 10446 | 0 | 127738 | 7.56% | 0.00% |
| Pt_ppm | 138184 | 384 | 137618 | 182 | 0 | 99.59% | 0.13% |
| Rb_ppm | 138184 | 101815 | 35111 | 1258 | 0 | 25.41% | 0.91% |
| Re_ppm | 138184 | 35306 | 35111 | 67767 | 0 | 25.41% | 49.04% |
| S_ppm | 138184 | 102111 | 35111 | 962 | 0 | 25.41% | 0.70% |
| Sb_ppm | 138184 | 103003 | 35111 | 70 | 0 | 25.41% | 0.05% |
| Sc_ppm | 138184 | 103073 | 35111 | 0 | 0 | 25.41% | 0.00% |
| Se_ppm | 138184 | 65706 | 35111 | 37367 | 0 | 25.41% | 27.04% |
| Sn_ppm | 138184 | 61726 | 35111 | 41347 | 0 | 25.41% | 29.92% |
| Sr_ppm | 138184 | 103073 | 35111 | 0 | 0 | 25.41% | 0.00% |
| Ta_ppm | 138184 | 43423 | 35111 | 59650 | 0 | 25.41% | 43.17% |
| Te_ppm | 138184 | 40414 | 35111 | 62659 | 0 | 25.41% | 45.34% |
| Th_ppm | 138184 | 102663 | 35111 | 410 | 0 | 25.41% | 0.30% |
| Ti_ppm | 138184 | 103054 | 35111 | 19 | 0 | 25.41% | 0.01% |
| Tl_ppm | 138184 | 77248 | 35111 | 25825 | 0 | 25.41% | 18.69% |
| U_ppm | 138184 | 46776 | 35111 | 56297 | 0 | 25.41% | 40.74% |
| V_ppm | 138184 | 103073 | 35111 | 0 | 0 | 25.41% | 0.00% |
| W_ppm | 138184 | 101960 | 35111 | 1113 | 0 | 25.41% | 0.81% |
| Y_ppm | 138184 | 103073 | 35111 | 0 | 0 | 25.41% | 0.00% |
| Zr_ppm | 138184 | 102899 | 35111 | 174 | 0 | 25.41% | 0.13% |

## Unrecognised columns
- `DHProject`
- `DHSample`
- `Interval_Length`
- `Core_Size`
- `VG_Present`
- `Graphite_Present`
- `Stope_Fill_Material`
- `Sample_Type`
- `Project`
- `Weight_kg`
- `Lab`
- `Certificate`
- `Date_Received`
- `Date_Finalized`
- `Method`
- `Lab2`
- `Certificate2`
- `Date_Received2`
- `Date_Finalized2`
- `PO2`
- `Method2`
- `Comments`
- `Source`
- `Logger`
- `Timestamp`

## Problematic row preview
```
DHProject,DHSample,Hole,From_m,To_m,Interval_Length,Core_Size,VG_Present,Graphite_Present,Stope_Fill_Material,Ni_Mineralization_Present,Sample_Type,Project,Sample,Weight_kg,Au_Best_ppm,Ag_Best_ppm,As_Best_ppm,Cu_Best_ppm,Ni_Best_ppm,Pb_Best_ppm,Zn_Best_ppm,Au_PA_ppm,Au_FA_ppm,Ag_FA_ppm,Au_ICP_ppm,Ag_ICP_ppm,Al_ICP_pct,As_ICP_ppm,B_ICP_ppm,Ba_ICP_ppm,Be_ICP_ppm,Bi_ICP_ppm,Ca_ICP_pct,Cd_ICP_ppm,Ce_ICP_ppm,Co_ICP_ppm,Cr_ICP_ppm,Cs_ICP_ppm,Cu_ICP_ppm,Fe_ICP_pct,Ga_ICP_ppm,Ge_ICP_ppm,Hf_ICP_ppm,Hg_ICP_ppm,In_ICP_ppm,K_ICP_pct,La_ICP_ppm,Li_ICP_ppm,Mg_ICP_pct,Mn_ICP_ppm,Mo_ICP_ppm,Na_ICP_pct,Nb_ICP_ppm,Ni_ICP_ppm,P_ICP_ppm,Pb_ICP_ppm,Pd_ICP_ppm,Pt_ICP_ppm,Rb_ICP_ppm,Re_ICP_ppm,S_ICP_pct,Sb_ICP_ppm,Sc_ICP_ppm,Se_ICP_ppm,Sn_ICP_ppm,Sr_ICP_ppm,Ta_ICP_ppm,Te_ICP_ppm,Th_ICP_ppm,Ti_ICP_pct,Tl_ICP_ppm,U_ICP_ppm,V_ICP_ppm,W_ICP_ppm,Y_ICP_ppm,Zn_ICP_ppm,Zr_ICP_ppm,Au_OL_ppm,Ag_OL_ppm,As_OL_pct,Cu_OL_pct,Ni_OL_pct,Pb_OL_pct,Zn_OL_pct,Lab,Certificate,Date_Received,Date_Finalized,PO,Method,Lab2,Certificate2,Date_Received2,Date_Finalized2,PO2,Method2,Comments,Source,Logger,Timestamp
GCL,X027938,KAD17-003,14.5,16.5,2,HQ,FALSE,FALSE,FALSE,FALSE,HCORE,GCL,X027938,6.02,0.017,,,,,,,,0.017,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,Val d'Or,SD17267959,2017-12-04,2017-12-23,GC-2017-184c,PREP-31BY;Au-AA24,,,,,,,,C:\Users\Amelia\Dropbox\Kerr Addison Project_GC2015\D Project Data\D4 Geochem\2017 Certificates\SD17267959 - GC-2017-184c\SD17267959.XLS,Rainbow,2017-12-23 20:30:20
GCL,X027939,KAD17-003,16.5,18,1.5,HQ,FALSE,FALSE,FALSE,FALSE,HCORE,GCL,X027939,5.72,0.0025,,,,,,,,-0.005,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,Val d'Or,SD17267959,2017-12-04,2017-12-23,GC-2017-184c,PREP-31BY;Au-AA24,,,,,,,,C:\Users\Amelia\Dropbox\Kerr Addison Project_GC2015\D Project Data\D4 Geochem\2017 Certificates\SD17267959 - GC-2017-184c\SD17267959.XLS,Rainbow,2017-12-23 20:30:20
GCL,X027941,KAD17-003,18,20,2,HQ,FALSE,FALSE,FALSE,FALSE,HCORE,GCL,X027941,7.81,0.005,,,,,,,,0.005,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,Val d'Or,SD17267959,2017-12-04,2017-12-23,GC-2017-184c,PREP-31BY;Au-AA24,,,,,,,,C:\Users\Amelia\Dropbox\Kerr Addison Project_GC2015\D Project Data\D4 Geochem\2017 Certificates\SD17267959 - GC-2017-184c\SD17267959.XLS,Rainbow,2017-12-23 20:30:20
GCL,X027942,KAD17-003,20,22,2,HQ,FALSE,FALSE,FALSE,FALSE,HCORE,GCL,X027942,7.94,0.0025,,,,,,,,-0.005,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,Val d'Or,SD17267959,2017-12-04,2017-12-23,GC-2017-184c,PREP-31BY;Au-AA24,,,,,,,,C:\Users\Amelia\Dropbox\Kerr Addison Project_GC2015\D Project Data\D4 Geochem\2017 Certificates\SD17267959 - GC-2017-184c\SD17267959.XLS,Rainbow,2017-12-23 20:30:20
GCL,X027943,KAD17-003,22,24,2,HQ,FALSE,FALSE,FALSE,FALSE,HCORE,GCL,X027943,7.63,0.0025,,,,,,,,-0.005,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,Val d'Or,SD17267959,2017-12-04,2017-12-23,GC-2017-184c,PREP-31BY;Au-AA24,,,,,,,,C:\Users\Amelia\Dropbox\Kerr Addison Project_GC2015\D Project Data\D4 Geochem\2017 Certificates\SD17267959 - GC-2017-184c\SD17267959.XLS,Rainbow,2017-12-23 20:30:21
GCL,X027944,KAD17-003,24,26,2,HQ,FALSE,FALSE,FALSE,FALSE,HCORE,GCL,X027944,7.49,0.0025,,,,,,,,-0.005,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,Val d'Or,SD17267959,2017-12-04,2017-12-23,GC-2017-184c,PREP-31BY;Au-AA24,,,,,,,,C:\Users\Amelia\Dropbox\Kerr Addison Project_GC2015\D Project Data\D4 Geochem\2017 Certificates\SD17267959 - GC-2017-184c\SD17267959.XLS,Rainbow,2017-12-23 20:30:21
GCL,X027945,KAD17-003,26,28,2,HQ,FALSE,FALSE,FALSE,FALSE,HCORE,GCL,X027945,7.84,0.006,,,,,,,,0.006,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,Val d'Or,SD17267959,2017-12-04,2017-12-23,GC-2017-184c,PREP-31BY;Au-AA24,,,,,,,,C:\Users\Amelia\Dropbox\Kerr Addison Project_GC2015\D Project Data\D4 Geochem\2017 Certificates\SD17267959 - GC-2017-184c\SD17267959.XLS,Rainbow,2017-12-23 20:30:21
GCL,X027946,KAD17-003,28,30,2,HQ,FALSE,FALSE,FALSE,FALSE,HCORE,GCL,X027946,7.07,0.0025,,,,,,,,-0.005,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,Val d'Or,SD17267959,2017-12-04,2017-12-23,GC-2017-184c,PREP-31BY;Au-AA24,,,,,,,,C:\Users\Amelia\Dropbox\Kerr Addison Project_GC2015\D Project Data\D4 Geochem\2017 Certificates\SD17267959 - GC-2017-184c\SD17267959.XLS,Rainbow,2017-12-23 20:30:21
GCL,X027947,KAD17-003,30,32,2,HQ,FALSE,FALSE,FALSE,FALSE,HCORE,GCL,X027947,7.36,0.005,,,,,,,,0.005,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,Val d'Or,SD17267959,2017-12-04,2017-12-23,GC-2017-184c,PREP-31BY;Au-AA24,,,,,,,,C:\Users\Amelia\Dropbox\Kerr Addison Project_GC2015\D Project Data\D4 Geochem\2017 Certificates\SD17267959 - GC-2017-184c\SD17267959.XLS,Rainbow,2017-12-23 20:30:22
GCL,X027949,KAD17-003,32,34,2,HQ,FALSE,FALSE,FALSE,FALSE,HCORE,GCL,X027949,8,0.005,,,,,,,,0.005,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,Val d'Or,SD17267959,2017-12-04,2017-12-23,GC-2017-184c,PREP-31BY;Au-AA24,,,,,,,,C:\Users\Amelia\Dropbox\Kerr Addison Project_GC2015\D Project Data\D4 Geochem\2017 Certificates\SD17267959 - GC-2017-184c\SD17267959.XLS,Rainbow,2017-12-23 20:30:22
```

## Output schema
- `HOLE_ID`
- `SAMPLE_ID`
- `FROM_DEPTH`
- `TO_DEPTH`
- `Al_ppm`
- `B_ppm`
- `Ba_ppm`
- `Be_ppm`
- `Bi_ppm`
- `Ca_ppm`
- `Cd_ppm`
- `Ce_ppm`
- `Co_ppm`
- `Cr_ppm`
- `Cs_ppm`
- `Fe_ppm`
- `Ga_ppm`
- `Ge_ppm`
- `Hf_ppm`
- `Hg_ppm`
- `In_ppm`
- `K_ppm`
- `La_ppm`
- `Li_ppm`
- `Mg_ppm`
- `Mn_ppm`
- `Mo_ppm`
- `Na_ppm`
- `Nb_ppm`
- `P_ppm`
- `Pd_ppm`
- `Po_ppm`
- `Pt_ppm`
- `Rb_ppm`
- `Re_ppm`
- `S_ppm`
- `Sb_ppm`
- `Sc_ppm`
- `Se_ppm`
- `Sn_ppm`
- `Sr_ppm`
- `Ta_ppm`
- `Te_ppm`
- `Th_ppm`
- `Ti_ppm`
- `Tl_ppm`
- `U_ppm`
- `V_ppm`
- `W_ppm`
- `Y_ppm`
- `Zr_ppm`

