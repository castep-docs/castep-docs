# Deformation Potentials by Finite Displacement: Antiferromagnetic MnO

This tutorial calculates the deformation potentials of the band gap of manganese oxide (MnO) with the finite displacement method of the [elastic constants task](../../documentation/Elastic_Constants/Cij_DFPT.md). It uses three features that the linear response method does not support: ultrasoft pseudopotentials, non-collinear (vector) spins and DFT+U. It follows on from the [diamond deformation potentials tutorial](deformation_potentials.md), which explains the quantities calculated; the background is described in [Deformation potentials](../../documentation/Elastic_Constants/deformation_potentials.md).

!!! warning "A much more demanding calculation"

    The inputs here are considerably more complex than in the diamond tutorials, and the calculation takes much longer: about two hours on 4 cores (roughly 45 minutes for the geometry optimisation and an hour for the elastic constants), compared with about a minute for diamond. Every part of it adds to the cost:

    * spinor wavefunctions, which have two components and twice as many bands as a collinear calculation;
    * a magnetic cell of four atoms, with the lower symmetry of the antiferromagnetic order;
    * ultrasoft pseudopotentials for Mn including the 3s and 3p semi-core states, which need a high cut-off energy;
    * the self-consistent DFT+U occupation matrices;
    * the finite displacement method itself, which needs a self-consistent calculation for each of 24 strained structures (six strains, four strain amplitudes each).

    It is worth running it in parallel, and starting it before reading on.

MnO has the rock salt structure. Below 118 K the Mn moments order antiferromagnetically: the moments are parallel within each (111) plane of Mn atoms, and alternate in direction from one plane to the next (type-II antiferromagnetic order), with the moments lying in the (111) planes. The magnetic cell is rhombohedral, with two Mn and two O atoms. A semi-local functional underestimates the band gap of MnO badly, so we add a Hubbard $U$ on the Mn 3d states.

## Step 1: optimise the structure

As for any elastic constants calculation, the structure must first be optimised with the same parameters as will be used for the elastic constants. Start from the experimental lattice constant of the rock salt cell, $a = 4.445$ Å:

```castep_cell {title="MnO.cell"}
%block lattice_cart
ang
   4.445   2.2225  2.2225
   2.2225  4.445   2.2225
   2.2225  2.2225  4.445
%endblock lattice_cart

%block positions_frac
Mn  0.00  0.00  0.00  SPIN=  2.04  2.04 -4.08
Mn  0.50  0.50  0.50  SPIN= -2.04 -2.04  4.08
O   0.25  0.25  0.25
O   0.75  0.75  0.75
%endblock positions_frac

%block hubbard_u
eV
Mn d: 4.0
%endblock hubbard_u

kpoint_mp_grid : 3 3 3
symmetry_generate
quantisation_axis : 1 1 -2
```

The two Mn atoms are in neighbouring (111) planes. With non-collinear spins, the initial moment on each atom is a vector, given with `SPIN=` in Cartesian coordinates. Here the moments are 5 $\mu_B$ along $\pm[1\,1\,\bar{2}]$, which lies in the (111) plane. When symmetry is used with non-collinear spins, CASTEP needs a `quantisation_axis`, which we set along the moments.

```castep_param {title="MnO.param"}
task                : geometryoptimisation
xc_functional       : LDA_PW
cut_off_energy      : 700 eV
spin_polarised      : true
spin_treatment      : vector
spin_orbit_coupling : false
fix_occupancy       : true
metals_method       : dm
write_cell_structure : true
```

* `spin_treatment : vector` gives non-collinear spins, with spinor wavefunctions. With vector spins, spin-orbit coupling is switched on by default; we switch it off, since it is weak for the Mn 3d states and is not needed for this example.
* MnO is an insulator, so the occupancies are fixed. `metals_method : dm` (density mixing) is needed for the initial moments set with `SPIN=` to be used.
* The cut-off energy of 700 eV is above the "fine" value of the on-the-fly Mn pseudopotential. The elastic constants depend on the stress, which converges more slowly with cut-off than the energy: at 500 eV the stress of this cell is wrong by about 90 GPa, while at 700 and 900 eV it agrees to 0.5 GPa.
* `write_cell_structure : true` writes the optimised structure to `MnO-out.cell`.

Run CASTEP:

```sh
mpirun -np 4 castep.mpi MnO
```

The optimisation takes 4 LBFGS iterations, and leaves a residual pressure of $-0.05$ GPa. The optimised cell is slightly smaller than the experimental one (a pseudo-cubic lattice constant of 4.417 Å), and is no longer cubic: it is contracted along [111], with a pseudo-cubic angle of 91.0°. This rhombohedral distortion is physical. In the antiferromagnetic phase the cubic symmetry is broken by the magnetic order, and the exchange interaction between the (111) planes of opposite moments pulls them together (exchange striction). The experimental angle at low temperature is about 90.6°; DFT+U usually gives a somewhat larger distortion, which increases with $U$.

## Step 2: elastic constants and deformation potentials

Make a new directory, and copy in `MnO.cell` with the `lattice_cart` block replaced by the optimised lattice from `MnO-out.cell`. Then add the spectral k-points at which to calculate the deformation potentials:

```castep_cell
%block spectral_kpoint_list
0.0 0.0 0.0 0.25
0.5 0.5 0.5 0.25
0.5 0.0 0.0 0.25
0.5 0.5 0.0 0.25
%endblock spectral_kpoint_list
```

These are $\Gamma$ and three zone-boundary points of the magnetic cell. CASTEP adds the k-points related to these by symmetry, and only looks for the band edges among them (see [Things to note](#things-to-note)).

The `.param` file is:

```castep_param {title="MnO.param"}
task                          : elastic
elastic_method                : finitedisplacement
elastic_calc_deformation_pot  : true
elastic_calc_elastic_ion_corr : false
xc_functional                 : LDA_PW
cut_off_energy                : 700 eV
finite_basis_corr             : automatic
spin_polarised                : true
spin_treatment                : vector
spin_orbit_coupling           : false
fix_occupancy                 : true
metals_method                 : dm
spectral_nbands               : 48
```

* `finite_basis_corr : automatic` matches the geometry optimisation, where it is the default. It is not the default for `task : elastic`, and without it the stress of the optimised cell is about $-4.5$ GPa, from the finite basis set (Pulay) stress at this cut-off, which changes the elastic constants and the pressure coefficient of the gap.
* `elastic_method : finitedisplacement` is required: CASTEP stops with an error if linear response is requested with ultrasoft pseudopotentials, vector spins or DFT+U.
* The deformation potentials are frozen-ion quantities, so we skip the relaxed-ion correction to the elastic constants with `elastic_calc_elastic_ion_corr : false`, which saves the calculation of the $\Gamma$-point force constants by finite displacements. The pressure coefficient of the gap is then calculated from the frozen-ion elastic constants, and the output says so.
* There are 42 valence electrons, and with spinors each band holds one electron, so `spectral_nbands : 48` includes the six lowest conduction bands.

Run CASTEP again:

```sh
mpirun -np 4 castep.mpi MnO
```

CASTEP first finds the ground state of the unstrained cell, then of each strained cell in turn. For each strained cell it also saves the self-consistent potential and Hubbard occupation matrix, from which it builds the strained Hamiltonian at the spectral k-points once all the strains are done.

## Results

The elastic constants are printed first. As `elastic_calc_elastic_ion_corr` is off, they are the frozen-ion constants:

```text
          Thermodynamic Elastic Constants Tensor (Frozen Ion) (GPa)
 -------------------------------------------------------------------------------
    281.924105   145.165217   145.127858    -1.451008    -7.048523    -7.123864
    145.165217   281.924105   145.127858    -7.048523    -1.451008    -7.123864
    145.127858   145.127858   281.847392    -7.049340    -7.049340    -1.521869
     -1.451008    -7.048523    -7.049340    89.409971    -1.830199    -1.833025
     -7.048523    -1.451008    -7.049340    -1.830199    89.409971    -1.833025
     -7.123864    -7.123864    -1.521869    -1.833025    -1.833025    89.472553
 ===============================================================================
```

Apart from the small elements that couple the normal and shear strains, which come from the rhombohedral distortion, this has the form of a cubic crystal, with $C_{11} = 282$ GPa, $C_{12} = 145$ GPa and $C_{44} = 89$ GPa.

Then comes the summary of the deformation potentials:

```text
 ===============================================================================
                     Deformation Potentials at the Band Edges
 ===============================================================================
 Acoustic, frozen-ion band energy derivatives per unit strain (engineering
 shear), averaged over degenerate states. Single bands are relative to the
 average potential, so are not absolute; the gap deformation potential is.
 The VBM and CBM are found among the spectral k-points only, so may not be
 the true band edges.

 Edge  Spin           k-point (fractional)     Equiv   Bands   Energy (eV)
 VBM     1       0.50000   0.50000   0.50000       1   39-42      6.913051
 CBM     1       0.00000   0.00000   0.00000       1   43-44      8.475607

 Edge  Spin       xx       yy       zz       yz       zx       xy  dE/dlnV
 VBM     1   -14.255  -14.255  -14.255   -0.214   -0.213   -0.213  -14.255
 CBM     1   -18.143  -18.143  -18.143    0.089    0.089    0.089  -18.143

 Deformation potentials in eV per unit strain.
 dE/dlnV = (xx+yy+zz)/3 is the volume deformation potential.
 Equiv counts the symmetry-equivalent edge k-points, whose deformation
 potentials are rotations of those shown.

 Deformation potential of the gap, dEg/dlnV     :     -3.888348 eV
 Pressure coefficient of the gap, dEg/dP         :      0.020202 eV/GPa
 (from the frozen-ion elastic constants)

 See MnO.dbands_dstrain for the derivatives of every band.
 ===============================================================================
```

* With non-collinear spins there is a single spin channel, and each band holds one electron, so the 42 valence electrons fill bands 1 to 42. In this antiferromagnet every band is doubly degenerate: time reversal, which reverses the moments, combined with the translation that takes one Mn atom to the other, is a symmetry of the crystal, and together with inversion it pairs the states at every k-point. In `MnO.dbands_dstrain` the bands therefore come in pairs. The summary averages over each degenerate set: at the VBM, the two highest pairs (bands 39 to 42) are degenerate to within the tolerance used.
* Among the spectral k-points, the VBM is at $(\tfrac{1}{2}, \tfrac{1}{2}, \tfrac{1}{2})$, the zone boundary of the magnetic cell along [111], and the CBM is at $\Gamma$, giving an indirect gap of 1.56 eV. This is larger than the LDA gap, because of the Hubbard $U$, but still well below the experimental gap of about 4 eV.
* Both edges move down when the crystal is expanded, the CBM faster than the VBM, so the gap deformation potential, $a_{\mathrm{gap}} = -3.89$ eV, is negative: the gap opens under compression.
* The shear components are small, and the same for $yz$, $zx$ and $xy$. Together these make up a uniaxial strain along the [111] axis of the magnetic order, which is the only shear that the trigonal symmetry of the antiferromagnet allows to shift these band edges.
* The pressure coefficient of the gap is $+20.2$ meV/GPa, from the compliances of the same calculation. For a cubic crystal it would be $-a_{\mathrm{gap}}/B$; here the bulk modulus from the elastic constants above, $B = (C_{11} + 2C_{12})/3 = 191$ GPa, gives $+20.4$ meV/GPa, and the small difference comes from the shears that a hydrostatic pressure produces in the rhombohedral cell.

## Things to note

* The band edges are only found among the spectral k-points, here four high-symmetry points. Calculate the band structure first to find the true band edges, and include their k-points in `spectral_kpoint_list`.
* The deformation potentials are acoustic and frozen-ion: the atoms move with the strain. In the magnetic cell the O atoms are not fixed by symmetry, and the `Force-corrected internal strain tensor` in `MnO.castep` shows forces on them under every strain; their relaxation would add to the deformation potentials.
* The pressure coefficient uses the frozen-ion elastic constants of the calculation, as `elastic_calc_elastic_ion_corr` is off.
* The results depend on the value of $U$, as the band edges of MnO have Mn 3d character.

## Things to try

* Repeat the calculation without the `hubbard_u` block, and compare the gap and its deformation potential.
* Repeat the calculation with collinear spins (`spin_treatment : scalar`, with `SPIN= 5` and `SPIN= -5` on the two Mn atoms and no `quantisation_axis`). Without spin-orbit coupling the direction of the moments does not matter, so the results should agree with the non-collinear calculation, at a lower cost.
* Check the convergence with respect to the k-point sampling `kpoint_mp_grid`.
