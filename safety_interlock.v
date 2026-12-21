// safety_interlock.v
// Two-part Verilog specification for the three-layer bacterial safety interlock:
//   1. safety_interlock_comb: STRICTLY COMBINATIONAL Cello-compatible module
//      (Nielsen et al. [19] / Cello 2.0 synthesize combinational gates only—no
//      clocked registers or feedback latches). Stateful latch Z_state and timer
//      D_in are supplied externally by bistable/C1-FFL biological modules.
//   2. safety_interlock_rtl: Behavioral sequential RTL module capturing the
//      synchronous latch Z and dwell counter for digital verification/testbenches.

module safety_interlock_comb #(
    parameter AUTONOMOUS_MODE = 0, // 0 = clinician-gated (Req 2), 1 = relaxed OR-bypass
    parameter USE_DEBOUNCE    = 0  // 0 = no persistence timer, 1 = conjunctive D_in gate
)(
    input  wire H,
    input  wire Q,
    input  wire T,
    input  wire D_in,     // output of external C1-FFL persistence filter (tie 0 if unused)
    input  wire S,        // fault-high emergency stop (safe = 0)
    input  wire M,        // permissive-high survival cue (safe = 1)
    input  wire A,        // permissive-high containment state (1 = permissive)
    input  wire Z_state,  // latched state fed back from external bistable toggle/excision module
    output wire Z_trig,   // combinational shutdown trigger: S | ~M
    output wire R,        // shutdown-dominant transcriptional payload release
    output wire Sustain   // steady-state colonization-sustained release (R & A)
);

    wire Z_now;
    wire auth_gate;

    assign Z_trig    = S | (~M);
    assign Z_now     = Z_state | Z_trig;
    assign auth_gate = (AUTONOMOUS_MODE == 1) ? (T | D_in) :
                       ((USE_DEBOUNCE == 1)   ? (T & D_in) : T);

    // Strictly combinational mutual exclusion: R & Z_now == 0 identically
    assign R       = H & Q & auth_gate & (~Z_now);
    assign Sustain = R & A;

endmodule


module safety_interlock_rtl #(
    parameter AUTONOMOUS_MODE = 0,
    parameter USE_DEBOUNCE    = 0,
    parameter TAU_DWELL       = 3
)(
    input  wire clk,
    input  wire rst_n,   // initializes Z <= S0 | ~M0 at dosing
    input  wire H,
    input  wire Q,
    input  wire T,
    input  wire S,
    input  wire M,
    input  wire A,
    output reg  Z,
    output wire R,
    output wire Sustain
);

    reg  [3:0] dwell;
    wire       fault_now  = S | (~M);
    // Combinational next-state (handles !rst_n safely; gates Mealy output R)
    wire       Z_next     = (!rst_n) ? fault_now : (Z | fault_now);
    wire       hq         = H & Q;
    wire [3:0] dwell_next = (hq & (~Z_next)) ? ((dwell < TAU_DWELL) ? (dwell + 4'd1) : TAU_DWELL) : 4'd0;
    wire       D_int     = (dwell_next >= TAU_DWELL);

    always @(posedge clk) begin
        if (!rst_n) begin
            Z     <= fault_now;
            dwell <= (hq & (~fault_now)) ? 4'd1 : 4'd0;
        end else begin
            Z     <= Z_next;
            dwell <= dwell_next;
        end
    end

    wire auth_gate = (AUTONOMOUS_MODE == 1) ? (T | D_int) :
                     ((USE_DEBOUNCE == 1)   ? (T & D_int) : T);

    assign R       = hq & auth_gate & (~Z_next);
    assign Sustain = R & A;

endmodule
