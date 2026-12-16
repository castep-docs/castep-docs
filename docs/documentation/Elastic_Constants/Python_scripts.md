# Python Scripts for Elastic Constants

!!! note

    The recommended way to calculate elastic constants is the [elastic constants task](Cij_DFPT.md) (`task : elastic`, CASTEP 25.1 and later), which does the whole calculation in a single CASTEP run. The scripts described here are an alternative, for example for older versions of CASTEP or as an independent check.

Andrew Walker (building on work by Dan Wilson) wrote a set of Python scripts for calculating elastic constants with CASTEP. They are available from <https://github.com/andreww/elastic-constants>, and are also distributed with the CASTEP source code in the `Utilities/elastic_constants` directory.

The scripts calculate the elastic constants from the stresses in a set of strained structures, with the atoms relaxed in each one. The tool comes in two parts:

* `generate_strain.py` takes the results of a variable-cell geometry optimisation and creates a set of `.cell` files, strained according to a pattern suited to the symmetry of the crystal.
* `elastics.py` reads the results of the CASTEP calculations on these structures and fits the elastic constants to the stresses. It also gives the compliance matrix, Young's moduli, Poisson's ratios and the bulk and shear moduli.

Usage information for each script is given by the `--help` option.

To calculate the elastic constants:

1. Run a variable-cell geometry optimisation, including `calculate_stress : true`.
2. Run `generate_strain.py <seedname>` to create the strained `.cell` files. These have `fix_all_cell : true` set, so that CASTEP relaxes only the atomic positions.
3. Run CASTEP on each of the strained structures. Note that the strains can lower the symmetry of the crystal, which increases the number of k-points.
4. Run `elastics.py <seedname>` to calculate the elastic constants.

A [tutorial](../../tutorials/Tools/elastic_constants.md) shows these steps for rutile TiO~2~.
