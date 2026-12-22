// safety_interlock.pm -- PRISM 4.0 DTMC specification for cellular safety interlock
dtmc

const double p_det   = 0.85;   // Fault detection probability at fault step
const double p_kill  = 0.2063; // 1 - 2^(-1/3) per-step kill rate (tau_kill = 3 steps = 1.5 h)
const double p_burst_low  = 0.00831; // Per-step spontaneous burst false-latch rate (Kz=0.30 -> 86.5% over 240 steps)
const double p_burst_hard = 0.000042; // Per-step spontaneous burst false-latch rate (Kz=0.50 -> 1.0% over 240 steps)
const double p_escZ  = 1.0e-4; // Replication-linked kill-switch escape hazard per step
const int H_STEPS    = 80;     // 40 h clinical monitoring horizon (0.5 h/step)

module bacterial_cell
    // z: 0=armed, 1=latched_shutdown; alive: 0=dead, 1=viable; escZ: 0=intact, 1=escaped
    z     : [0..1] init 0;
    alive : [0..1] init 1;
    escZ  : [0..1] init 0;
    fault : [0..1] init 0;
    tstep : [0..H_STEPS] init 0;

    // Pre-fault therapy phase (tstep < 40) with spontaneous burst false-latching + escape risk
    [] tstep < 40 & z=0 & alive=1 ->
        (1 - p_burst_low - p_escZ) : (tstep'=tstep+1) +
        p_burst_low                : (z'=1) & (tstep'=tstep+1) +
        p_escZ                     : (escZ'=1) & (tstep'=tstep+1);

    // Fault arrival at tstep = 40 (S=1 asserted)
    [] tstep = 40 & fault=0 ->
        p_det     : (fault'=1) & (z'=1) & (tstep'=tstep+1) +
        (1-p_det) : (fault'=1) & (tstep'=tstep+1);

    // Post-fault phase (tstep > 40): killed with p_kill if z=1 & escZ=0; unkilled if missed or escaped
    [] tstep > 40 & tstep < H_STEPS & fault=1 & z=1 & alive=1 & escZ=0 ->
        p_kill     : (alive'=0) & (tstep'=tstep+1) +
        (1-p_kill) : (tstep'=tstep+1);

    [] tstep > 40 & tstep < H_STEPS & (z=0 | escZ=1 | alive=0) ->
        1.0 : (tstep'=tstep+1);

    [] tstep = H_STEPS -> 1.0 : true;
endmodule

label "false_latched" = (fault=0 & z=1);
label "postfault_leak" = (fault=1 & alive=1);
