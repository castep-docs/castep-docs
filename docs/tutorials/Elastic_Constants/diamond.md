# Elastic Constants of Diamond

This tutorial calculates the elastic constants of diamond with the linear response (DFPT) [elastic constants task](../../documentation/Elastic_Constants/Cij_DFPT.md), using the PBE functional. The calculation takes a few minutes on a single core.

Diamond is cubic, so it has only three independent elastic constants, $C_{11}$, $C_{12}$ and $C_{44}$.

## Step 1: optimise the structure

Elastic constants must be calculated for a structure at equilibrium, so the first step is a geometry optimisation of the cell. Create the following input files.

```castep_cell {title="diamond-geom.cell"}
%block lattice_abc
2.52  2.52  2.52
60.0  60.0  60.0
%endblock lattice_abc

%block positions_frac
C  0.00  0.00  0.00
C  0.25  0.25  0.25
%endblock positions_frac

%block species_pot
C  NCP
%endblock species_pot

kpoint_mp_grid : 8 8 8
symmetry_generate
```

```castep_param {title="diamond-geom.param"}
task                 : geometryoptimisation
xc_functional        : PBE
cut_off_energy       : 900 eV
fix_occupancy        : true
write_cell_structure : true
```

The linear response method needs norm-conserving pseudopotentials, so we use CASTEP's built-in `NCP` set. The atoms in diamond are fixed by symmetry, so only the cell changes in this optimisation.

!!! note

    In a real study the cut-off energy and k-point sampling should be converged for the elastic constants themselves, which usually needs higher settings than the total energy. Elastic constants depend on the stress, which converges more slowly with cut-off energy than the energy does.

Run CASTEP:

```sh
castep.serial diamond-geom
```

The optimisation takes a few iterations, and the final structure is written to `diamond-geom-out.cell`. With these settings the lattice vectors of the primitive cell have length 2.5286 Å, which corresponds to a cubic lattice parameter of 3.576 Å (the experimental value is 3.567 Å).

## Step 2: calculate the elastic constants

Make a new `.cell` file, `diamond.cell`, for the elastic constants calculation. Copy `diamond-geom.cell`, and replace the `lattice_abc` block with the `lattice_cart` block from `diamond-geom-out.cell`:

```castep_cell {title="diamond.cell"}
%block lattice_cart
ang
   0.000000000   1.788010168   1.788010168
   1.788010168   0.000000000   1.788010168
   1.788010168   1.788010168   0.000000000
%endblock lattice_cart

%block positions_frac
C  0.00  0.00  0.00
C  0.25  0.25  0.25
%endblock positions_frac

%block species_pot
C  NCP
%endblock species_pot

kpoint_mp_grid : 8 8 8
symmetry_generate
```

!!! warning

    Do not use `diamond-geom-out.cell` unchanged as the input: as well as the optimised structure it contains other settings, such as constraints, which are not wanted here.

The `.param` file only needs a new task:

```castep_param {title="diamond.param"}
task              : elastic
xc_functional     : PBE
cut_off_energy    : 900 eV
fix_occupancy     : true
finite_basis_corr : automatic
```

The cut-off energy, k-points and functional must be the same as in the geometry optimisation. The geometry optimisation included the finite basis set correction to the stress, as it does by default when the cell changes, so we also ask for it here. Without it the stress of the optimised structure would not be zero in this calculation (it would be about 0.4 GPa with these settings).

Run CASTEP:

```sh
castep.serial diamond
```

CASTEP first finds the ground state and then calculates the response to each strain. Symmetry means that only two strains, $xx$ and $yz$, are needed; the rest of the elastic constants follow from these. It then calculates the $\Gamma$-point phonons needed for the relaxed-ion constants.

Diamond has a centre of inversion, so its piezoelectric constants are zero by symmetry. CASTEP notes this in the output and skips them:

```text
********************************************************************************
*                               User Information                               *
*  ELASTIC_CALC_PIEZO is set to TRUE (the default) but the unit cell symmetry  *
*    forces the Proper Piezo-electric tensor to be zero. The piezo-electric    *
*                   tensor will therefore not be calculated.                   *
********************************************************************************
```

## Results

The elastic constants are near the end of `diamond.castep`:

```text
 ===============================================================================
          Thermodynamic Elastic Constants Tensor (GPa)
 -------------------------------------------------------------------------------
   1053.311977   125.128887   125.128887    -0.000000    -0.000000     0.000000
    125.128887  1053.311977   125.128887    -0.000000    -0.000000     0.000000
    125.128887   125.128887  1053.311977    -0.000000     0.000000     0.000000
     -0.000000    -0.000000    -0.000000   558.913477     0.000000    -0.000000
     -0.000000    -0.000000     0.000000     0.000000   558.913477    -0.000000
      0.000000     0.000000     0.000000    -0.000000    -0.000000   558.913477
 ===============================================================================

 ===============================================================================
          Thermodynamic Elastic Constants Tensor (Frozen Ion) (GPa)
 -------------------------------------------------------------------------------
   1053.311977   125.128887   125.128887    -0.000000    -0.000000     0.000000
    125.128887  1053.311977   125.128887    -0.000000    -0.000000     0.000000
    125.128887   125.128887  1053.311977    -0.000000     0.000000     0.000000
     -0.000000    -0.000000    -0.000000   561.688334     0.000000    -0.000000
     -0.000000    -0.000000     0.000000     0.000000   561.688334    -0.000000
      0.000000     0.000000     0.000000    -0.000000    -0.000000   561.688334
 ===============================================================================

 ===============================================================================
          Relaxed-Ion Correction to Elastic Constants (GPa)
 -------------------------------------------------------------------------------
      0.000000     0.000000     0.000000    -0.000000     0.000000    -0.000000
      0.000000     0.000000     0.000000     0.000000    -0.000000    -0.000000
      0.000000     0.000000     0.000000     0.000000    -0.000000     0.000000
     -0.000000     0.000000     0.000000    -2.774857    -0.000000    -0.000000
      0.000000    -0.000000    -0.000000    -0.000000    -2.774857    -0.000000
     -0.000000    -0.000000     0.000000    -0.000000    -0.000000    -2.774857
 ===============================================================================
```

The first matrix is the relaxed-ion elastic constants, which are the ones to compare with experiment. The rows and columns are in the Voigt order $xx$, $yy$, $zz$, $yz$, $zx$, $xy$, and the matrix has the pattern expected for a cubic crystal:

| | This calculation (GPa) | Experiment (GPa) |
|---|---|---|
| $C_{11}$ | 1053 | 1079 |
| $C_{12}$ | 125 | 124 |
| $C_{44}$ | 559 | 578 |

The agreement is typical of PBE, which slightly underestimates the stiffness of most materials because it overestimates the lattice parameter. The experimental values are from ultrasonic measurements at room temperature [@McSkimin1972].

### Frozen-ion and relaxed-ion constants

The second and third matrices show the frozen-ion constants and the correction for the relaxation of the atoms. Only $C_{44}$ is changed. Under a strain along $x$, $y$ or $z$ the forces on the atoms are zero by symmetry, but a shear strain, such as $yz$, produces forces on the atoms along the third axis. This can be seen in the internal strain tensor:

```text
 ===============================================================================
          Force-corrected internal strain tensor (eV/A)
       xx           yy           zz           zy           zx           yx
 -------------------------------------------------------------------------------
    C        1
 X  -0.00000000   0.00000000   0.00000000  -2.69095924  -0.00000000   0.00000000
 Y   0.00000000  -0.00000000  -0.00000000  -0.00000000  -2.69095924   0.00000000
 Z  -0.00000000  -0.00000000   0.00000000  -0.00000000   0.00000000  -2.69095924
    C        2
 X   0.00000000  -0.00000000  -0.00000000   2.69095924   0.00000000  -0.00000000
 Y  -0.00000000   0.00000000   0.00000000   0.00000000   2.69095924  -0.00000000
 Z   0.00000000   0.00000000  -0.00000000   0.00000000  -0.00000000   2.69095924
 ===============================================================================
```

A $yz$ shear pushes the two atoms in opposite directions along $x$, and the atoms relax against each other, lowering $C_{44}$. In diamond the relaxation is small because the bonds are very stiff (the $\Gamma$-point optical phonon has a high frequency), so the correction is only about 3 GPa. In silicon, which has the same structure but much softer bonds, the correction is far larger.

### Derived properties

CASTEP also gives the compliance matrix and properties derived from the elastic constants:

```text
 ===============================================================================
                               Elastic Properties
 -------------------------------------------------------------------------------
                            x              y              z
 -------------------------------------------------------------------------------
  Young's Modulus ::    1026.733911    1026.733911    1026.733911     (GPa)

 -------------------------------------------------------------------------------
                        xy        xz        yx        yz        zx        zy
 -------------------------------------------------------------------------------
  Poisson Ratios  :: 0.106185  0.106185  0.106185  0.106185  0.106185  0.106185

 -------------------------------------------------------------------------------
                          Voigt          Reuss          Hill
 -------------------------------------------------------------------------------
   Bulk Modulus   ::     434.524481     434.524481     434.524481     (GPa)
  Shear Modulus   ::     520.981010     516.682572     518.831791     (GPa)

 -------------------------------------------------------------------------------
                                 Speed of Sound
 -------------------------------------------------------------------------------
                            x              y              z
 -------------------------------------------------------------------------------
                  x      173.749682      59.886850      59.886850     (A/ps)
  (Anisotropic)   y       59.886850     173.749682      59.886850     (A/ps)
                  z       59.886850      59.886850     173.749682     (A/ps)

 Assuming Isotropic material
  Longitudinal waves ::    179.669082   (A/ps)
   Transverse waves  ::    121.943753   (A/ps)
 ===============================================================================
```

For a cubic crystal the Voigt and Reuss bulk moduli are both equal to $(C_{11} + 2C_{12})/3$, here 434.5 GPa (the experimental value is 442 GPa). The shear moduli differ, because diamond is elastically anisotropic. The line before the compliance matrix,

```text
 Derived properties use the stress-strain coefficients at pressure     0.003694 (GPa)
```

confirms that the reference structure is at (very nearly) zero pressure.

All of these results are also written to `diamond.elastic`, which is easier to read with a script; its format is described on the [`.elastic` file](../../file-formats/elastic.md) page.

## Things to try

* Converge the elastic constants with respect to the cut-off energy and the k-point sampling. Remember to repeat the geometry optimisation at each setting.
* Converge the results with respect to `fine_grid_scale`, the size of the grid used for the density and the exchange-correlation potential (by default it is the same as `grid_scale`, which is 2). With a GGA functional such as PBE the exchange-correlation energy is sensitive to how well the density is represented, and the elastic constants can change noticeably as `fine_grid_scale` is increased (try 2, 3 and 4) even when the energy itself appears converged.
* Repeat the calculation with `elastic_method : finitedisplacement` and compare the results and the time taken.
* Leave out `finite_basis_corr : automatic` and see how the reported pressure and the elastic constants change.

The [next tutorial](AlN.md) looks at a hexagonal crystal with internal relaxation and piezoelectricity, and the [deformation potentials tutorial](deformation_potentials.md) uses this diamond calculation to find how the band gap changes with strain.
