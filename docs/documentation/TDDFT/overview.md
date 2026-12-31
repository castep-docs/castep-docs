# Time-dependent density functional theory (TDDFT)

A ground-state DFT calculation gives you Kohn–Sham orbitals and their energies. With TDDFT, you can ask which electronic excitations the system supports and which of them couple to light. If you want to know how the atoms move after excitation, use the spectrum to identify a state and then calculate the forces on that state's potential-energy surface. The worked examples were tested with CASTEP 25.12.

## How CASTEP finds the excited states

CASTEP first converges the ground-state density. It then calculates the linear response of the occupied orbitals to a small perturbation. In the plane-wave formulation of Hutter [@Hutter2003TDDFT], each occupied orbital has a response orbital projected into the unoccupied space. This lets the solver work with the response directly, using unoccupied Kohn–Sham orbitals for initial guesses and for interpreting the result.

The Tamm–Dancoff approximation (TDA) keeps the excitation block of the linear-response problem. CASTEP solves the eigenproblem $A X_I = \Omega_I X_I$ iteratively, using either block Davidson or conjugate gradients. The operator $A$ combines the Kohn–Sham energy differences and the induced Hartree and exchange–correlation response. The exchange–correlation kernel is adiabatic, meaning it has no explicit frequency dependence. Each eigenvalue $\Omega_I$ is a vertical excitation energy at the input geometry. The response vector $X_I$ gives the transition dipole and can be projected onto occupied-to-unoccupied Kohn–Sham transitions to help identify the state.

Converging the eigensolver gives you roots of the chosen approximation. Standard adiabatic kernels miss genuine double excitations and local or semi-local kernels can give poor energies for long-range charge transfer [@Maitra2022TDDFT]. In solids, local kernels also lack the long-range response needed to describe some excitonic spectra [@Reining2002TDDFT].

A run without spin polarisation targets singlet response. Collinear spin-polarised runs can also give states with triplet character. CASTEP uses a response-kernel diagnostic to flag some roots as `spurious`, including in runs that do not calculate dipoles [@Hesselmann2009TDDFT]. A small transition dipole alone does not make a root spurious. A physical state can be optically dark. Check the character and the contributing transitions before choosing a root for an excited-state calculation.

## Choose a calculation

For TDDFT calculations, supply **one electronic k-point**, use **norm-conserving pseudopotentials**, and set `fix_occupancy : true` for a system with an insulating ground state. In `species_pot`, `NCP` requests an on-the-fly norm-conserving potential for an element. The default on-the-fly potentials can be ultrasoft. Metallic occupations, Hubbard U and spinor wavefunctions, including spin–orbit coupling, are unsupported. The implemented method is linear-response TDA. Real-time propagation, the full coupled response, Lanczos chains and the Dyson-equation method are unavailable here.

| What you want to calculate | How to request it |
| --- | --- |
| Excitation energies and transition dipoles | Set `task : spectral`, `spectral_theory : tddft`, `spectral_task : optics` and a positive `tddft_num_states`. |
| Excitation energies alone | Use the same spectral setup with `spectral_task : dos` or `spectral_task : bandstructure`. Both modes give a list of roots at the single input k-point. |
| Total energy and forces for a selected excited state | Set `task : singlepoint` with a positive, one-based `tddft_selected_state`. Request at least that many states. |
| Relaxation or molecular dynamics on a selected excited-state surface | Use the same state selection with `task : geometryoptimisation` or `task : moleculardynamics` at fixed cell. |
| Vibrations on a selected excited-state surface | Use forces from separate selected-state single points at displaced geometries. See the [N~2~ stretch example](#estimate-the-nn-stretch-from-forces) for a CASTEP 25.12 limitation of the built-in phonon workflow. |

In optics, the choice of position operator matters. Use `tddft_position_method : crystal` for a periodic solid with a local or semi-local functional. It uses the response of the occupied orbitals to changes in the Bloch wavevector. For a molecule in a vacuum supercell, use `molecular`, the default, which evaluates the dipole using a real-space position operator centred on the molecule.

For a selected state the energy is $E_0 + \Omega_I$. Its force is the ground-state force minus the gradient of the excitation energy with respect to the atomic positions. Use a local or semi-local functional and $\Gamma$ for force-based work. CASTEP warns that non-$\Gamma$ forces are untested and does not implement the excited-state force correction for non-local XC, including hybrids. Hybrid excitation energies are available for supported kernels such as PBE0. TDDFT stress is unavailable, so set `fix_all_cell : true` in the cell file for geometry optimisation and use a fixed-volume ensemble for MD. Leave `calculate_stress` off. If the excited state can lower the symmetry, start with symmetry disabled.

If you plan to relax a state, start with a spectrum and identify the root you want from its character and band projections. Recheck those quantities as the geometry changes. Level crossings and near-degeneracies can change which state a given root index refers to. MD uses the forces of the requested root at each geometry. It does not propagate electronic populations or include surface hopping.

## TDDFT keywords

Run `castep -help search tddft` to list the parameters available in your executable. Use `castep -help tddft_num_states`, for example, for help on a particular keyword.

| Parameter | Default in CASTEP 25.12 | What to set |
| --- | --- | --- |
| `tddft_num_states` | 0, or the selected state index if positive | Number of roots to converge. Increase it to cover the energy range or state of interest. CASTEP raises it to at least `tddft_selected_state` when needed. |
| `tddft_selected_state` | 0 | One-based root index for a state-specific calculation. Use 0 for a spectrum without a selected state. |
| `tddft_eigenvalue_tol` | $10^{-6}$ eV | Positive energy tolerance for accepting a root. |
| `tddft_convergence_win` | 2 | Accepted and reported by CASTEP 25.12. The Davidson and CG solvers in this release use eigenvalue changes and do not apply a convergence window. |
| `tddft_max_iter` | 50 for Davidson, 200 for CG | Iteration limit for the TDDFT eigensolver. |
| `tddft_nextra_states` | The integer part of $\sqrt{N}$, with a minimum of 1, for $N$ requested roots | Number of extra Davidson trial roots. They help build the subspace and are not required to converge. This setting also contributes to the size of the virtual orbital set for initialisation and analysis. |
| `tddft_xc_functional` | Ground-state XC functional | XC functional for the response and for constructing the virtual orbital set used for initial guesses and projections, for example `LDA` or `PBE`. |
| `tddft_xc_definition` | Ground-state definition or the named TDDFT kernel | Optional parameter block of functional components and weights, with one component and weight per line. Use this block to supply a custom response-kernel definition. |
| `tddft_method` | `HUTTER` | Use `HUTTER`. |
| `tddft_eigenvalue_method` | `DAVIDSON` | Use `DAVIDSON` for block Davidson or `CG` for conjugate gradients. |
| `tddft_approximation` | `TAMM-DANCOFF` | Use `TAMM-DANCOFF`. |
| `tddft_position_method` | `MOLECULAR` | Use `MOLECULAR` for a molecule or `CRYSTAL` for periodic optics with local or semi-local XC. |

## Read the output

| File | What to look for |
| --- | --- |
| `seed.castep` | The TDDFT banner, solver progress and excitation energies with convergence estimates. A selected-state run also reports its total energy and, when calculated, its forces. |
| `seed.tddft` | Excitation energies in eV, convergence flags, state character, projections onto Kohn–Sham transitions and complex Cartesian transition dipoles for optics. The projection table lists squared overlaps with unoccupied Kohn–Sham bands for each contributing occupied band. See the [file format](../../file-formats/tddft.md). |
| `seed.bands` | Eigenvalues of the refined Kohn–Sham reference at the electronic k-point. They can help check the band ordering when the ground-state and TDDFT functionals match. If you changed the TDDFT functional, check the ground-state gap in a separate ground-state calculation. |
| `seed_tddft.bands` | For a spectral run, a one-k-point file containing the ground-state reference followed by the requested excitation energies, in Hartree. |
| `seed_tddft.ome_bin` | Binary optical matrix elements from `spectral_task : optics`. The transition dipoles in `seed.tddft` are convenient for inspecting individual lines. |
| `seed_tddft-out.cell` | Cell written by the spectral run, with symmetry operations omitted. |

In the spectroscopic table, check the first `tddft_num_states` rows. If the file contains multiple output blocks, read the block for the run or geometry you are analysing. Extra Davidson roots can appear with `Converged = No` even in a successful run. For a given polarisation, use the transition energy times the squared magnitude of the projected complex dipole to compare relative oscillator strengths. The reported band-projection weights depend on how much of the response is represented by the available Kohn–Sham bands.

If one of the requested roots fails to converge, check the ground-state SCF first. For Davidson, try enlarging the extra-state subspace, especially if the last requested root falls in a group of nearly degenerate states. Increase `tddft_max_iter` if the roots are still settling at the iteration limit. CASTEP writes a checkpoint before stopping if any requested roots still fail to converge. Keep output from different runs in fresh directories, since CASTEP appends to the `.tddft` file.

## Worked examples for GaAs and Si

These two-atom primitive cells demonstrate periodic TDDFT optics. Both use LDA and on-the-fly norm-conserving pseudopotentials. The GaAs example samples the $L$ point and the Si example samples $\Gamma$. Copy the common parameters into both `gaas.param` and `si.param`. Use the matching cell file and run each seed in a fresh directory.

```castep_param {title="gaas.param and si.param"}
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

```castep_cell {title="gaas.cell"}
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

```castep_cell {title="si.cell"}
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
| GaAs at $L$ | 8 of 8 | 0.4771, 1.9910, 2.2583, 2.4355, 2.6787, 3.2674 |
| Si at $\Gamma$ | 8 of 8 | 2.2202, 2.2202, 2.2202, 2.2873, 2.2873, 2.2873 |

In the Si example the first group has very small transition dipoles. The group near $2.2873\,\mathrm{eV}$ has much larger dipoles and contributes more strongly to $\Gamma$-point absorption. For a given polarisation, the oscillator strength is proportional to the excitation energy times the squared magnitude of the dipole projected onto that polarisation. Compare groups of nearly degenerate states together, since the individual eigenvectors can rotate within the group.

Each run samples vertical transitions at just one k-point. This is enough to see how excitation energies and dipoles are reported. Comparison with a measured bulk absorption spectrum requires Brillouin-zone sampling beyond this TDDFT workflow. The indirect edge of Si also involves phonons. For a multi-k-point independent-particle calculation, see the [CASTEP optics tutorial](../../tutorials/Optics/Optics.md).

Check the Kohn–Sham spectrum when adapting the example to another k-point. In test runs for this GaAs cell at $\Gamma$ with symmetry enabled, the LDA calculation gave a zero Kohn–Sham gap at both 750 and 1000 eV. CASTEP still returned converged TDDFT roots because fixed occupations were imposed. Those roots do not establish that the ground-state reference describes an insulator. The worked GaAs example uses $L$, where the direct gap in the sampled Kohn–Sham spectrum is open. It does not establish an insulating gap throughout the Brillouin zone.

For quantitative work, converge the cutoff and FFT grid for the chosen potentials, check the ground-state band ordering and test the sensitivity to the exchange–correlation approximation. The values here are checks for reproducing the workflow with these inputs.

## Molecular TDDFT at $\Gamma$ with N~2~ { #molecular-tddft-at-with-n2 }

A molecule makes it easier to see what a list of roots is telling you. Here, the first converged root is flagged as spurious, while a higher root carries much of the optical strength. The same molecule also gives a small example of relaxing an excited state.

For this test, copy `N_00.recpot` from `Test/TDDFT/TDDFT-spectral/` in the CASTEP 25.12 source distribution into the run directory. The initial N–N distance of 1.3786 Å and the 6 Å cell make this a short workflow check. To compare with gas-phase measurements, converge the cell size and cutoff, test the choice of functional and start the vertical spectrum at an appropriate ground-state geometry.

```castep_cell {title="n2.cell"}
%block lattice_abc
ang
6.0 6.0 6.0
90.0 90.0 90.0
%endblock lattice_abc

%block positions_abs
ang
N -0.6893 0.0 0.0
N  0.6893 0.0 0.0
%endblock positions_abs

%block species_pot
N N_00.recpot
%endblock species_pot

%block kpoints_list
0 0 0 1
%endblock kpoints_list

fix_all_cell : true
```

```castep_param {title="n2.param"}
task : spectral
spectral_theory : tddft
spectral_task : optics
xc_functional : lda
fix_occupancy : true
cut_off_energy : 300 eV
elec_energy_tol : 1e-10 eV
tddft_eigenvalue_tol : 1e-5 eV
tddft_position_method : molecular
tddft_num_states : 10
tddft_nextra_states : 4
rand_seed : 1234567
num_dump_cycles : 0
```

Run `castep n2` and open `n2.tddft`. All ten requested roots converged in the reference run. State 1 is at 5.7536 eV and is marked `spurious`. States 2 and 3 form a pair near 6.4026 eV, with small dipoles. The strongest line among the ten roots is state 9 at 11.5308 eV.

![Stick spectra for GaAs, Si and nitrogen. Dots mark the positions of individual roots or unresolved groups, including transitions with very weak optical strength.](optical-transitions.png)

Each root contributes the sum of its three Cartesian weights, $\Omega_I\sum_\alpha |d_{I,\alpha}|^2$. The plot combines roots within 1 meV of the lowest root in a group, then scales each panel by its strongest line. The panel scales are independent. A low excitation energy can correspond to a weak optical transition, as the first group of Si roots illustrates.

### Follow a selected state

Use the same cell and start a new run. Remove `spectral_theory` and `spectral_task`, replace the task and root-count lines, and add the selected state and relaxation limits.

```castep_param
task : geometryoptimisation
tddft_num_states : 4
tddft_selected_state : 2
geom_max_iter : 2
calculate_stress : false
```

The state-2 relaxation converged in two steps. The N–N distance increased from 1.3786 to about 1.4275 Å and the selected-state energy fell by about 83 meV. Roots 2 and 3 lie close together and share the same dominant orbital-transition subspace. Inspect the pair together when following it through the relaxation or changing the calculation settings.

![Nitrogen state-2 relaxation. The bond length increases, the energy decreases and the maximum force falls by nearly three orders of magnitude.](nitrogen-relaxation.png)

To regenerate both figures, use the [plotting script](plot_examples.py) with Matplotlib and NumPy. Pass the GaAs, Si and N~2~ optics `.tddft` files in that order, followed by the N~2~ relaxation `.geom` file.

### Try the other workflows

Use a fresh directory for each variation. The following variations cover additional TDDFT workflows. They use the same N~2~ cell unless a different reference input is specified.

| What to try | Input change and check |
| --- | --- |
| Conjugate gradients | Starting from the relaxation setup, set `task : singlepoint` and `tddft_eigenvalue_method : cg`. Remove `geom_max_iter`. State 2 was 6.4026 eV at the initial geometry with both CG and Davidson, to four decimal places. |
| Fixed-volume excited-state MD | Starting from the relaxation setup, set `task : moleculardynamics` and remove `geom_max_iter`. Add `md_ensemble : nve`, `md_temperature : 100 K`, `md_delta_t : 0.25 fs` and `md_num_iter : 2`. The short run writes a `.md` trajectory and recomputes the selected-state forces at the new geometries. The two steps verify the workflow. |
| Collinear spin | In the optics setup, use `spin_polarised : true`, `spin : 0` and `tddft_num_states : 5`. With these settings, the lowest calculated root was flagged as a triplet at 4.2493 eV. Request more roots if you need the singlets at higher energy. |
| Separate response kernel | Keep `xc_functional : lda` and set `tddft_xc_functional : pbe` in the optics setup to keep the self-consistent ground state at LDA while using PBE for the response kernel and the virtual orbital calculation. For a block input, use `%block tddft_xc_definition` with a line such as `LDA 1.0`, followed by `%endblock tddft_xc_definition`. |
| Hybrid response | Use the shipped `Test/TDDFT/TDDFT-spe/N2-PBE0` inputs. Change to the optics task and replace the state selection with `tddft_num_states : 3`. This gives a compact PBE0 test of molecular excitation energies and dipoles. |
| Energy-only spectral modes | In the Si example, use `spectral_task : dos` or `spectral_task : bandstructure`. Both completed and wrote `si_tddft.bands` with the same one-k-point representation. Use `optics` to get transition dipoles. |

### Estimate the N–N stretch from forces

CASTEP 25.12 recognises the combination of TDDFT state selection and `phonon_method : finitedisplacement`. In the N~2~ test, the built-in phonon task stopped during the force check because its TDDFT reference wavefunction had not been written. The displaced-geometry routine in that release also lacks a fresh TDDFT solve before it requests forces. Use independent selected-state single points to obtain the force at each displacement.

Start at the relaxed bond length. Move the two nuclei equally and in opposite directions so the bond length changes by $+h$ or $-h$. In both geometries compute `task : singlepoint` using state 2, Davidson and `tddft_eigenvalue_tol : 1e-6 eV`. Confirm that the relevant roots retain their character. For the bond along $x$, read the two $x$ forces from the **TDDFT Forces** block. The force conjugate to bond length is $F_r=(F_{2x}-F_{1x})/2$. Estimate the stretch force constant as $k=[F_r(r-h)-F_r(r+h)]/(2h)$ and use the reduced mass $\mu$ to obtain the harmonic wavenumber $\tilde{\nu}=\sqrt{k/\mu}/(2\pi c)$ in consistent units.

With $h=0.005$ Å the test gives about 65.79 eV/Å^2^ and 1599 cm^-1^ for $^{14}\mathrm{N}_2$. Halving the displacement gives 65.59 eV/Å^2^ and 1596 cm^-1^. At the same geometry and displacement, a second difference of the selected-state energies gives 67.38 eV/Å^2^. Repeating the force calculation for the nearby root 3 gives 66.13 eV/Å^2^ at $h=0.005$ Å.

These are checks on the workflow. Raising the cutoff alone from 300 to 450 eV changes the force on each N atom at the original relaxed geometry from about 0.004 to 4.86 eV/Å along the bond. Changing only `grid_scale` to 2.0 at 300 eV leaves the bond-axis force near 0.004 eV/Å. Even a small change on halving the displacement does not show that the basis or relaxed geometry is converged. For a quantitative wavenumber, converge the cell size, cutoff and FFT grid, relax again at those settings, and compare force and energy curvatures.
