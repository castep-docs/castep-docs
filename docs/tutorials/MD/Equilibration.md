# Equilibration
Initial conditions in an MD calculation may be a long way from the target conditions, meaning they don't appropriately sample the ensemble we are after. Equilibrating the system allows the system to reach the target conditions and only data gathered after this point should be used.

## How to detect if a system has equilibrated
### Temperature and Pressure
As temperature and pressure are the two main parameters we control in an MD simulation, the first thing to check when equilibrating a system is that the temperature and/or pressure have reached their target values and are stable. This is most easily done by plotting the temperature (and/or pressure) against simulation time. 

As seen in Figure 1, the initial state of a system can be a long way from equilibrium, resulting in a simulation that does not model the expected system. If we calculated properties based on this MD trajectory expecting them to match properties of the system at 10 K (the requested temperature), we would be a long way off!

![Figure_1. ](../../img/MD/md_temp_equ.png)
<figure figure_1>
	<figcaption>Figure 1. Temperature throughout an NVT MD simulation with a target temperature of 20 K. The temperature of the simulation initially explodes to over 6000 K, before approaching 20 K.</figcaption>
</figure>

When equilibrating the pressure of an MD simulation, typically we equilibrate the temperature first in an NVT ensemble, and then equilibrate pressure in an NPT ensemble. This often saves time as each step of the simulation is only trying to equilibrate one thing. The first 800 steps of figure 2 are done in the NVT ensemble, where the temperature is equilibrated. The pressure of the system drops from about 10 GPa to -1 GPa as the temperature of the system decreases. When the system switches to NPT to equilibrate pressure, the average pressure reaches the target 5 GPa very quickly, however the fluctuations in pressure are still very large. By ~3600 MD steps, the pressure fluctuations have reduced to within $\pm$3 GPa.

![Figure_2. ](../../img/MD/md_pressure_equ.png)
<figure figure_2>
	<figcaption>Figure 2. Pressure throughout an NPT MD simulation with a target pressure of 5 GPa. The initial 800 MD steps are done in the NVT ensemble to equilibrate the temperature (as done in figure 1). After this, the ensemble switches to NPT to equilibrate the pressure. The raw pressure data is shown in light blue, and a rolling average over 20 fs is shown in dark blue.</figcaption>
</figure>

### Root mean square fluctuations
Whilst ensuring the temperature and pressure of the system are correct is a necessary condition for equilibration, it is not always sufficient. If the initial positions of the atoms are a long way from their equilibrium position, the system may reach an equilibrated *temperature* while not being an equilibrium structure. Computing the root-mean-square fluctuation in the positions of the atoms shows when the atoms reach their equilibrium.

$$
\text{RMSF}_i = \sqrt{\langle(\vec x_i-\langle\vec x_i\rangle)\rangle}
$$
![Figure_3. ](../../img/MD/md_rmsf_equ.png)
<figure figure_3>
	<figcaption>Figure 3. Root-mean-square fluctuations of an atom during temperature equilibration. Initially, the deviation from the equilibrium position is quite large, but after ~500 steps the RMSF stabilises.</figcaption>
</figure>

The specific value of RMSF depends on the system and the temperature of the simulation - higher temperatures will generally have larger fluctuations, so checking that the RMSF has stabilised is more important than it reaching a set value.

!!! note
	For systems of fluids where atoms don't have an equilibrium position, checking the RMSF to determine equilibrium is counterproductive. Here, ensuring the atomic motion is decorrelated from the initial conditions is more important for useful production data.

### Energy drift
Another important property to check is that of conserved energy drift. For an ideal integrator where time reversal symmetry is fully preserved, the conserved energy for any ensemble would not drift. Numerical integrators do *not* perfectly preserve time reversal symmetry, and thus there can be a small amount of drift in the conserved energy. Ensuring that this drift is sufficiently small is key for a stable MD simulation. 10 meV/atom/ps is a sensible upper limit for energy drift, although the smaller the better. To reduce energy drift, reduce the timestep of the simulation. Figure 4 shows two simulations done on an identical system; one with a timestep of 1 fs and one with a timestep of 10 fs. Both are numerically stable, but the shorter timestep shows much less drift in the conserved energy.

![Figure_4. ](../../img/MD/md_energy_equ.png)
<figure figure_4>
	<figcaption>Figure 4. Drift in conserved energy for a system with a timestep of 1 fs (dark blue) and 10 fs (light blue). Both equilibrate to within 5 meV/ps/atom of energy drift, but the simulation with dt=1 fs is more stable.</figcaption>
</figure>

## Speeding up equilibration
### Berendsen thermostat
Within CASTEP there is a thermostat specifically designed for quickly equilibrating a systems temperature: the Berendsen thermostat. The Berendsen thermostat should not be used for "production" calculations, as it does not sample the ensemble correctly; but it can be used just at the beginning of a calculation to equilibrate before switching to either a Langevin or Nose-Hoover chain thermosat.

In the `.param` file:
```
md_thermostat : langevin
md_eqm_method : berendsen
md_eqm_t      : 1 ps
``` 
uses the Berendsen thermostat for 1 picosecond of simulation time, before switching to a Langevin thermostat. Similarly to how the ion relaxation time can be controlled with `md_ion_t` and cell relaxation time with `md_cell_t`, `md_eqm_ion_t` and `md_eqm_cell_t` control this independently within the equilibration phase.

### Geomopt
Another way to minimise the time spent equilibrating a system is to ensure the starting structure is the ground state structure. Running a geometry optimisation *before* running an MD simulation ensures that there isn't too much excess potential energy from a non-optimal structure.
