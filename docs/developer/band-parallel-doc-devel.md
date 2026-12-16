# Implementing Band Parallelism

## Overview

Band parallelism is a mode of parallelism within CASTEP that distributes the electronic states (the bands) among the processes taking part in a calculation. It can be combined with the k-point and G-vector distributions.

This page is intended to help a developer write new code that works in band-parallel mode, or add band parallelism to existing code. It is not user documentation of the band-parallel mode.

It assumes some familiarity with the CASTEP codebase, in particular the `wave` module.

## How to activate band parallelism

Band parallelism is not chosen automatically in the way k-point and G-vector parallelism are. It can be requested in two ways.

1. The `data_distribution` keyword in the `.param` file:

    ```castep_param
    data_distribution : band
    ```

    `BAND` uses band parallelism only: the k-point and G-vector groups have one process each and the band group has as many processes as possible (up to the number of bands). `MIXED` combines k-point and G-vector parallelism, and also band parallelism if a band-group size has been requested with the devel code below. `KPOINT` and `GVECTOR` never use band parallelism, and `DEFAULT` only uses it when a band-group size has been requested and the code falls back to a mixed distribution.

2. The `PARALLEL` devel code, which requests the size of each group directly:

    ```castep_param
    %block devel_code
    PARALLEL: bands=2 kpoint=2 gvector=1 :ENDPARALLEL
    %endblock devel_code
    ```

    The keys `bands`, `kpoints` and `gvectors` (singular forms are accepted too) are case insensitive. Separate them with spaces: other separators are accepted by the parser, but a separator directly after a number is not read reliably by all compilers. The product of the group sizes may not exceed the number of processes; any k-point or G-vector size that is left out is chosen to use the remaining processes.

    Care is needed with this method: some later stages of a calculation choose their own distribution and ignore the request, for example the spectral and Wannier tasks (which read the separate `SPEC_PARA` block) and parts of the DFPT code. On a continuation run the devel code is read back from the checkpoint file, so a `PARALLEL` block in the new `.param` file is not used. At the time of writing this is an outstanding bug.

## Band distribution

Consider a system with N bands. In band-serial mode the bands are stored in the `wavefunction` type from the lowest eigenvalue first (band 1) to the highest last (band N). These are the *global band indices*. They are the same in band-parallel mode, where each process in a band group holds a subset of them, numbered by *local band indices*.

Bands are distributed round-robin. With M processes in a band group, the first process holds global bands 1, M+1, 2M+1, ... as local bands 1, 2, 3, ...; the second holds global bands 2, M+2, 2M+2, ...; and so on. Round-robin means that the bands near the Fermi level, which take longest to converge, are spread evenly over the processes.

Do not rely on this pattern in new code. Use the generic functions `wave_local_to_global` and `wave_global_to_local`, which take a wavefunction or a slice and a band index and return the corresponding global or local index (`wave_global_to_local` returns -1 if the band is not held on this process). `wave_global_to_node` gives the process in the band group that holds a given global band.

### Padding with extra bands

Each process in a band group normally holds the same number of bands. If the number of bands is not divisible by the size of the band group, the total number of bands is rounded up to the next multiple when the parallel distribution is set up. If no `metals_method` was requested, the calculation is switched to EDFT with a single occupancy cycle so that the extra bands are handled correctly. The band count, and so the results, can therefore differ slightly from a band-serial run.

The `UNEVEN_BANDS` devel code turns this rounding off, and the distribution routines support uneven band counts. This is not yet supported throughout the code.

### Wavefunction type

The `wavefunction` type is *always* distributed over bands in band-parallel mode, in the same way that it is always distributed over k-points.

When allocating a wavefunction, pass the *global* number of bands. After allocation, the number of bands held locally for each k-point and spin is in `wvfn%nbands(nk,ns)`, the largest local count in `wvfn%nbands_max`, and the global count in `wvfn%total_nbands`.

### Wave slice type

A slice (`wave_slice`) is not distributed over bands unless you ask for it. `wave_allocate_slice` has an optional logical argument `distributed`. When it is true and band parallelism is active, the slice's bands are distributed in the same round-robin pattern as a wavefunction. Pass the *global* number of bands in the slice in both cases.

Whether a slice should be distributed depends on how it is used. A slice that holds a subset of the bands of a distributed wavefunction, and takes part in any of the band-band operations below, should be distributed. A work slice that only ever holds local data does not need to be.

## Operations requiring band-band communication

Quantities summed over bands, such as energies and densities, need a reduction over the band group (`comms_reduce_bnd`). These are straightforward to add.

Beyond these, some operations need data from bands held on other processes. The `wave` module routines for them already handle band parallelism, and should be used rather than new communication code.

1. **Overlaps (outer products) between two sets of bands.** `wave_dot_all` works in band-parallel mode. The result has one row for each *local* band of the first argument and one column for each *global* band of the second argument, so each process holds a block of rows of the full overlap matrix. Distributing the second argument and not the first is not supported and aborts.

    `wave_dot_lower` (lower triangle only) does not do any band communication for whole wavefunctions, and should not be used in band-parallel code without checking it.

2. **Rotations and transformations.** `wave_rotate` calls `wave_transform` in band-parallel mode. This passes blocks of coefficients around the band group with asynchronous, double-buffered sends and receives, overlapping the communication with the matrix products for the blocks already received. `wave_rotate_wv_ks_wv_ks` is not implemented for band parallelism and aborts.

3. **Orthonormalisation.** The overlap matrix is built with band-group reductions and factorised on every process. The result from the band-group master is then broadcast, so that every process applies the same transformation.

!!! note

    All of these are collective over the band group: every process in a band group must make the same calls, the same number of times. This matters in iterative loops. If the processes in a band group could do a different number of iterations (for example because each tests convergence on its own bands), reduce the convergence test over the band group first. Because the rotations use asynchronous communication, mismatched calls show up as hangs or wrong results well after the cause, and are hard to debug.

### Slices with a single band

The old single-band type was removed, and in several places the code that used it now uses slices with a single band. This causes problems when band parallelism is added to that code. If such a slice takes part in any of the band-band operations above, allocate it with `num_in_bnd_group` bands and with `distributed` set to true, so that each process holds one band. It can then be used in, for example, an orthonormalisation.

A slice that is not used for any band-band operation can be allocated with one band and used without problems.

## Reproducibility

Results in band-parallel mode agree with band-serial results to within the convergence tolerances, but not bit for bit, and they can change with the number of processes in the band group. The main reasons are:

- Reductions over the band group are MPI all-reduce operations, whose summation order depends on the MPI library and the number of processes.
- Padding the number of bands (see above) changes the calculation slightly.
- Small dense-matrix operations, such as the subspace diagonalisation and the factorisation in orthonormalisation, are done on every process and the band-group master's result is then broadcast. This keeps the processes consistent with each other, which is essential (see the note above), but it does not make the result independent of the process layout.
- Some band-serial steps are skipped in band-parallel mode, for example reordering the eigenvalues and some optimisation of the empty bands.

When testing new band-parallel code, compare against a band-serial run with the same (padded) number of bands, and check more than one band-group size.

## Features not available in band parallel

The calculation of the ground state is fully band parallel. At the time of writing, the following abort in band-parallel mode:

- the excited-state scissors operator;
- `wave_diagonalise_slice` with an overlap matrix (the generalised eigenproblem);
- `wave_rotate_wv_ks_wv_ks`;
- the `castep2wannier90` tool.

## General rules of thumb

- Operations that manipulate `wave%coeffs` directly should, as a rule, be kept in the `wave` module, or at least in a Fundamental module.
- If you find yourself writing communication that passes the coefficients of different bands between processes, especially outside `wave.f90`, there is probably an existing `wave` routine that does it for you, such as `wave_rotate`.
- Most `wave` routines that manipulate wavefunctions support band parallelism, but not all of them. Check before using one in new band-parallel code.
- The ground-state code is fully band parallel and has many examples that can be used as templates for new code.
- Test with a number of bands that is not a multiple of the band-group size, so that the padding is exercised.

## GPU-specific tips

- Do not call BLAS routines such as `zgemm` or `dgemm` directly. Use the `algor` wrappers (for example `algor_matmul`), which use the GPU when it is enabled for that operation and the CPU library otherwise.
