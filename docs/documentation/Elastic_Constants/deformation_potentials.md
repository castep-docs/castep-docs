# Deformation Potentials

## What are deformation potentials?

Strain changes the band structure of a crystal. The *deformation potentials* are the derivatives of the band energies with respect to strain,

$$ \Xi^{n\mathbf{k}}_{ij} = \frac{\partial \epsilon_{n\mathbf{k}}}{\partial \varepsilon_{ij}}, $$

for band $n$ at wavevector $\mathbf{k}$. They describe, for example, how band gaps change with pressure, the splitting of degenerate band edges in strained layers and devices, and the scattering of electrons and holes by acoustic phonons.

The most commonly quoted is the *volume* (hydrostatic) deformation potential,

$$ a^{n\mathbf{k}} = \frac{\partial \epsilon_{n\mathbf{k}}}{\partial \ln \Omega} = \frac{1}{3}\left(\Xi^{n\mathbf{k}}_{xx} + \Xi^{n\mathbf{k}}_{yy} + \Xi^{n\mathbf{k}}_{zz}\right), $$

where $\Omega$ is the cell volume. Shear strains split degenerate states, and the splittings are described by further deformation potentials (such as $b$ and $d$ for the top of the valence band of a cubic semiconductor [@BirPikus1974]).

!!! warning "Acoustic, not optical, deformation potentials"

    The deformation potentials calculated by CASTEP are *acoustic* deformation potentials: the change in the band energies per unit of a homogeneous strain of the crystal, which is the deformation produced by a long-wavelength acoustic phonon. They are **not** *optical* deformation potentials, which give the change in the band energies per unit relative displacement of the atoms within the cell (the displacement pattern of a zone-centre optical phonon), such as the $d_0$ of the valence band maximum of silicon and diamond. Optical deformation potentials are not calculated by the elastic constants task, and are needed separately, for example for the scattering of carriers by optical phonons.

!!! note "Absolute and relative deformation potentials"

    In a periodic calculation the band energies are only defined relative to the average electrostatic potential in the crystal, and this reference itself moves when the crystal is strained. The strain derivative of a single band energy is therefore not an *absolute* deformation potential. Differences between band energies, such as the band gap, do not depend on the reference, so deformation potentials of band gaps and of splittings between bands are well defined. Absolute deformation potentials need an additional calculation of how the reference potential changes with strain [@VandeWalle1989].

## Which quantity to use

CASTEP gives the derivative of every band energy at every k-point with respect to each strain component. Which combination of these is "the" deformation potential depends on the application. Because single band energies have no absolute reference (see the note above), use combinations that do not depend on the reference wherever possible:

1. **Band gap deformation potentials.** The volume deformation potential of a band gap, from the derivatives at the conduction band minimum (c) and valence band maximum (v),

    $$ a_{\mathrm{gap}} = \frac{\partial E_g}{\partial \ln \Omega} = \frac{1}{3}\sum_{i=x,y,z}\left(\Xi^{c}_{ii} - \Xi^{v}_{ii}\right), $$

    is the most commonly needed quantity. For a cubic crystal it gives the pressure coefficient of the gap, $\mathrm{d}E_g/\mathrm{d}P = -a_{\mathrm{gap}}/B$, where $B$ is the bulk modulus (also given by the elastic constants calculation). In general a hydrostatic pressure $P$ produces the strain $\varepsilon_i = -P\sum_{j=1}^{3} S_{ij}$, which is not isotropic and can include shears, so

    $$ \frac{\mathrm{d}E_g}{\mathrm{d}P} = -\sum_{i=1}^{6}\left(\Xi^{c}_{i} - \Xi^{v}_{i}\right)\sum_{j=1}^{3} S_{ij}, $$

    with $S_{ij}$ the compliance matrix and the derivatives in Voigt notation. CASTEP prints both $a_{\mathrm{gap}}$ and this pressure coefficient in the `.castep` file (see [Output](#output)). The same applies to any other energy difference, such as a direct gap or the separation of two conduction band valleys.

2. **Splittings of degenerate states.** Strains that lower the symmetry split degenerate band edges, such as the top of the valence band of a cubic semiconductor. The splittings are differences of band energies, and give the shear deformation potentials ($b$ and $d$ in the notation of Bir and Pikus [@BirPikus1974]). Note that conventions for these differ between authors by numerical factors and in the definition of the shear strain.

3. **Valley deformation potentials.** For a conduction band minimum in a valley along a direction $\hat{\mathbf{k}}$ (as in silicon and diamond), the derivatives have the form $\Xi_{ij} = \Xi_d\,\delta_{ij} + \Xi_u\,\hat{k}_i\hat{k}_j$ [@Herring1956]. The uniaxial deformation potential $\Xi_u$ is a difference between derivatives of the same band, and so is well defined; it describes the splitting of equivalent valleys under strain and intervalley scattering.

4. **Absolute deformation potentials** of a single band edge, as used for example in deformation potential estimates of carrier mobilities, cannot be read directly from the output. They need the change in the reference potential with strain, which requires a separate calculation such as a strained interface or surface [@VandeWalle1989]. Using the derivative of a single band as it stands, or referencing it to a deep (semi-core) band, are approximations, and it should be stated which was used.

When using the derivatives:

* make sure the spectral k-points include the actual band extrema;
* for degenerate states, average over the degenerate set (see [Output](#output));
* remember that the shear components are with respect to engineering shear strains;
* remember that the derivatives are frozen-ion (see below).

## Calculating deformation potentials with CASTEP

The derivatives of the band energies are calculated in an [elastic constants calculation](Cij_DFPT.md), with either the linear response (DFPT) or the finite displacement method, by adding

```castep_param
elastic_calc_deformation_pot : true
```

to the `.param` file. The derivatives are evaluated on the k-points of the *spectral* k-point set.

* **Linear response.** Once the response of the density to each strain has been calculated, CASTEP evaluates the first-order change in each band energy (from the Hellmann-Feynman theorem). Degenerate states are treated with degenerate perturbation theory.
* **Finite displacement.** With `elastic_method : finitedisplacement`, CASTEP first calculates the bands of the unstrained crystal at the spectral k-points. Then, for each of the strained structures already used for the elastic constants, it forms the matrix of the strained Hamiltonian, with the self-consistent potential of that structure, between these unstrained bands, and differentiates it with the same five-point formula as the stress. No further self-consistent calculations are needed. Degenerate states are treated in the same way as in linear response, from the eigenvalues of the derivative of the matrix within each degenerate set, so the two methods give the same quantities. The finite displacement method can be used for deformation potentials with functionality that linear response does not support, such as ultrasoft pseudopotentials, non-collinear spin and DFT+U (the Hubbard term of each strained structure is included, from its own self-consistent occupation matrix). See the [finite displacement tutorial](../../tutorials/Elastic_Constants/deformation_potentials_fd.md) for an example.

The k-points are chosen with any of the usual spectral k-point keywords in the `.cell` file, for example

```castep_cell
%block spectral_kpoint_list
0.000 0.000 0.000 0.5
0.375 0.000 0.375 0.5
%endblock spectral_kpoint_list
```

and the number of bands with `spectral_nbands` in the `.param` file. Only the k-points of interest (such as the band edges) need to be included. CASTEP unfolds the list to all the k-points related to it by symmetry, without using time-reversal symmetry, since the different members of a star respond differently to a given strain.

Things to note:

* Deformation potentials by finite displacement are not available with non-local exchange-correlation functionals (hybrid functionals and Hartree-Fock) or `deltascf_mode : 2`.
* Both methods can be run in parallel over k-points, G-vectors and bands.
* The derivatives are acoustic deformation potentials, not optical deformation potentials (see [above](#what-are-deformation-potentials)).
* The derivatives are for a homogeneous strain with the atoms moving with the strain (frozen-ion). Where the strain also produces internal relaxation of the atoms (for example under shear in the diamond structure) the relaxation contributes to the deformation potential, and this contribution is not included.
* With linear response, the same restrictions apply as for the elastic constants (see [Limitations](Cij_DFPT.md#limitations)).

## Output

A summary of the deformation potentials of the band edges is printed in the `.castep` file, and the derivatives of every band are written to `<seedname>.dbands_dstrain`, and also to the `dBand/dStrain` block of the [`.elastic`](../../file-formats/elastic.md) file.

### Summary in the .castep file

At the end of the calculation CASTEP prints a summary of the deformation potentials of the valence band maximum (VBM) and conduction band minimum (CBM), and of the band gap. For the [diamond tutorial](../../tutorials/Elastic_Constants/deformation_potentials.md) it is:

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
 VBM     1       0.00000   0.00000   0.00000       1     2-4     12.669375
 CBM     1       0.37500   0.00000   0.37500       6       5     16.833673

 Edge  Spin       xx       yy       zz       yz       zx       xy  dE/dlnV
 VBM     1   -17.375  -17.375  -17.375    0.000    0.000   -0.000  -17.375
 CBM     1   -27.614   -3.808  -27.614    0.000    0.000    0.000  -19.678

 Deformation potentials in eV per unit strain.
 dE/dlnV = (xx+yy+zz)/3 is the volume deformation potential.
 Equiv counts the symmetry-equivalent edge k-points, whose deformation
 potentials are rotations of those shown.

 Deformation potential of the gap, dEg/dlnV     :     -2.303756 eV
 Pressure coefficient of the gap, dEg/dP         :      0.005302 eV/GPa

 See diamond.dbands_dstrain for the derivatives of every band.
 ===============================================================================
```

* The first table gives, for each spin, the k-point of each band edge, the bands that make up the edge (a degenerate set is listed as a range), and its energy. **Equiv** is the number of symmetry-equivalent k-points with the same edge, such as the six conduction band valleys of diamond; only one of them is shown, and the deformation potentials of the others are rotations of it.
* The second table gives the derivatives of the band edge energies with respect to the six strain components, averaged over the degenerate set, and the volume deformation potential $\mathrm{d}E/\mathrm{d}\ln\Omega$. As explained [above](#what-are-deformation-potentials), these single-band values are not absolute.
* The deformation potential of the gap, $a_{\mathrm{gap}}$, and its pressure coefficient, $\mathrm{d}E_g/\mathrm{d}P$, are well defined. The pressure coefficient uses the compliances from the same calculation, as described in [Which quantity to use](#which-quantity-to-use); if the relaxed-ion elastic constants were not calculated, the frozen-ion constants are used and the output says so.
* The band edges are found **among the spectral k-points only**. If the true VBM or CBM lies elsewhere, the summary describes the edges of the k-points you gave, not those of the crystal. If there is no gap among the spectral k-points (for example in a metal), the summary says so and refers to the `.dbands_dstrain` file.
* If a degenerate band edge includes the highest band calculated, the summary flags it: increase `spectral_nbands`, as the degenerate set may be incomplete.

### The .dbands_dstrain file

The `.dbands_dstrain` file begins with a short header:

```text
dbands_dstrain file version : 0.01
Units = eV
Number of bands, k-points and spins
8   14   1
Fermi energy : 14.75385153784271
Apparent band gap of : 4.168954028256048
 Multiplicity of VBM 1
 Spin: 1 VBM at k-point 1 and band 4
 Multiplicity of CBM 6
 Spin: 1 CBM at k-point 3 and band 5
 ...
```

giving the number of bands, of k-points in the unfolded set and of spins, a reference energy (the Fermi energy for a metal, or the middle of the gap for an insulator), and the band gap and the positions of the valence band maximum (VBM) and conduction band minimum (CBM) within the k-points of the file. These are the band edges *among the spectral k-points*, which is why they are labelled "apparent".

Then, for each k-point and spin, there is a line giving the k-point index, the spin and the k-point in fractional coordinates, followed by a list of the band energies, and then a list of the derivatives of each band energy with respect to the six strain components $xx$, $yy$, $zz$, $yz$, $zx$, $xy$:

```text
           1           1   0.0000000000000000        0.0000000000000000        0.0000000000000000
       1    -8.695568795713333
       ...
       8     25.81506020793129
       1     -4.036218469639196        -4.036218474593309        -4.036218473240475        -.2923961698468700E-06  ...
       ...
```

The derivatives are in the energy unit of the calculation per unit strain. As for the elastic constants, the shear components are with respect to the *engineering* shear strains ($\varepsilon_4 = 2\varepsilon_{yz}$, ...).

!!! warning "Degenerate states"

    For a set of degenerate states, the derivatives are given for the states that diagonalise each strain perturbation separately, listed in increasing order of the derivative (that is, in order of energy for a small positive strain). A given band index within a degenerate set therefore does not refer to the same state for each strain component. Quantities that do not depend on the choice of states within the set, such as the volume deformation potential, should be calculated from the *average* over the degenerate set. See the [deformation potentials tutorial](../../tutorials/Elastic_Constants/deformation_potentials.md) for an example.
