# Deformation Potentials of Diamond

This tutorial calculates how the band gap of diamond changes with strain, from the strain derivatives of the band energies given by the [elastic constants task](../../documentation/Elastic_Constants/Cij_DFPT.md). It follows on from the [diamond elastic constants tutorial](diamond.md), and uses the optimised structure from that tutorial. The background is described in [Deformation potentials](../../documentation/Elastic_Constants/deformation_potentials.md).

The derivatives calculated here are *acoustic* deformation potentials, for a homogeneous strain of the crystal. They are **not** *optical* deformation potentials (the change in the band energies when the two carbon atoms are displaced against each other, as in the zone-centre optical phonon), which the elastic constants task does not calculate.

Diamond has an indirect band gap. The valence band maximum (VBM) is at $\Gamma$, where it is triply degenerate, and the conduction band minimum (CBM) is on the line from $\Gamma$ to X, about three quarters of the way to X. There are six equivalent conduction band minima (valleys), along $\pm x$, $\pm y$ and $\pm z$.

## Input files

The band energy derivatives are calculated on the spectral k-points, so we list the k-points of the band edges in the `.cell` file. Copy `diamond.cell` from the previous tutorial and add a `spectral_kpoint_list` block:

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

%block spectral_kpoint_list
0.000  0.000  0.000  0.5    ! Gamma: valence band maximum
0.375  0.000  0.375  0.5    ! near the conduction band minimum
%endblock spectral_kpoint_list
```

In fractional coordinates of the primitive reciprocal lattice, X is at $(\tfrac{1}{2}, 0, \tfrac{1}{2})$, so the second point is three quarters of the way from $\Gamma$ to X.

The `.param` file is the same as before, with two more lines: one to turn on the calculation of the band energy derivatives, and one to set the number of bands to calculate them for (diamond has four occupied bands, so this includes the four lowest conduction bands):

```castep_param {title="diamond.param"}
task                         : elastic
xc_functional                : PBE
cut_off_energy               : 900 eV
fix_occupancy                : true
finite_basis_corr            : automatic
elastic_calc_deformation_pot : true
spectral_nbands              : 8
```

Run CASTEP:

```sh
castep.serial diamond
```

After the elastic constants (which are the same as in the previous tutorial), CASTEP calculates the band energies and their derivatives on the spectral k-points, and writes them to `diamond.dbands_dstrain`. It also prints a [summary](../../documentation/Elastic_Constants/deformation_potentials.md#summary-in-the-castep-file) of the deformation potentials of the band edges and the gap at the end of `diamond.castep`, which gives the gap deformation potential and pressure coefficient calculated by hand below. The rest of this tutorial explains where these numbers come from, using the `.dbands_dstrain` file.

## The output file

The file begins with a header:

```text
dbands_dstrain file version : 0.01
Units = eV
Number of bands, k-points and spins
8   7   1
Fermi energy : 14.75152354653969
Apparent band gap of : 4.164298089876254
 Multiplicity of VBM 1
 Spin: 1 VBM at k-point 1 and band 4
 Multiplicity of CBM 6
 Spin: 1 CBM at k-point 2 and band 5
 Spin: 1 CBM at k-point 3 and band 5
 Spin: 1 CBM at k-point 4 and band 5
 Spin: 1 CBM at k-point 5 and band 5
 Spin: 1 CBM at k-point 6 and band 5
```

There are 7 k-points rather than the 2 we gave: CASTEP has added all the k-points related to our list by symmetry, so that the file contains $\Gamma$ and all six conduction band valleys. The band gap between these k-points is 4.16 eV; PBE underestimates the experimental gap of 5.5 eV, as usual for a semi-local functional.

Then, for each k-point, come the band energies and their derivatives with respect to the six strain components $xx$, $yy$, $zz$, $yz$, $zx$, $xy$. For $\Gamma$ (abbreviated):

```text
           1           1   0.0000000000000000        0.0000000000000000        0.0000000000000000
       1    -8.695...
       2     12.669...
       3     12.669...
       4     12.669...
       5     18.264...
       ...
       1     -4.036   -4.036   -4.036   0.000   0.000   0.000
       2    -27.368  -27.368  -27.368  -0.074  -0.074  -0.074
       3    -12.378  -12.378  -12.378   0.000   0.000   0.000
       4    -12.378  -12.378  -12.378   0.074   0.074   0.074
       5    -24.340  -24.340  -24.340 -15.076 -15.076 -15.076
       6    -24.340  -24.340  -24.340   0.000   0.000   0.000
       7    -11.872  -11.872  -11.872  15.076  15.076  15.076
       ...
```

and for the second k-point, one of the conduction band valleys:

```text
           2           1  0.37500000000000000        0.0000000000000000       0.37500000000000000
       ...
       5    -27.614   -3.808  -27.614   0.000   0.000   0.000
       ...
```

The values are in eV per unit strain.

### Degenerate states

Bands 2, 3 and 4 at $\Gamma$ (the valence band maximum) are degenerate. A strain $\varepsilon_{xx}$ lowers the symmetry and splits them into one state that moves at $-27.4$ eV per unit strain and two that move at $-12.4$ eV per unit strain. For each strain component, CASTEP lists the split states in increasing order of the derivative, so band 2 is *not* the same state in each column. It does not make sense to add up the derivatives of band 2 alone; quantities such as the volume deformation potential should use the average over the three degenerate bands. The same applies to bands 5 to 7.

### The conduction band valley

The second k-point is $(0.375, 0, 0.375)$ in fractional coordinates, which in Cartesian coordinates is along $y$. The derivatives of the CBM (band 5) are $-27.61$ eV for strains along $x$ and $z$, perpendicular to the valley, and $-3.81$ eV for a strain along $y$, parallel to it. This is the form $\Xi_{ij} = \Xi_d\,\delta_{ij} + \Xi_u\,\hat{k}_i\hat{k}_j$ expected for a valley along $\hat{\mathbf{k}} = \hat{\mathbf{y}}$, with $\Xi_u = -3.81 - (-27.61) = 23.8$ eV. A uniaxial strain along $y$ moves this valley (and the one along $-y$) up relative to the other four valleys, at $23.8$ eV per unit strain.

## The band gap deformation potential

The volume deformation potential of a band edge is one third of the sum of the derivatives with respect to $\varepsilon_{xx}$, $\varepsilon_{yy}$ and $\varepsilon_{zz}$:

* VBM (average of bands 2 to 4 at $\Gamma$): $a_v = \tfrac{1}{3}\,(-17.375 \times 3) = -17.38$ eV
* CBM (band 5 at the second k-point): $a_c = \tfrac{1}{3}\,(-27.614 - 3.808 - 27.614) = -19.68$ eV

These individual values are not absolute deformation potentials, because band energies in a periodic calculation are measured from the average electrostatic potential, which itself changes with strain. Their difference, the volume deformation potential of the indirect gap, is well defined:

$$ a_{\mathrm{gap}} = \frac{\partial E_g}{\partial \ln \Omega} = a_c - a_v = -2.30 \textrm{ eV}. $$

Combined with the bulk modulus from the same calculation, $B = 434.5$ GPa, this gives the pressure coefficient of the gap,

$$ \frac{\mathrm{d}E_g}{\mathrm{d}P} = -\frac{a_{\mathrm{gap}}}{B} = +5.3 \textrm{ meV/GPa}, $$

so the indirect gap of diamond opens slowly under pressure.

In the same way, the direct gap at $\Gamma$, between the average of bands 2 to 4 and the average of bands 5 to 7, has a volume deformation potential of $-20.18 - (-17.38) = -2.81$ eV.

### A script to read the file

For larger calculations it is easier to read the file with a script. The following Python script reads `diamond.dbands_dstrain` and calculates the volume deformation potential of the gap:

```python
import numpy as np

def read_dbands_dstrain(filename):
    """Return the k-points, band energies and band energy derivatives
    from a CASTEP .dbands_dstrain file."""
    with open(filename) as f:
        lines = f.readlines()
    nbands, nkpts, nspins = (int(x) for x in lines[3].split())
    # Skip the header, which ends at the last 'Spin:' line
    i = max(n for n, line in enumerate(lines) if line.strip().startswith('Spin:')) + 1
    kpts = np.zeros((nkpts, 3))
    energy = np.zeros((nspins, nkpts, nbands))
    deriv = np.zeros((nspins, nkpts, nbands, 6))
    for _ in range(nspins * nkpts):
        words = lines[i].split()
        k, s = int(words[0]) - 1, int(words[1]) - 1
        kpts[k] = [float(x) for x in words[2:5]]
        for b in range(nbands):
            energy[s, k, b] = float(lines[i + 1 + b].split()[1])
            deriv[s, k, b] = [float(x) for x in lines[i + 1 + nbands + b].split()[1:7]]
        i += 1 + 2 * nbands
    return kpts, energy, deriv

kpts, energy, deriv = read_dbands_dstrain('diamond.dbands_dstrain')

# Valence band maximum: bands 2-4 (triply degenerate) at k-point 1 (Gamma).
# Average the derivatives over the degenerate set.
vbm = deriv[0, 0, 1:4, :].mean(axis=0)
# Conduction band minimum: band 5 at k-point 2.
cbm = deriv[0, 1, 4, :]

a_v = vbm[0:3].sum() / 3
a_c = cbm[0:3].sum() / 3
print('VBM derivatives (eV):', np.round(vbm, 3))
print('CBM derivatives (eV):', np.round(cbm, 3))
print('Volume deformation potential of the gap: %.3f eV' % (a_c - a_v))
```

which prints

```text
VBM derivatives (eV): [-17.375 -17.375 -17.375  -0.     -0.     -0.   ]
CBM derivatives (eV): [-27.614  -3.808 -27.614  -0.      0.      0.   ]
Volume deformation potential of the gap: -2.304 eV
```

## Things to note

* The derivatives are for the atoms moving with the strain (frozen-ion). For the strains used here ($xx$, $yy$ and $zz$) the atoms in diamond do not relax, so this makes no difference; under shear strains, the relaxation of the atoms described in the [elastic constants tutorial](diamond.md) would add to the deformation potentials.
* The shear components (the last three columns) are with respect to engineering shear strains, $\varepsilon_4 = 2\varepsilon_{yz}$ and so on.
* The CBM of diamond is not exactly at $(0.375, 0, 0.375)$. To find it accurately, calculate the band structure along $\Gamma$-X first, and use the k-point of the minimum.

## Things to try

* Check the gap deformation potential by finite differences: calculate the band structure at $\Gamma$ and the CBM for cells with the lattice vectors scaled by $1 \pm 0.005$, and compare the change in the gap with $a_{\mathrm{gap}}\,\Delta\ln\Omega$.
* Converge the results with respect to `fine_grid_scale`, the size of the grid used for the density and the exchange-correlation potential (by default it is the same as `grid_scale`, which is 2). With a GGA functional such as PBE the exchange-correlation energy is sensitive to how well the density is represented, and the deformation potentials can change noticeably as `fine_grid_scale` is increased (try 2, 3 and 4) even when the energy itself appears converged.
* Calculate the splitting of the valence band maximum under a uniaxial strain $\varepsilon_{xx}$, from the derivatives of bands 2 to 4.
* Repeat the calculation for silicon, which has the same structure, and compare with diamond.
