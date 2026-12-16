# Elastic Constants

## What are the elastic constants?

The elastic constants describe how a material responds to a small deformation: how stiff it is, and how a strain in one direction produces stresses in others. They determine the bulk, Young's and shear moduli, Poisson's ratios and the speeds of sound, and they are a useful test of the mechanical stability of a structure.

For small strains the stress is linear in the strain (Hooke's law),

$$ \sigma_{i} = \sum_{j} C_{ij}\varepsilon_{j}, $$

where $\sigma_i$ and $\varepsilon_j$ are the stress and strain tensors written in Voigt notation, $i,j = 1 \ldots 6$ for $xx, yy, zz, yz, zx, xy$. The shear strains in Voigt notation are *engineering* strains, $\varepsilon_4 = 2\varepsilon_{yz}$ and so on. $C_{ij}$ is the $6\times 6$ matrix of elastic constants, and its inverse, $S_{ij}$, is the compliance matrix.

Because the stress is the first derivative of the energy per unit volume with respect to strain, the elastic constants of an unstressed crystal are second derivatives of the energy,

$$ C_{ij} = \frac{1}{\Omega_0}\frac{\partial^2 E}{\partial\varepsilon_{i}\,\partial\varepsilon_{j}}, $$

where $\Omega_0$ is the volume of the unit cell. Symmetry reduces the number of independent constants from 21 (triclinic) to 3 for a cubic crystal and 5 for a hexagonal one.

### Relaxed-ion and frozen-ion constants

When a crystal is strained the atoms do not, in general, simply follow the homogeneous deformation of the cell. Unless their positions are fixed by symmetry, the strain produces forces on the atoms, which then relax to new positions. The *relaxed-ion* elastic constants include this relaxation and are the ones that should be compared with experiment. The *frozen-ion* (or clamped-ion) constants are for atoms that move with the homogeneous strain only. The difference between the two is given by the *internal strain* tensor (the force on each atom per unit strain) and the force constants at $\Gamma$ [@Wu2005].

### Elastic constants under stress

If the reference structure is under stress, the second derivatives of the energy (the *thermodynamic* elastic constants) no longer describe the linear relation between stress and strain. CASTEP reports the thermodynamic constants, and computes the derived properties (moduli, Poisson's ratios, speeds of sound) from the stress-strain coefficients of Wallace [@Wallace1972] when the reference stress is hydrostatic, for example in a crystal optimised under an external pressure. All of these agree when the reference stress is zero. For a structure under a non-hydrostatic stress the elastic constants are not well defined in the usual sense, so it is important to start from a well converged geometry optimisation.

## Methods of calculating elastic constants with CASTEP

### The elastic constants task (recommended)

The main way to calculate elastic constants with CASTEP (version 25.1 and later) is the elastic constants task:

```castep_param
task : elastic
```

This calculates the elastic constants of the structure in the `.cell` file in a single run, without the user having to set up strained structures. By default it uses density functional perturbation theory (DFPT, linear response) to obtain the response to each strain, and it also calculates the internal strain, the $\Gamma$-point phonons needed for the relaxed-ion constants and, for crystals without a centre of inversion, the piezoelectric constants. A finite-displacement (finite strain) method is also available within the same task, for functionality that the linear response method does not support. The results are written to the `.castep` file and to the [`.elastic`](../../file-formats/elastic.md) file.

The same calculation can also give the derivatives of the band energies with respect to strain, from which deformation potentials can be calculated.

See [Elastic constants task](Cij_DFPT.md) and [Deformation potentials](deformation_potentials.md) for details, and the [tutorials](../../tutorials/Elastic_Constants/diamond.md) for worked examples.

### Alternative methods

Before the elastic constants task was available, elastic constants were calculated by applying a set of strains, relaxing the atoms in each strained structure with a fixed-cell geometry optimisation, and fitting the elastic constants to the resulting stresses. This approach needs many separate CASTEP runs, but it can still be useful, for example with older versions of CASTEP or to check results.

* **Python scripts.** Scripts to generate the strained structures and fit the elastic constants are distributed with CASTEP. See [Python scripts](Python_scripts.md) and the [tutorial](../../tutorials/Tools/elastic_constants.md).
* **Materials Studio.** The Materials Studio interface to CASTEP has a built-in elastic constants task that works in the same way as the Python scripts, with the process automated by Materials Studio.
