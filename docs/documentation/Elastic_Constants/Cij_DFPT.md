# Elastic Constants Task

## Method

With `task : elastic`, CASTEP calculates the elastic constants of the structure in the `.cell` file directly, without the user having to set up strained structures. Two methods are available, chosen with `elastic_method`.

### Linear response (DFPT)

The default method treats strain as a perturbation within density functional perturbation theory, using the metric tensor formulation of Hamann *et al.* [@Hamann2005]. For each independent strain CASTEP solves the Sternheimer equation for the first-order change in the wavefunctions and density, and from these obtains the second derivatives of the energy with respect to two strains (the frozen-ion elastic constants), with respect to a strain and an atomic displacement (the internal strain), and with respect to a strain and an electric field (the frozen-ion piezoelectric constants). Symmetry is used to reduce the number of strains that need to be calculated.

The relaxed-ion elastic and piezoelectric constants are then obtained by adding the contribution from the relaxation of the atoms [@Wu2005],

$$ C_{ij} = \bar{C}_{ij} - \frac{1}{\Omega_0}\Lambda_{i}^{T}\,\mathbf{K}^{-1}\,\Lambda_{j}, \qquad e_{\alpha j} = \bar{e}_{\alpha j} + \frac{1}{\Omega_0} Z_{\alpha}^{T}\,\mathbf{K}^{-1}\,\Lambda_{j}, $$

where the bars denote frozen-ion quantities, $\Lambda_j$ is the internal strain (the forces on the atoms per unit strain $j$), $\mathbf{K}$ is the matrix of force constants at $\Gamma$ (with the acoustic modes removed) and $Z_\alpha$ are the Born effective charges. CASTEP calculates the $\Gamma$-point force constants (and the Born effective charges, if needed) as part of the same run.

### Finite displacement (finite strain)

With `elastic_method : finitedisplacement`, CASTEP instead applies small positive and negative strains to the cell, calculates the ground state of each strained structure, and differentiates the stress (and the forces and polarisation) numerically with a five-point formula. The strain amplitude is set by `elastic_finite_strain`. The relaxed-ion constants are obtained in the same way as above, with the $\Gamma$-point force constants also calculated by finite displacements.

This method is slower, but works with any functionality that gives stresses, so it can be used where the linear response method is not available (see [Limitations](#limitations)).

The finite displacement method differs from the [Python scripts](Python_scripts.md) and Materials Studio approaches, which relax the atoms in each strained structure with a fixed-cell geometry optimisation, so that no phonon calculation is needed for the relaxed-ion constants.

## Running a calculation

The structure must first be optimised, with the same cut-off energy, k-point sampling and other parameters as will be used for the elastic constants. The atoms should be relaxed to small forces and the cell to a small stress (or to the target external pressure): residual forces lead to imaginary or very soft $\Gamma$-point modes and spurious relaxed-ion corrections, and residual stress changes the meaning of the elastic constants (see the [Overview](overview.md#elastic-constants-under-stress)).

A minimal `.param` file for an insulator is

```castep_param
task              : elastic
xc_functional     : PBE
cut_off_energy    : 900 eV
fix_occupancy     : true
finite_basis_corr : automatic
```

!!! note "Finite basis set correction"

    A geometry optimisation that changes the cell uses the finite basis set correction to the stress by default, but `task : elastic` does not. If the geometry was optimised with the correction, set `finite_basis_corr : automatic` in the elastic constants calculation too, or the stress of the reference structure will not be zero, and the derived properties will be reported at a (spurious) non-zero pressure.

By default the calculation gives the relaxed-ion elastic constants, the internal strain and, if the crystal symmetry allows it, the relaxed-ion piezoelectric constants. Metals are supported (with `fix_occupancy : false`), as are meta-GGA functionals from CASTEP 26.1.

### Keywords

| Keyword | Default | Description |
|---------|---------|-------------|
| `elastic_method` | `linearresponse` | `linearresponse` (or `dfpt`) or `finitedisplacement`. |
| `elastic_calc_elastic_ion_corr` | `true` | Add the relaxed-ion correction to the elastic constants. Requires `internal_strain_force_response`. |
| `internal_strain_force_response` | `true` | Calculate the internal strain (the change in the forces with strain). |
| `internal_strain_sum_rule` | `true` | Enforce the sum rule that the internal strain sums to zero over the atoms. |
| `elastic_calc_piezo` | `true` | Calculate the piezoelectric constants. Skipped if they are zero by symmetry. |
| `elastic_calc_piezo_ion_corr` | `true` | Add the relaxed-ion correction to the piezoelectric constants (needs the Born effective charges). |
| `elastic_calc_deformation_pot` | `false` | Calculate the strain derivatives of the band energies. See [Deformation potentials](deformation_potentials.md). |
| `elastic_energy_tol` | `1e-5 eV` | Convergence tolerance on the second derivatives of the energy in the linear response calculation. |
| `elastic_dfpt_method` | `allbands` if `fix_occupancy : true`, otherwise `dm` | Solver for the linear response equations: `allbands` (variational) or `dm` (density mixing / Green's function). |
| `elastic_max_cycles` | `50` | Maximum number of iterations for each strain in the linear response calculation. |
| `elastic_convergence_win` | `2` (`allbands`), `3` (`dm`) | Number of iterations over which `elastic_energy_tol` must be satisfied. |
| `elastic_max_cg_steps` | `0` | Maximum number of conjugate gradient steps before a steepest descent reset (`allbands` solver). |
| `elastic_ignore_molec_modes` | `crystal` | Number of lowest modes to leave out of the relaxed-ion correction: 3 (`crystal`), 5 (`linear_molecule`) or 6 (`molecule`). |
| `elastic_finite_strain` | `0.001` | Strain amplitude for the finite displacement method. |

See the [parameter keyword list](../Input_Files/param_keywords.md) for full descriptions.

## Output

The results are written to the `.castep` file and the [`.elastic`](../../file-formats/elastic.md) file. In the `.castep` file you will find, in order:

* the relaxed-ion elastic constants (`Thermodynamic Elastic Constants Tensor`), in GPa;
* the frozen-ion elastic constants and the relaxed-ion correction;
* the compliance matrix;
* derived properties: Young's moduli, Poisson's ratios, the Voigt, Reuss and Hill averages of the bulk and shear moduli, and the speeds of sound (along the Cartesian axes, and averaged assuming an isotropic material);
* the internal strain (`Force-corrected internal strain tensor`), in eV/Å per unit strain;
* if calculated, the proper and improper piezoelectric constants, frozen-ion and relaxed-ion, in C/m^2^.

With `iprint : 2` or higher, the stress-strain coefficients of Wallace and the plain second derivatives of the energy are also printed; these are the same as the thermodynamic elastic constants when the reference stress is zero.

!!! note "Proper and improper piezoelectric constants"

    When a strain is applied to a crystal that already has a polarisation, the polarisation (a dipole moment per unit volume) changes partly because the volume and shape of the cell change. The *improper* piezoelectric constants include this effect, and the *proper* constants do not; the proper constants are the ones that should be compared with measurements of the current that flows through a strained crystal. The two differ only in polar crystals. See the appendix of [@Wu2005] for a full discussion.

## Limitations

The linear response method is not yet available with:

* ultrasoft pseudopotentials (use norm-conserving pseudopotentials);
* spinor wavefunctions (spin-orbit coupling or non-collinear spin);
* non-local exchange-correlation functionals (hybrid functionals and Hartree-Fock);
* semi-empirical dispersion corrections;
* DFT+U;
* open boundary conditions.

CASTEP stops with an error message if the linear response method is requested with any of these. For the periodic cases the finite displacement method can be used instead, by setting `elastic_method : finitedisplacement`.

## Further examples

The [tutorials](../../tutorials/Elastic_Constants/diamond.md) show complete calculations for diamond and for wurtzite AlN, and a calculation of deformation potentials.
