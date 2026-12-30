# Time-dependent density functional theory (TDDFT)

A ground-state DFT calculation gives you Kohn–Sham orbitals and their energies. With TDDFT, you can ask which electronic excitations the system supports and which of them couple to light. If you want to know how the atoms move after excitation, use the spectrum to identify a state and then calculate the forces on that state's potential-energy surface. The workflows below use CASTEP 25.12.

## How CASTEP finds the excited states

CASTEP first converges the ground-state density. It then calculates the linear response of the occupied orbitals to a small perturbation. In the plane-wave formulation of Hutter [@Hutter2003TDDFT], each occupied orbital has a response orbital projected into the unoccupied space. This lets the solver work with the response directly, using unoccupied Kohn–Sham orbitals for initial guesses and for interpreting the result.

The Tamm–Dancoff approximation (TDA) keeps the excitation block of the linear-response problem. CASTEP solves the eigenproblem $A X_I = \Omega_I X_I$ iteratively, using either block Davidson or conjugate gradients. The operator $A$ combines the Kohn–Sham energy differences and the induced Hartree and exchange–correlation response. The exchange–correlation kernel is adiabatic, meaning it has no explicit frequency dependence. Each eigenvalue $\Omega_I$ is a vertical excitation energy at the input geometry. The response vector $X_I$ gives the transition dipole and can be projected onto occupied-to-unoccupied Kohn–Sham transitions to help identify the state.

An unpolarised run targets singlets. Collinear spin-polarised runs can also give states with triplet character. CASTEP may label a root `spurious` when it has negligible optical strength and the solver's response diagnostic flags it [@Hesselmann2009TDDFT]. A dark transition can still be a physical state. Check the character and the contributing transitions before choosing a root for an excited-state calculation.

## Choose a calculation

For every TDDFT task in CASTEP 25.12, supply **one electronic k-point**, use **norm-conserving pseudopotentials**, and set `fix_occupancy : true` for a system with an insulating ground state. In `species_pot`, `NCP` requests an on-the-fly norm-conserving potential for an element. The default on-the-fly potentials can be ultrasoft. Metallic occupations, Hubbard U and spinor wavefunctions, including spin–orbit coupling, are unsupported. The implemented method is linear-response TDA. Real-time propagation, the full coupled response, Lanczos chains and the Dyson-equation method are unavailable here.

| What you want to calculate | How to request it |
| --- | --- |
| Excitation energies and transition dipoles | Set `task : spectral`, `spectral_theory : tddft`, `spectral_task : optics` and a positive `tddft_num_states`. |
| Excitation energies alone | Use the same spectral setup with `spectral_task : dos` or `spectral_task : bandstructure`. Both modes give a list of roots at the single input k-point. |
| Total energy and forces for a selected excited state | Set `task : singlepoint` with a positive, one-based `tddft_selected_state`. Request at least that many states. |
| Relaxation or molecular dynamics on a selected excited-state surface | Use the same state selection with `task : geometryoptimisation` or `task : moleculardynamics` at fixed cell. |
| Vibrations on a selected excited-state surface | Use `task : phonon`, `phonon_method : finitedisplacement` and the same state selection. CASTEP obtains the force constants from displaced structures. |

In optics, the choice of position operator matters. Use `tddft_position_method : crystal` for a periodic solid with a local or semilocal functional. It uses the response of the occupied orbitals to changes in the Bloch wavevector. For a molecule in a vacuum supercell, use `molecular`, the default, which evaluates the dipole using a real-space position operator centred on the molecule.

For a selected state the energy is $E_0 + \Omega_I$. Its force is the ground-state force minus the gradient of the excitation energy with respect to the atomic positions. Use a local or semilocal functional and Γ for force-based work. CASTEP warns that non-Γ forces are untested and does not implement the excited-state force correction for nonlocal XC, including hybrids. Hybrid excitation energies are available for supported kernels such as PBE0. TDDFT stress is unavailable, so set `fix_all_cell : true` in the cell file for geometry optimisation and use a fixed-volume ensemble for MD. Leave `calculate_stress` off. If the excited state can lower the symmetry, start with symmetry disabled.

If you plan to relax a state, start with a spectrum and identify the root you want from its character and band projections. Recheck those quantities as the geometry changes. Level crossings and near-degeneracies can change which state a given root index refers to. State-selected MD propagates nuclei on a selected surface.

## TDDFT keywords

Run `castep -help search tddft` to list the parameters available in your executable. Use `castep -help tddft_num_states`, for example, for help on a particular keyword.

| Parameter | Default in CASTEP 25.12 | What to set |
| --- | --- | --- |
| `tddft_num_states` | 0, or the selected state index if positive | Number of roots to converge. Increase it to cover the energy range or state of interest. CASTEP raises it to at least `tddft_selected_state` when needed. |
| `tddft_selected_state` | 0 | One-based root index for a state-specific calculation. Use 0 for a spectrum without a selected state. |
| `tddft_eigenvalue_tol` | $10^{-6}$ eV | Positive energy tolerance for accepting a root. |
| `tddft_convergence_win` | 2 | Number of iterations in the convergence window. The eigenvalue must stay within the energy tolerance over this window. |
| `tddft_max_iter` | 50 for Davidson, 200 for CG | Iteration limit for the TDDFT eigensolver. |
| `tddft_nextra_states` | The integer part of $\sqrt{N}$, with a minimum of 1, for $N$ requested roots | Number of extra Davidson trial roots. They help build the subspace and are not required to converge. |
| `tddft_xc_functional` | Ground-state XC functional | Adiabatic exchange–correlation kernel, for example `LDA` or `PBE`. |
| `tddft_xc_definition` | Ground-state definition or the named TDDFT kernel | Optional parameter block of functional components and weights, with one component and weight per line. Use this block to supply a custom response-kernel definition. |
| `tddft_method` | `HUTTER` | Use `HUTTER`. |
| `tddft_eigenvalue_method` | `DAVIDSON` | Use `DAVIDSON` for block Davidson or `CG` for conjugate gradients. |
| `tddft_approximation` | `TAMM-DANCOFF` | Use `TAMM-DANCOFF`. |
| `tddft_position_method` | `MOLECULAR` | Use `MOLECULAR` for a molecule or `CRYSTAL` for periodic optics with local or semilocal XC. |

## Read the output

| File | What to look for |
| --- | --- |
| `seed.castep` | The TDDFT banner, solver progress and excitation energies with convergence estimates. A selected-state run also reports its total energy and, when calculated, its forces. |
| `seed.tddft` | Excitation energies in eV, convergence flags, state character, projections onto Kohn–Sham transitions and complex Cartesian transition dipoles for optics. See the [file format](../../file-formats/tddft.md). |
| `seed.bands` | Kohn–Sham eigenvalues at the electronic k-point. These are useful for checking the ground-state band ordering and direct gap. |
| `seed_tddft.bands` | For a spectral run, a one-k-point file containing the ground-state reference followed by the requested excitation energies, in Hartree. |
| `seed_tddft.ome_bin` | Binary optical matrix elements from `spectral_task : optics`. The transition dipoles in `seed.tddft` are convenient for inspecting individual lines. |
| `seed_tddft-out.cell` | Cell written by the spectral run, with symmetry operations omitted. |

Check the first `tddft_num_states` rows of the spectroscopic table. Extra Davidson roots can appear with `Converged = No` even in a successful run. Use the magnitude of the complex dipole projected onto the light polarisation to compare transitions. The reported band-projection weights depend on how much of the response is represented by the available Kohn–Sham bands.

If one of the requested roots fails to converge, check the ground-state SCF first. For Davidson, try enlarging the extra-state subspace, especially if the last requested root falls in a group of nearly degenerate states. Increase `tddft_max_iter` if the roots are still settling at the iteration limit. CASTEP writes a checkpoint before stopping on unconverged requested roots. Keep output from different runs in fresh directories, since CASTEP appends to the `.tddft` file.

## Worked examples for GaAs and Si

These two-atom primitive cells exercise periodic TDDFT optics in CASTEP 25.12. Both use LDA and on-the-fly norm-conserving pseudopotentials. The GaAs example samples the L point and the Si example samples Γ. Copy the common parameters into both `gaas.param` and `si.param`. Use the matching cell file and run each seed in a fresh directory.

`gaas.param` and `si.param`

```castep_param
task : spectral
spectral_task : optics
spectral_theory : tddft
xc_functional : lda
fix_occupancy : true
cut_off_energy : 400 eV
elec_energy_tol : 1e-10 eV
tddft_num_states : 8
tddft_nextra_states : 4
tddft_eigenvalue_tol : 1e-5 eV
tddft_eigenvalue_method : davidson
tddft_position_method : crystal
rand_seed : 1234567
num_dump_cycles : 0
```

`gaas.cell`

```castep_cell
%block lattice_cart
ang
0 2.82685 2.82685
2.82685 0 2.82685
2.82685 2.82685 0
%endblock lattice_cart

%block positions_frac
Ga 0.00 0.00 0.00
As 0.25 0.25 0.25
%endblock positions_frac

%block kpoints_list
0.5 0.5 0.5 1
%endblock kpoints_list

%block species_pot
Ga NCP
As NCP
%endblock species_pot
```

`si.cell`

```castep_cell
%block lattice_cart
ang
0 2.7155 2.7155
2.7155 0 2.7155
2.7155 2.7155 0
%endblock lattice_cart

%block positions_frac
Si 0.00 0.00 0.00
Si 0.25 0.25 0.25
%endblock positions_frac

%block kpoints_list
0 0 0 1
%endblock kpoints_list

%block species_pot
Si NCP
%endblock species_pot
```

Run each command beside its input pair. See [Running CASTEP](../Getting_Started/running_castep.md) for executable names and launch options.

```sh
castep gaas
castep si
```

| Material and k-point | Requested roots converged | First six excitation energies (eV, in output order) |
| --- | ---: | --- |
| GaAs at L | 8 of 8 | 0.4771, 1.9910, 2.2583, 2.4355, 2.6787, 3.2674 |
| Si at Γ | 8 of 8 | 2.2202, 2.2202, 2.2202, 2.2873, 2.2873, 2.2873 |

In the Si example the first group has very small transition dipoles. The group near 2.2873 eV has much larger dipoles and contributes more strongly to Γ-point absorption. For a given polarisation, the oscillator strength is proportional to the excitation energy times the squared magnitude of the dipole projected onto that polarisation. Compare groups of nearly degenerate states together, since the individual eigenvectors can rotate within the group.

Each run samples vertical transitions at just one k-point. This is enough to see how excitation energies and dipoles are reported. Comparison with a measured bulk absorption spectrum requires Brillouin-zone sampling, and the indirect edge of Si also involves phonons.

Check the Kohn–Sham spectrum when adapting the example to another k-point. In test runs for this GaAs cell at Γ with symmetry enabled, the LDA calculation gave a zero Kohn–Sham gap at both 750 and 1000 eV. CASTEP still returned converged TDDFT roots because fixed occupations were imposed. Those roots do not establish that the ground-state reference describes an insulator. The worked GaAs example uses L, where the direct gap in the sampled Kohn–Sham spectrum is open. It does not establish an insulating gap throughout the Brillouin zone.

For quantitative work, converge the cutoff and FFT grid for the chosen potentials, check the ground-state band ordering and test the sensitivity to the exchange–correlation approximation. The values here are checks for reproducing the workflow with these inputs.
