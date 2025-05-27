# Implementing Band Parallelism

## Overview

Band parallelism is a mode of parallelism within CASTEP that allows parallelism over the electron states, the bands. This is done by distributing the bands in a system among the parallel processes taking part in the calculation.

This page is intended as documentation to aid a develper implementing new code with band parallelism, or implementing band parallelism in existing code.

This is not intended as user documentation of the band parallelism mode, which will be provided elsewhere.

There is a mild assumption that the reader is somewhat familiar with the CASTEP codebase prior to reading this page.

## How to activate band parallelism mode

The activation of the band parallelism mode is not done by default like k-point and g-vector parallelism, but can be done in two ways by using:

1. `data_distribution` keyword. This can be set in the param file to `band` which will force the calculation to only use band parallelism.

    ```
    data_distribution  :  band
    ```

2. Developer code. The `PARALLEL` section can be added to the `devel_code` block in the `.param` file. This can be used to directly specify the desired parallel distribution, this is done as follows:

    ```
    %block devel_code
    PARALLEL:bands=2;kpoint=2;gvector=1:ENDPARALLEL
    %endblock devel_code
    ```

    Care has to be taken with this method as if the calculation later redistributes the parallelism this specification may be ignored. This may also be ignored if done as a continuation which, as of May 2025, is an outstanding bug.

## Band Distribution

Consider a system with N bands, in band serial, the bands are ordered in the `wavefunction` type from the lowest energy first to the highest energy last. The band with index 1 has the lowest eigenvalue, the band with index N has the highest eigenvalue. The indices of the bands in band serial mode are the "global band indices". The global band indices remain the same in band parallel, with each process in the band group having a local subset of the global bands.

When in band parallel, the bands are distributed and each band has a local index. Bands are currently distributed in a round-robin fashion. This means the when there are M processes per band group, the first process in the band group will have bands with the global index of 1, M+1, 2M+1, etc which will have "local band indices" of 1, 2, 3, etc. The second process will have bands with global index of 2, M+2, 2M+2, etc.

The choice of round-robin means that the bands around the Fermi level, which take longer to converge, are more evenly distributed among the parallel processes. However, were there a reason to change this choice of distribution in the future, a developer can future proof their code by using the functions `wave_local_to_global` and `wave_global_to_local` to which takes a wavefunction or slice and the local or global band index, and returns corresponding global or local index.

### Padding with extra bands

One current quirk of the band parallelism implementation is that each process in the band group has to have the exact same number of bands. This means that if the number of bands in the system is not divisible by the number processes per band group, extra bands are added to the system to make the total number of bands in the system divisible by the number of processes in each band group.

### Wavefunction type

The wavefuntion type is straight forward in that the wavefunction type is ALWAYS distributed in band parallel, in much the same way as it is always distributed over k-points.

When allocating a wavefunction type the number of bands in the wavefunctions must be passed into ... . When running in band parallel mode the number of local bands on each process is the total number of global bands divided by the number of process in the band group.

### Wave slice type

The wavefunction slice type is slighty more involved.

The difference in allocate

## Operations requiring band-band Communications

There will be the usual reduction of properties which are summed over bands such as energies, densities, etc, which should be fairly obvious to implement.

Beyond these straightforward operatirons, there are a few operations which require band-band communication.

1. Outer products between two slices. Outer products are computed using `wave_dot_all` or `wave_dot_all_lower`, currently only `wave_dot_all` works in band parallel.
   In band serial, the overlap matrix is returned as a 2D array of MxN elements for a pair of slices with M and N bands in total.
   In band parallel, to perform an outer product between two slices both slices must be distributed, 

2. Rotation / transformation.

3. Orthogonalisation -  .

!!!note

    When performing orthognonalisation in an iterative loop, it is paramount that the processes in the same band group do the exact same number of iterations and calls to the orthogonalisation routines. This may seem obvious, however, due to the use of asyncronous communications in the rotation/transformation stage, this can be difficult to debug when not done correctly.

### Slices with a single band

In several places throughout the code, instances of the removed band type have been replaced by slices with a single band. This can cause issues when attempting to enable band parallelism for that section of code. If the slice is used in any operations which require band-band communications, see above, it should be allocated with `num_in_bnd_group` bands and with the `distributed` flag set to true. This should allow this slice to be used in band parallel manner, e.g. in a orthogonalisation routine.

Provided the slice is not used for any operations which requres band-band communications, a slice can be allocated of with 1 band and used without issue.

## Reproducability

## General rules of thumb / tips

Here are some general principles to consider when developing band-parallel code that are likely applicable at other times.

- Operations which manipulate `wave%coeffs` should, in general, be contained to the wave module or at the very least a Fundamental module.
- If you find yourself writing communications passing coefficients of different bands around, espicially outside of `wave.f90`, it is likely that you should be making a call to exisiting wave routines that handle this for you e.g. `wave_rotate`.
- Most operations for manipulating wavefunction types in `wave.f90` have been coded for band parallel, however there are a few which are not.
- The calculation of the ground state is fully band-parallel, there are many examples of exisiting band parallel code in these parts of the calculation that can be used as templates for new code.

## GPU specific tips

- Don't make explicit BLAS calls to `zgemm`, `dgemm` etc, use the `algor` module.
