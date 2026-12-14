"""Panel A's frontlight: two TPS61161 LED boost drivers, cool and warm.

docs/schematic.md 3.4 and spec FLT-02. Each chain's LEDs span both panels:
the driver's output reaches panel A's LEDs on J4, the chain midpoint crosses
the hinge to panel B, and the return comes back across the hinge to RSET.
Pins checked against TI SLVS791E.
"""

from skidl import Net, subcircuit

from parts import NC, cap, fpc_6, led_diode, led_driver, led_inductor, r_rset


def _chain(colour, refs, sys_, gnd, ctrl, out, ret):
    u_ref, l_ref, d_ref, r_ref, c_in, c_out, c_comp = refs
    u, l, d, r = led_driver(ref=u_ref), led_inductor(ref=l_ref), led_diode(ref=d_ref), r_rset(ref=r_ref)
    # CIN: TI SLVS791E 6.3 asks 1 uF minimum; the 1 uF 25 V 0603 keeps about
    # 0.9 uF at 4.2 V (VERIFY 19), so the 4.7 uF part, 2.35 uF at 5 V, as C4/C6.
    cin, cout, ccomp = cap("4.7uF 16V", ref=c_in), cap("1uF 50V", ref=c_out), cap("220nF 16V", ref=c_comp)
    sw, comp = Net(f"FL_{colour}_SW"), Net(f"FL_{colour}_COMP")
    sys_ += u["VIN"], l[1], cin[1]
    gnd += u["GND"], u["EP"], cin[2], cout[2], ccomp[2], r[2]
    ctrl += u["CTRL"]
    sw += u["SW"], l[2], d["A"]
    out += d["K"], cout[1]
    comp += u["COMP"], ccomp[1]
    ret += u["FB"], r[1]


@subcircuit
def frontlight(sys_, gnd, cool_pwm, warm_pwm, cool_mid, cool_ret, warm_mid, warm_ret):
    cool_out, warm_out = Net("FL_COOL_OUT"), Net("FL_WARM_OUT")
    _chain("COOL", ("U9", "L3", "D4", "R11", "C22", "C23", "C24"), sys_, gnd, cool_pwm,
           cool_out, cool_ret)
    _chain("WARM", ("U10", "L4", "D5", "R12", "C25", "C26", "C27"), sys_, gnd, warm_pwm,
           warm_out, warm_ret)

    # J4, panel A's LED FPC: 1 C+, 2 C-, 5 W+, 6 W-; 3 and 4 unused (FLT-08).
    j4 = fpc_6(ref="J4")
    cool_out += j4[1]
    cool_mid += j4[2]
    warm_out += j4[5]
    warm_mid += j4[6]
    j4[3] += NC
    j4[4] += NC
    gnd += j4[7], j4[8]  # mounting tabs
