# Elastic and Piezoelectric Constants of Wurtzite AlN

This tutorial calculates the elastic constants of aluminium nitride (AlN) in the hexagonal wurtzite structure, using the PBE functional. Unlike [diamond](diamond.md), wurtzite AlN has an internal structural parameter, so the atoms relax substantially when the crystal is strained, and it has no centre of inversion, so it is piezoelectric. The calculation takes about 20 minutes on a single core.

A hexagonal crystal has five independent elastic constants, $C_{11}$, $C_{12}$, $C_{13}$, $C_{33}$ and $C_{44}$, with $C_{66} = (C_{11}-C_{12})/2$. Wurtzite has three independent piezoelectric constants, $e_{31}$, $e_{33}$ and $e_{15}$.

## Step 1: optimise the structure

Start from the experimental structure. The wurtzite structure has two Al and two N atoms in the cell, with the N atoms displaced from the Al atoms along $c$ by $uc$, where $u \approx 0.38$.

```castep_cell {title="AlN-geom.cell"}
%block lattice_abc
3.112  3.112  4.982
90.0   90.0   120.0
%endblock lattice_abc

%block positions_frac
Al  0.333333333  0.666666667  0.000
Al  0.666666667  0.333333333  0.500
N   0.333333333  0.666666667  0.382
N   0.666666667  0.333333333  0.882
%endblock positions_frac

%block species_pot
Al  NCP
N   NCP
%endblock species_pot

kpoint_mp_grid : 6 6 4
symmetry_generate
```

```castep_param {title="AlN-geom.param"}
task                 : geometryoptimisation
xc_functional        : PBE
cut_off_energy       : 900 eV
fix_occupancy        : true
write_cell_structure : true
```

```sh
castep.serial AlN-geom
```

This time both the cell and the atomic positions (the parameter $u$) are optimised. With these settings the optimised structure has $a = 3.139$ Å, $c = 5.037$ Å and $u = 0.3813$, compared with the experimental $a = 3.112$ Å, $c = 4.982$ Å and $u = 0.382$. As usual, PBE slightly overestimates the lattice parameters.

## Step 2: calculate the elastic constants

Create `AlN.cell` with the optimised lattice parameters and atomic positions from `AlN-geom-out.cell` (here written with `lattice_abc` and with the Al atoms shifted back to $z = 0$):

```castep_cell {title="AlN.cell"}
%block lattice_abc
3.138988  3.138988  5.037143
90.0      90.0      120.0
%endblock lattice_abc

%block positions_frac
Al  0.333333333  0.666666667  0.000000
Al  0.666666667  0.333333333  0.500000
N   0.333333333  0.666666667  0.381288
N   0.666666667  0.333333333  0.881288
%endblock positions_frac

%block species_pot
Al  NCP
N   NCP
%endblock species_pot

kpoint_mp_grid : 6 6 4
symmetry_generate
```

The `.param` file is the same as for diamond:

```castep_param {title="AlN.param"}
task              : elastic
xc_functional     : PBE
cut_off_energy    : 900 eV
fix_occupancy     : true
finite_basis_corr : automatic
```

```sh
castep.serial AlN
```

CASTEP calculates the response to four strains ($xx$, $zz$, $yz$ and $xy$; the others follow by symmetry), the Berry phase polarisation of the unstrained crystal, and the response to electric fields and atomic displacements needed for the relaxed-ion constants. No extra keywords are needed for the piezoelectric constants: they are calculated by default whenever the symmetry allows them to be non-zero.

## Elastic constants

```text
 ===============================================================================
          Thermodynamic Elastic Constants Tensor (GPa)
 -------------------------------------------------------------------------------
    411.617146   135.684651   105.810468     0.000000     0.000000     0.000000
    135.684651   411.617146   105.810468    -0.000000    -0.000000    -0.000000
    105.810468   105.810468   395.173414    -0.000000     0.000000     0.000000
      0.000000    -0.000000    -0.000000   125.867356     0.000000    -0.000000
      0.000000    -0.000000     0.000000     0.000000   125.867356     0.000000
      0.000000    -0.000000     0.000000    -0.000000     0.000000   137.966247
 ===============================================================================

 ===============================================================================
          Thermodynamic Elastic Constants Tensor (Frozen Ion) (GPa)
 -------------------------------------------------------------------------------
    475.911456   104.240535    70.015980     0.000000    -0.000000    -0.000000
    104.240535   475.911456    70.015980    -0.000000    -0.000000    -0.000000
     70.015980    70.015980   473.178759     0.000000    -0.000000    -0.000000
      0.000000    -0.000000     0.000000   138.838146    -0.000000     0.000000
     -0.000000    -0.000000    -0.000000    -0.000000   138.838146    -0.000000
     -0.000000    -0.000000    -0.000000     0.000000    -0.000000   185.835460
 ===============================================================================

 ===============================================================================
          Relaxed-Ion Correction to Elastic Constants (GPa)
 -------------------------------------------------------------------------------
    -64.294310    31.444116    35.794488     0.000000     0.000000     0.000000
     31.444116   -64.294310    35.794488    -0.000000    -0.000000    -0.000000
     35.794488    35.794488   -78.005345    -0.000000     0.000000     0.000000
      0.000000    -0.000000    -0.000000   -12.970791     0.000000    -0.000000
      0.000000    -0.000000     0.000000     0.000000   -12.970791     0.000000
      0.000000    -0.000000     0.000000    -0.000000     0.000000   -47.869213
 ===============================================================================
```

The relaxed-ion constants (the first matrix) have the hexagonal pattern: $C_{11} = C_{22}$, $C_{13} = C_{23}$, $C_{44} = C_{55}$ and $C_{66} = (C_{11} - C_{12})/2 = 138.0$ GPa. They agree well with experiment [@McNeil1993]:

| | This calculation (GPa) | Experiment (GPa) |
|---|---|---|
| $C_{11}$ | 412 | 411 |
| $C_{12}$ | 136 | 149 |
| $C_{13}$ | 106 | 99 |
| $C_{33}$ | 395 | 389 |
| $C_{44}$ | 126 | 125 |

In contrast to diamond, the relaxation of the atoms changes almost all the constants, by up to 78 GPa. The internal strain tensor shows why:

```text
 ===============================================================================
          Force-corrected internal strain tensor (eV/A)
       xx           yy           zz           zy           zx           yx
 -------------------------------------------------------------------------------
    N        1
 X   0.00000000  -0.00000000   0.00000000   0.00000000  -5.00568416  -9.96689963
 Y  -9.96689963   9.96689963   0.00000000  -5.00568416   0.00000000  -0.00000000
 Z  -5.17358321  -5.17358321  11.27456110  -0.00000000   0.00000000   0.00000000
 ...
    Al       1
 X   0.00000000   0.00000000   0.00000000  -0.00000000   5.00568416  -8.30190108
 Y  -8.30190108   8.30190108   0.00000000   5.00568416  -0.00000000  -0.00000000
 Z   5.17358321   5.17358321 -11.27456110   0.00000000  -0.00000000  -0.00000000
 ...
 ===============================================================================
```

Every strain produces forces on the atoms. In particular, the normal strains $xx$, $yy$ and $zz$ produce equal and opposite forces on the Al and N atoms along $z$, which change the internal parameter $u$; this is why $C_{11}$, $C_{12}$, $C_{13}$ and $C_{33}$ all change. In diamond the forces from these strains are zero by symmetry.

## Piezoelectric constants

The piezoelectric constants are given in the same Voigt notation, with one row for each direction of the polarisation:

```text
 ===============================================================================
          Proper Piezoelectric Tensor (C/m^2)
       xx           yy           zz           zy           zx           yx
 -------------------------------------------------------------------------------
 X   0.00000000  -0.00000000   0.00000000   0.00000000  -0.31464242   0.00000000
 Y   0.00000000  -0.00000000  -0.00000000  -0.31464242   0.00000000  -0.00000000
 Z  -0.58167210  -0.58167210   1.42491614   0.00000000  -0.00000000  -0.00000000
 ===============================================================================

 ===============================================================================
          Proper Piezoelectric Tensor (Frozen Ion) (C/m^2)
       xx           yy           zz           zy           zx           yx
 -------------------------------------------------------------------------------
 X   0.00000000   0.00000000   0.00000000  -0.00000000   0.33608342   0.00000000
 Y   0.00000000   0.00000000   0.00000000   0.33608342  -0.00000000   0.00000000
 Z   0.26576552   0.26576552  -0.42129828   0.00000000   0.00000000  -0.00000000
 ===============================================================================
```

So $e_{33} = 1.42$ C/m^2^, $e_{31} = -0.58$ C/m^2^ and $e_{15} = -0.31$ C/m^2^. These are close to the values $e_{33} = 1.46$ C/m^2^ and $e_{31} = -0.60$ C/m^2^ calculated by Bernardini *et al.* [@Bernardini1997].

The frozen-ion values are small and even have the opposite sign: the piezoelectricity of AlN comes almost entirely from the relaxation of the atoms, through the change in $u$ and the large Born effective charges of Al and N. This is typical of polar semiconductors, and shows why the relaxed-ion correction is essential.

CASTEP also prints the *improper* piezoelectric tensors, which differ from the proper ones by terms involving the spontaneous polarisation. Compare the *proper* tensor with experiment; see the [documentation](../../documentation/Elastic_Constants/Cij_DFPT.md#output) for the difference between the two.

## Things to try

* Converge the elastic and piezoelectric constants with respect to the cut-off energy and the k-point sampling.
* Converge the results with respect to `fine_grid_scale`, the size of the grid used for the density and the exchange-correlation potential (by default it is the same as `grid_scale`, which is 2). With a GGA functional such as PBE the exchange-correlation energy is sensitive to how well the density is represented, and the elastic and piezoelectric constants can change noticeably as `fine_grid_scale` is increased (try 2, 3 and 4) even when the energy itself appears converged.
* Calculate the elastic constants without the structural relaxation of $u$ in step 1 (keeping the experimental $u = 0.382$), and see the effect on the $\Gamma$-point phonons and the relaxed-ion corrections. CASTEP warns if a $\Gamma$-point mode is very soft or imaginary, which makes the relaxed-ion corrections unreliable.
* Compare the relaxed-ion and frozen-ion values of $C_{66}$ with $(C_{11} - C_{12})/2$ for each.
