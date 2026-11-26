# Equilibration
Initial conditions in an MD calculation may be a long way from the target conditions, meaning they don't appropriately sample the ensemble we are after. Equilibrating the system allows the system to reach the target conditions and only data gathered after this point should be used.

## How to detect if a system has equilibrated
### Temperature and Pressure
As temperature and pressure are the two main parameters we control in an MD simulation, the first thing to check when equilibrating a system is that the temperature and/or pressure have reached their target values and are stable. This is most easily done by plotting the temperature (and/or pressure) against simulation time.

### Root mean square fluctuations

### Energy drift

## Speeding up equilibration
### NVT -> NPT
### Geomopt
### Berendsen thermostat
