# .tddft

The `.tddft` file reports excitation energies in eV and labels the character and convergence of each state. For optics runs it also gives the Cartesian transition dipoles as complex real and imaginary pairs. The projection table shows the squared overlaps of the response orbitals with unoccupied Kohn–Sham bands, listed for each contributing occupied band.

Check the first `tddft_num_states` rows for convergence. Extra Davidson trial roots can appear with `Converged = No`. CASTEP appends to the file when reusing a seed, so use the data block for the run or geometry you are analysing. See the [TDDFT overview](../documentation/TDDFT/overview.md) for worked examples.

```
BEGIN header
 CASTEP generated TDDFT output
 Highest occupied band for spin channel 1 [HO_BAND ]
 Highest occupied band for spin channel 2 [HO_BAND ]
 Energies in [ENERGY_UNIT]
 Unit cell vectors ([LENGTH_UNIT])
[CELL_XX   ][CELL_XY   ][CELL_XZ   ]
[CELL_YX   ][CELL_YY   ][CELL_YZ   ]
[CELL_ZX   ][CELL_ZY   ][CELL_ZZ   ]
 Fractional Co-ordinates
 [SPEC][IND] [POSITION_X][POSITION_Y][POSITION_Z]
...
END header
BEGIN Characterisation of states as Kohn-Sham bands
 State      Occ.         Unocc.        Overlap
    [STAT][OCCUPIED] --> [UNOCCUPI][OVERLAP       ]{ spin channel []}
...
 Total overlap for state[sta] = [overlap]
...
END Characterisation of states as Kohn-Sham bands
BEGIN TDDFT Spectroscopic Data
 State   Excitation Energy         Characterisation   Converged{  Transition Dipoles (x,y,z)}
    [STAT][EXCITATION ENERGY       ][CHARACTER      ][CONVERGED  ]{     ([MATRIX_ELEMENT_X_REAL  ][MATRIX_ELEMENT_X_IMAG  ])   ([MATRIX_ELEMENT_Y_REAL  ][MATRIX_ELEMENT_Y_IMAG  ])   ([MATRIX_ELEMENT_Z_REAL  ][MATRIX_ELEMENT_Z_IMAG  ])}
...
END TDDFT Spectroscopic Data
```
