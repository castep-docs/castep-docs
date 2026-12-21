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

If [deformation potentials](deformation_potentials.md) are requested, they are also obtained by finite differences from the same strained structures.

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

| Keyword | Level | Default | Suggested | Description |
|---------|-------|---------|-----------|-------------|
| `elastic_method` | Basic | `linearresponse` | `linearresponse`; `finitedisplacement` only for features linear response does not support (see [Limitations](#limitations)) | `linearresponse` (or `dfpt`) or `finitedisplacement`. |
| `elastic_calc_elastic_ion_corr` | Basic | `true` | `true` | Add the relaxed-ion correction to the elastic constants. Requires `internal_strain_force_response`. |
| `internal_strain_force_response` | Basic | `true` | `true` | Calculate the internal strain (the change in the forces with strain). |
| `internal_strain_sum_rule` | Basic | `true` | `true` | Enforce the sum rule that the internal strain sums to zero over the atoms. |
| `elastic_calc_piezo` | Basic | `true` | `true` for non-centrosymmetric insulators, otherwise `false` | Calculate the piezoelectric constants. Skipped if they are zero by symmetry. |
| `elastic_calc_piezo_ion_corr` | Basic | `true` | `true` whenever `elastic_calc_piezo : true` | Add the relaxed-ion correction to the piezoelectric constants (needs the Born effective charges). |
| `elastic_calc_deformation_pot` | Basic | `false` | `true` only when deformation potentials are wanted | Calculate the strain derivatives of the band energies. See [Deformation potentials](deformation_potentials.md). |
| `elastic_energy_tol` | Basic | `1e-5 eV` | Default. An error $\delta$ in eV gives an error of about $160\,\delta/\Omega_0$ GPa in $C_{ij}$, with $\Omega_0$ in Å$^3$ | Convergence tolerance on the second derivatives of the energy in the linear response calculation. |
| `elastic_dfpt_method` | Intermediate | `allbands` if `fix_occupancy : true`, otherwise `dm` | Default | Solver for the linear response equations: `allbands` (variational) or `dm` (density mixing / Green's function). |
| `elastic_max_cycles` | Intermediate | `50` | Default; increase if a strain does not converge | Maximum number of iterations for each strain in the linear response calculation. |
| `elastic_convergence_win` | Intermediate | `2` (`allbands`), `3` (`dm`) | Default | Number of iterations over which `elastic_energy_tol` must be satisfied. |
| `elastic_max_cg_steps` | Intermediate | `0` | Default | Maximum number of conjugate gradient steps before a steepest descent reset (`allbands` solver). |
| `elastic_ignore_molec_modes` | Intermediate | `efield_ignore_molec_modes` if only that is set, otherwise `crystal` | `crystal` for periodic solids; `molecule` or `linear_molecule` for a molecule in a box | Modes to leave out of the relaxed-ion corrections to the elastic constants and piezoelectric tensor: the 3 translations (`crystal`), plus 2 (`linear_molecule`) or 3 (`molecule`) rigid rotations. The modes are identified from their eigenvectors, not taken as the lowest modes. If only one of `elastic_ignore_molec_modes` and `efield_ignore_molec_modes` is set, it applies to both. |
| `elastic_finite_strain` | Basic | `0.001` | `0.001` to `0.003`; larger strains suffer from anharmonicity, smaller ones from SCF noise | Strain amplitude for the finite displacement method. |

The level is the one CASTEP reports for the keyword with `castep -h <keyword>`: Basic keywords are the ones most users will need, Intermediate keywords control the details of the solver, and Expert keywords should rarely need to be changed. See the [parameter keyword list](../Input_Files/param_keywords.md) for full descriptions.

### General linear response parameters

The elastic task shares several settings with the other linear response tasks (phonons and electric field response). The defaults are usually fine, but if the elastic constants converge slowly, or the strain derivatives of the band energies are noisy, these are the ones to check.

| Keyword | Level | Default | Suggested | Description |
|---------|-------|---------|-----------|-------------|
| `elec_energy_tol` | Basic | tightened automatically for `task : elastic` (to about `2e-10 eV` per atom, from the phonon and electric field tolerances) | Default (set automatically); if you set it, use at most `1e-9 eV` | Convergence of the ground-state SCF. The linear response starts from the ground state, so an under-converged ground state limits the accuracy of everything that follows. |
| `elec_eigenvalue_tol` | Basic | `1e-6 eV` | Default | Convergence of the ground-state eigenvalues. |
| `nonscf_eigenvalue_tol` | Expert | `1e-9 eV` for `task : elastic` | Default; at most `elec_eigenvalue_tol` | Convergence of the bands in the non-self-consistent calculations: the tight re-convergence of the ground-state wavefunctions before the linear response, and the spectral k-point bands used for deformation potentials. |
| `nonscf_max_iter` | Intermediate | `240` | Default | Maximum number of iterations in the non-self-consistent calculations. |
| `nonscf_max_steps_per_iter` | Intermediate | `5` | Default | Maximum number of minimisation steps per band in each non-self-consistent iteration. |
| `dfpt_residual_norm` | Expert | `3.675e-14` | Default | Tolerance on the norm of the residual of each first-order band in the Sternheimer solver, which is used by the `dm` solver and to calculate the derivatives of the wavefunctions with respect to $\mathbf{k}$. |
| `dfpt_max_steps` | Expert | `250` | Default | Maximum number of steps in the Sternheimer solver. |
| `phonon_preconditioner` | Basic | `tpa` | Default | Preconditioner for all linear response calculations, including strain. |
| `phonon_energy_tol` | Basic | `1e-5 eV/Å²` | Same as or tighter than the default; tighten to `1e-6 eV/Å²` if there are soft optical modes, since the relaxed-ion corrections divide by the squared mode frequencies | Convergence of the Γ-point phonon calculation used in the relaxed-ion corrections. |
| `phonon_max_cycles` | Intermediate | `50` | Default | Maximum number of iterations for each atomic displacement. |
| `phonon_convergence_win` | Intermediate | `2` (`allbands`), `3` (`dm`) | Default | Number of iterations over which `phonon_energy_tol` must be satisfied. |
| `phonon_dfpt_method` | Intermediate | `allbands` if `fix_occupancy : true`, otherwise `dm` | Same as `elastic_dfpt_method` | Solver for the atomic displacement perturbations. |
| `phonon_sum_rule_method` | Intermediate | `none` | `none`, since `elastic_ignore_molec_modes` already removes the acoustic modes | Method used to enforce the acoustic sum rule on the Γ-point force constants used in the relaxed-ion corrections. |
| `calculate_born_charges` | Basic | `true` | `true` whenever `elastic_calc_piezo_ion_corr : true` | Calculate the Born effective charges, which the relaxed-ion piezoelectric constants need. |
| `born_charge_sum_rule` | Basic | `true` | `true` | Enforce the charge neutrality sum rule on the Born effective charges. |
| `efield_energy_tol` | Basic | `1e-5 Å³` | Default | Convergence of the electric field response used for the Born effective charges. |
| `efield_max_cycles` | Intermediate | `50` | Default | Maximum number of iterations for each electric field direction. |
| `efield_convergence_win` | Intermediate | `2` (`allbands`), `3` (`dm`) | Default | Number of iterations over which `efield_energy_tol` must be satisfied. |
| `efield_dfpt_method` | Intermediate | `allbands` | Default | Solver for the electric field perturbations. |
| `spectral_nbands` | Basic | `nbands` plus a few extra bands | Number of occupied bands plus the conduction bands of interest | Number of bands for which deformation potentials are calculated. Make sure it includes the conduction bands you are interested in. |

## Output

The results are written to the `.castep` file and the [`.elastic`](../../file-formats/elastic.md) file. In the `.castep` file you will find, in order:

* the relaxed-ion elastic constants (`Thermodynamic Elastic Constants Tensor`), in GPa;
* the frozen-ion elastic constants and the relaxed-ion correction;
* the compliance matrix;
* derived properties: Young's moduli, Poisson's ratios, the Voigt, Reuss and Hill averages of the bulk and shear moduli, and the speeds of sound (along the Cartesian axes, and averaged assuming an isotropic material);
* the internal strain (`Force-corrected internal strain tensor`), in eV/Å per unit strain;
* if calculated, the proper and improper piezoelectric constants, frozen-ion and relaxed-ion, in C/m^2^.
* if deformation potentials are calculated, a summary of the deformation potentials of the band edges and the band gap (see [Deformation potentials](deformation_potentials.md#output)).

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
