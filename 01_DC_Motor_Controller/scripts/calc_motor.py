#!/usr/bin/env python3
"""Pre-schematic design calculations - 01_DC_Motor_Controller.

Single source for every number labelled "CALC" in the requirements spec and the
concept-review PDF. Inputs are read from docs/data/input_data.csv
(datasheet values with page references) plus the design targets defined below.

Run:  python3 scripts/calc_motor.py   (from 01_DC_Motor_Controller/)
Outputs:
  docs/data/calc_results.json     machine-readable results (used by the diagram and PDF builds)
  docs/calculations.md            human-readable formulas, inputs, results, decisions
  docs/images/fig_ripple_loss.png ripple / switching-loss vs PWM frequency (needs matplotlib)

All formulas are first-order engineering estimates (no SPICE yet). Status of each
result is "Calculated (script)", not "Simulated" or "Measured".
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOCS = HERE.parent / "docs"
INPUT_CSV = DOCS / "data" / "input_data.csv"


def load_inputs(path: Path) -> dict[str, dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as f:
        return {row["id"]: row for row in csv.DictReader(f)}


IN = load_inputs(INPUT_CSV)


def val(id_: str, field: str = "typ") -> float:
    """Return a numeric field of an input row; '100 / 200' style -> first number."""
    raw = IN[id_][field].strip()
    if not raw:
        raise ValueError(f"{id_}.{field} is empty")
    return float(raw.split("/")[0])


# --------------------------------------------------------------------------
# Design targets / choices (TGT) - change here, re-run, re-build the PDF
# --------------------------------------------------------------------------
TGT = {
    "VM_min": 9.0,        # V   lowest operating bus (4S pack near CUV / 12 V PSU sag)
    "VM_nom": 14.4,       # V   4S Li-ion nominal (BMS project 02)
    "VM_pack_max": 16.8,  # V   4S Li-ion full charge
    "VM_max": 26.0,       # V   highest operating bus (24 V PSU + tolerance)
    "I_cont": 10.0,       # A   continuous motor current target
    "I_chop": 20.0,       # A   cycle-by-cycle current limit baseline
    "f_pwm_default": 20e3,  # Hz
    "f_pwm_list": [20e3, 40e3, 50e3],
    "dV_bulk_max": 0.30,  # V   allowed bus ripple from switching
    "C_bulk_chosen": 660e-6,  # F  2 x 330 uF polymer (part TBD)
    "ripple_target_frac": 0.30,  # ripple <= 30 % of motor nominal current
    "t_stall_max": 2.0,   # s   firmware stall cut-off
    "Tj_limit": 125.0,    # degC design limit for FETs (datasheet max 175)
    "R_div_top": 100e3,   # Ohm VM sense divider
    "R_div_bot": 10e3,    # Ohm
}

TGT_DESC = {
    "VM_min": ("V", "Bus thấp nhất còn vận hành (4S gần CUV / PSU 12 V sụt áp)"),
    "VM_nom": ("V", "4S Li-ion nominal (project 02)"),
    "VM_pack_max": ("V", "4S Li-ion sạc đầy"),
    "VM_max": ("V", "Bus cao nhất (PSU 24 V + dung sai)"),
    "I_cont": ("A", "Dòng motor continuous mục tiêu"),
    "I_chop": ("A", "Giới hạn dòng cycle-by-cycle baseline"),
    "f_pwm_default": ("Hz", "Tần số PWM mặc định"),
    "f_pwm_list": ("Hz", "Các tần số được đánh giá"),
    "dV_bulk_max": ("V", "Ripple bus cho phép do chuyển mạch"),
    "C_bulk_chosen": ("F", "Tụ bulk chọn: 2 x 330 uF polymer"),
    "ripple_target_frac": ("-", "Ripple dòng mục tiêu / I_nom motor"),
    "t_stall_max": ("s", "Thời gian stall tối đa trước khi firmware cắt"),
    "Tj_limit": ("°C", "Giới hạn thiết kế Tj FET (datasheet 175 °C)"),
    "R_div_top": ("Ohm", "Bộ chia đo VM - điện trở trên"),
    "R_div_bot": ("Ohm", "Bộ chia đo VM - điện trở dưới"),
}

# --------------------------------------------------------------------------
# Inputs pulled from the CSV (each with its source)
# --------------------------------------------------------------------------
AV_typ, AV_min, AV_max = val("IN-03"), val("IN-03", "min"), val("IN-03", "max")
VOFF_typ, VOFF_max = val("IN-04"), val("IN-04", "max")
VOFF_min = 0.0  # not specified in S1 -> assume 0 V (ASM, widens band)
tOFF = val("IN-05") * 1e-6
tBLANK = val("IN-06") * 1e-6
VDS_OCP_min = val("IN-07", "min")
VSP_OCP_min = val("IN-08", "min")
IVCP_min_lowVM = val("IN-10", "min") * 1e-3
IDRIVE_src = 100e-3
IDRIVE_snk = 200e-3
tDEAD = val("IN-14") * 1e-9
RDS10_max = val("IN-20", "max") * 1e-3
kT125 = val("IN-22")
Qg = val("IN-23") * 1e-9
Qgd = val("IN-24") * 1e-9
Qoss = val("IN-25") * 1e-9
Qrr = val("IN-26") * 1e-9
VSD = val("IN-27")
RthJA = val("IN-44")
IDM = val("IN-29", "max")
VN_mot = val("IN-31")
R_mot = val("IN-32")
L_mot = val("IN-33") * 1e-6
I_stall_N = val("IN-34")
I_nom_mot = val("IN-35")
I0_mot = val("IN-36")
kt = val("IN-37") * 1e-3
Rth_wh = val("IN-38")
tau_w = val("IN-39")
Ta_max = val("IN-42", "max")
R_sense = val("IN-43") * 1e-3
V_ADC_FS = val("IN-45")
AVDD = val("IN-17")
IOUT_8874 = val("IN-40", "max")
RDS_8874 = (val("IN-41") + val("IN-41")) * 1e-3  # HS + LS typ, 25 degC

RDS_hot = RDS10_max * kT125  # worst-case hot on-resistance used everywhere

results: dict[str, dict] = {}
md: list[str] = []


def record(cid, title, formula, inputs, outputs, condition, decision, status="Calculated (script)"):
    results[cid] = {
        "title": title,
        "formula": formula,
        "inputs": inputs,
        "outputs": outputs,
        "condition": condition,
        "decision": decision,
        "status": status,
    }


def r(x, n=2):
    return float(f"{x:.{n}f}")


# C-01 Stall current of reference motor (no current limit) -------------------
stall = {f"I_stall_{v:g}V": r(v / R_mot, 1) for v in (VN_mot, TGT["VM_nom"], TGT["VM_pack_max"], TGT["VM_max"])}
record(
    "C-01",
    "Dòng stall của motor tham chiếu khi không giới hạn dòng",
    "I_stall = VM / R_mot  (bỏ qua RDS(on), R_sense, dây nối -> worst case cao)",
    {"R_mot [Ohm]": R_mot, "VM [V]": [VN_mot, TGT["VM_nom"], TGT["VM_pack_max"], TGT["VM_max"]],
     "Kiểm tra chéo: I_stall datasheet @12 V [A]": I_stall_N},
    stall,
    "Rotor đứng yên (back-EMF = 0), cuộn dây 25 °C",
    "Dòng stall 104-226 A vượt xa mọi mức continuous: bắt buộc giới hạn dòng cycle-by-cycle (ICHOP) bằng phần cứng; không dùng fuse/firmware làm lớp giới hạn chính.",
)

# C-02 Sense resistor / chopping current ------------------------------------
I_chop = TGT["I_chop"]
VREF_needed = I_chop * AV_typ * R_sense + VOFF_typ
I_chop_lo = (VREF_needed - VOFF_max) / (AV_max * R_sense)
I_chop_hi = (VREF_needed - VOFF_min) / (AV_min * R_sense)
VSP_at_chop = I_chop * R_sense
I_chop_min_settable = (0.3 - VOFF_typ) / (AV_typ * R_sense)
I_max_gain_spec = 0.200 / R_sense
P_sense_cont = TGT["I_cont"] ** 2 * R_sense
P_sense_chop = I_chop ** 2 * R_sense
record(
    "C-02",
    "Chọn R_sense và VREF cho current chopping",
    "ICHOP = (VREF - VOFF) / (AV x R_sense)  [S1 eq. (1)/(9), p.16/p.29];  P = I^2 x R_sense (D = 1)",
    {"AV [V/V] min/typ/max": [AV_min, AV_typ, AV_max], "VOFF [V] min(ASM)/typ/max": [VOFF_min, VOFF_typ, VOFF_max],
     "R_sense [mOhm]": R_sense * 1e3, "ICHOP mục tiêu [A]": I_chop},
    {"VREF_for_20A [V]": r(VREF_needed, 3), "VSP_at_ICHOP [mV]": r(VSP_at_chop * 1e3, 1),
     "ICHOP_band_uncal [A]": [r(I_chop_lo, 1), r(I_chop_hi, 1)],
     "ICHOP_min_settable_VREF0.3V [A]": r(I_chop_min_settable, 2),
     "I_max_in_gain_spec_200mV [A]": r(I_max_gain_spec, 1),
     "P_Rsense_10A [W]": r(P_sense_cont, 2), "P_Rsense_20A_D1 [W]": r(P_sense_chop, 2)},
    "VREF từ DAC của MCU qua RC filter; 50 mV < VSP < 200 mV để AV nằm trong 18-22 V/V",
    "R_sense = 5 mΩ, 1 %, ≥ 3 W (2512/2725 metal element). VSP = 100 mV @20 A nằm giữa vùng gain được đảm bảo. Dải ICHOP chưa hiệu chuẩn rộng (±~20 %) -> hiệu chuẩn VREF trong firmware ở 2 điểm dòng.",
)

# C-03 Hardware OCP backstop levels -----------------------------------------
I_vds_ocp = VDS_OCP_min / RDS_hot
I_vds_ocp_cold = VDS_OCP_min / RDS10_max
I_vsp_ocp = VSP_OCP_min / R_sense
record(
    "C-03",
    "Ngưỡng OCP phần cứng (VDS và VSP) quy ra dòng",
    "I_OCP = V_OCP(min) / R ; R = RDS(on),max x k(T) hoặc R_sense",
    {"VDS_OCP min [V]": VDS_OCP_min, "VSP_OCP min [V]": VSP_OCP_min,
     "RDS(on) max 25 °C [mOhm]": RDS10_max * 1e3, "k(125 °C)": kT125, "R_sense [mOhm]": R_sense * 1e3, "IDM FET [A]": IDM},
    {"I_VDS_OCP_hot [A]": r(I_vds_ocp, 0), "I_VDS_OCP_25C [A]": r(I_vds_ocp_cold, 0), "I_VSP_OCP [A]": r(I_vsp_ocp, 0)},
    "Ngưỡng min của S1; RDS(on) max nóng 125 °C",
    "OCP của DRV8701 chỉ là backstop chống ngắn mạch cứng (≥160 A, deglitch 4.5 µs, < IDM 400 A). Bảo vệ quá tải thực tế = ICHOP + firmware (I²t, stall timer).",
)

# C-04 PWM current ripple ------------------------------------------------------
ripple = {}
for vm in (TGT["VM_nom"], TGT["VM_pack_max"]):
    for f in TGT["f_pwm_list"]:
        ripple[f"dIpp_{vm:g}V_{f/1e3:g}kHz [A]"] = r(vm / (4 * L_mot * f), 2)
dI_target = TGT["ripple_target_frac"] * I_nom_mot
L_needed_20k = TGT["VM_pack_max"] / (4 * TGT["f_pwm_default"] * dI_target)
f_needed_ref = TGT["VM_pack_max"] / (4 * L_mot * dI_target)
record(
    "C-04",
    "Ripple dòng motor theo tần số PWM (drive / brake slow-decay)",
    "ΔIpp = VM·D·(1-D)/(L·f) -> max tại D = 0.5: ΔIpp,max = VM/(4·L·f)  (bỏ qua R vì τ = L/R >> 1/f)",
    {"L_mot [uH]": L_mot * 1e6, "VM [V]": [TGT["VM_nom"], TGT["VM_pack_max"]], "f [kHz]": [f / 1e3 for f in TGT["f_pwm_list"]],
     "Ripple mục tiêu [A] (30 % x I_nom)": r(dI_target, 2)},
    {**ripple, "L_min_for_target_at_20kHz [uH]": r(L_needed_20k * 1e6, 0), "f_min_for_target_ref_motor [kHz]": r(f_needed_ref / 1e3, 0)},
    "Worst case D = 0.5; L của motor tham chiếu (coreless, rất nhỏ)",
    "Với motor coreless L = 24.5 µH, 20 kHz cho ripple 7.3-8.6 A > I_nom: không chấp nhận. Mở quyết định D-01: motor thật phải có L ≥ ~117 µH để dùng 20 kHz; nếu không -> thêm cuộn cảm nối tiếp hoặc tăng f (40-50 kHz vẫn chưa đạt mục tiêu, phải đánh đổi tổn hao). PCB/thermal được tính cho 40 kHz.",
)

# C-05 Chopping dynamics: overshoot and off-time decay -------------------------
t_detect = tBLANK + 0.5e-6  # blank + ~tPD (S1 p.7, 500 ns)
overshoot = TGT["VM_pack_max"] / L_mot * t_detect
R_loop = R_mot + 2 * RDS_hot
decay = I_chop * R_loop * tOFF / L_mot  # small-signal, stall (no back-EMF)
f_chop_max = 1 / (tOFF + tBLANK)
record(
    "C-05",
    "Động học current chopping khi stall (overshoot và độ sụt trong tOFF)",
    "ΔI_over ≈ VM/L × (tBLANK + tPD);  ΔI_off ≈ I·(R_mot + 2·RDS)·tOFF/L;  f_chop,max = 1/(tOFF + tBLANK)  [S1 eq. (6)]",
    {"VM [V]": TGT["VM_pack_max"], "L [uH]": L_mot * 1e6, "tBLANK [us]": tBLANK * 1e6, "tPD [us]": 0.5,
     "tOFF [us]": tOFF * 1e6, "R_loop [mOhm]": r(R_loop * 1e3, 1)},
    {"overshoot_A": r(overshoot, 2), "decay_in_tOFF_A": r(decay, 2), "f_chop_max_kHz": r(f_chop_max / 1e3, 1),
     "I_peak_at_chop_A": r(I_chop + overshoot, 1)},
    "Stall, VM = 16.8 V, back-EMF = 0",
    "Dòng đỉnh thực tế ≈ ICHOP + 1.7 A; tần số chop ≤ 37 kHz (nằm trên ngưỡng nghe với motor có L lớn hơn). Dùng I_peak ≈ 22 A cho định mức FET/shunt.",
)

# C-06 Gate drive: IDRIVE, rise time, charge pump budget ----------------------
t_rise = Qgd / IDRIVE_src
t_fall = Qgd / IDRIVE_snk
QG_limit_40k = IVCP_min_lowVM / 40e3
I_cp_used = Qg * 40e3  # one HS FET switching per period (PH/EN drive-brake)
record(
    "C-06",
    "IDRIVE, thời gian chuyển mạch và ngân sách charge pump",
    "t_r ≈ Qgd/IDRIVE,SRC ; t_f ≈ Qgd/IDRIVE,SNK  [S1 eq. (8)];  QG < IVCP/fPWM  [S1 eq. (5)]",
    {"Qgd [nC]": Qgd * 1e9, "Qg@10V [nC]": Qg * 1e9, "IDRIVE src/snk [mA]": [IDRIVE_src * 1e3, IDRIVE_snk * 1e3],
     "IVCP min (8 V < VM < 12 V) [mA]": IVCP_min_lowVM * 1e3},
    {"t_rise_ns": r(t_rise * 1e9, 0), "t_fall_ns": r(t_fall * 1e9, 0), "QG_limit_at_40kHz_nC": r(QG_limit_40k * 1e9, 0),
     "I_chargepump_used_at_40kHz_mA": r(I_cp_used * 1e3, 2)},
    "IDRIVE pin High-Z (100/200 mA); giá trị bậc 1, bỏ qua Qgs và R_G",
    "Chọn IDRIVE 100/200 mA (t_r ≈ 67 ns, t_f ≈ 34 ns) để giữ tổn hao chuyển mạch thấp; bố trí footprint 200 kΩ (25/50 mA) làm phương án giảm EMI/ringing. Charge pump dư (41 nC ≪ 250 nC) -> 100 % duty khả thi.",
)

# C-07 FET losses and junction temperature --------------------------------------
def fet_losses(vm, i, f, ripple_pp, d=0.5):
    irms2 = i ** 2 + ripple_pp ** 2 / 12
    p_cond_full = irms2 * RDS_hot
    p_sw = 0.5 * vm * i * (t_rise + t_fall) * f
    p_qrr = Qrr * vm * f
    p_oss = 0.5 * Qoss * vm * f
    p_dead = 2 * VSD * i * tDEAD * f
    hs = d * p_cond_full + p_sw + p_qrr + p_oss
    ls_sw = (1 - d) * p_cond_full + p_dead
    ls_on = p_cond_full
    return {
        "P_HS_switching_FET_W": r(hs, 3),
        "P_LS_sync_FET_W": r(ls_sw, 3),
        "P_LS_static_FET_W": r(ls_on, 3),
        "P_bridge_total_W": r(hs + ls_sw + ls_on, 2),
        "Tj_HS_degC": r(Ta_max + hs * RthJA, 1),
        "Tj_LS_static_degC": r(Ta_max + ls_on * RthJA, 1),
        "breakdown_HS": {"cond": r(d * p_cond_full, 3), "sw": r(p_sw, 3), "qrr": r(p_qrr, 3), "oss": r(p_oss, 3)},
    }


loss_cases = {}
for f in TGT["f_pwm_list"]:
    rp = TGT["VM_pack_max"] / (4 * L_mot * f)
    loss_cases[f"10A_16.8V_{f/1e3:g}kHz"] = fet_losses(TGT["VM_pack_max"], TGT["I_cont"], f, rp)
loss_cases["10A_26V_40kHz"] = fet_losses(TGT["VM_max"], TGT["I_cont"], 40e3, TGT["VM_max"] / (4 * L_mot * 40e3))
record(
    "C-07",
    "Tổn hao MOSFET và nhiệt độ junction (PH/EN: HS1 switching, LS1 sync, LS2 luôn ON)",
    "P_cond = I_rms²·RDS(on),hot·D ; P_sw = ½·VM·I·(t_r+t_f)·f ; P_Qrr = Qrr·VM·f ; P_oss = ½·Qoss·VM·f ; "
    "P_dead = 2·VSD·I·t_dead·f ; Tj = Ta + P·RθJA",
    {"RDS(on),hot [mOhm]": r(RDS_hot * 1e3, 2), "Ta [°C]": Ta_max, "RθJA [°C/W]": RthJA, "Qrr [nC]": Qrr * 1e9,
     "Qoss [nC]": Qoss * 1e9, "VSD [V]": VSD, "t_dead [ns]": tDEAD * 1e9, "D": 0.5},
    loss_cases,
    "I = 10 A, D = 0.5, Ta = 40 °C, không quạt; ripple theo motor tham chiếu",
    "FET nóng nhất (HS switching) ≈ 0.64 W @40 kHz/16.8 V -> Tj ≈ 65 °C; ở 26 V/40 kHz ≈ 0.89 W -> Tj ≈ 76 °C (< 125 °C mục tiêu, dư ~50 K cho sai số RθJA). Một FET/vị trí là đủ; layout phải đạt ≥ 1 in² đồng 2 oz cho mỗi FET (giả định RθJA = 40 °C/W). Tổn hao cả bridge 1.1-1.7 W.",
)

# C-08 DRV8701 dissipation -----------------------------------------------------
I_VM = 9.5e-3  # S1 p.7 IVM max @24 V
I_ldo_ext = 5e-3  # VREF divider + pull-ups (ASM)
I_gate = 2 * Qg * 40e3  # HS + LS switching gate charge drawn from VM path (approx.)
P_drv = TGT["VM_max"] * (I_VM + I_gate) + (TGT["VM_max"] - AVDD) * I_ldo_ext
record(
    "C-08",
    "Công suất tiêu tán DRV8701",
    "P ≈ VM·(IVM + 2·Qg·f) + (VM - AVDD)·I_LDO  [S1 eq. (3)]",
    {"VM [V]": TGT["VM_max"], "IVM max [mA]": 9.5, "I_LDO ext [mA] (ASM)": 5, "f [kHz]": 40},
    {"P_DRV8701_W": r(P_drv, 2)},
    "VM = 26 V, 40 kHz",
    "≈ 0.4 W -> cần thermal pad hàn xuống GND plane có via; không cấp nguồn MCU từ AVDD/DVDD (giới hạn 30 mA).",
)

# C-09 Bulk capacitor --------------------------------------------------------------
I_cap_rms = TGT["I_cont"] * math.sqrt(0.25)
C_needed = TGT["I_cont"] * 0.25 / (TGT["f_pwm_default"] * TGT["dV_bulk_max"])
dV_chosen = TGT["I_cont"] * 0.25 / (TGT["f_pwm_default"] * TGT["C_bulk_chosen"])
record(
    "C-09",
    "Tụ bulk VM: ripple current và ripple điện áp",
    "I_C,rms ≈ I·√(D(1-D)) ; C ≥ I·D(1-D)/(f·ΔV)",
    {"I [A]": TGT["I_cont"], "D": 0.5, "f [kHz]": TGT["f_pwm_default"] / 1e3, "ΔV cho phép [V]": TGT["dV_bulk_max"]},
    {"I_cap_rms_A": r(I_cap_rms, 2), "C_min_uF": r(C_needed * 1e6, 0), "dV_with_660uF_V": r(dV_chosen, 3)},
    "Worst case D = 0.5, 20 kHz, bỏ qua ESR",
    "Bulk = 2 × 330 µF polymer (≥ 35 V, tổng ripple rating ≥ 5 A rms) + ≥ 4 × 10 µF X7R sát half-bridge. Giá trị 660 µF này là đầu vào cho tính predischarge của BMS.",
)

# C-10 Stall thermal ------------------------------------------------------------------
P_fet_stall = (I_chop ** 2) * RDS_hot
Tj_stall_ss = Ta_max + P_fet_stall * RthJA
P_motor_stall = I_chop ** 2 * R_mot
dT_wind_2s = P_motor_stall * Rth_wh * (1 - math.exp(-TGT["t_stall_max"] / tau_w))
record(
    "C-10",
    "Nhiệt khi stall ở ICHOP (FET và cuộn dây motor)",
    "P_FET = ICHOP²·RDS,hot ; Tj = Ta + P·RθJA (steady, worst) ; ΔT_winding ≈ P·Rth_wh·(1 - e^(-t/τw))",
    {"ICHOP [A]": I_chop, "RDS,hot [mOhm]": r(RDS_hot * 1e3, 2), "R_mot [Ohm]": R_mot, "Rth_wh [K/W]": Rth_wh, "τw [s]": tau_w,
     "t_stall [s]": TGT["t_stall_max"]},
    {"P_FET_static_W": r(P_fet_stall, 2), "Tj_steady_degC": r(Tj_stall_ss, 0), "P_motor_winding_W": r(P_motor_stall, 0),
     "dT_winding_2s_K": r(dT_wind_2s, 1)},
    "Stall kéo dài ở 20 A, Ta = 40 °C",
    "FET chịu được stall 20 A kể cả steady-state (Tj ≈ 95 °C). Motor tiêu tán 46 W -> firmware cắt stall sau 2 s (ΔT cuộn dây ≈ 4 K) là đủ an toàn.",
)

# C-11 Reference motor operating points -------------------------------------------
T_nom = kt * (I_nom_mot - I0_mot)
T_chop = kt * (I_chop - I0_mot)
record(
    "C-11",
    "Điểm làm việc của motor tham chiếu (kiểm tra chéo dữ liệu)",
    "T = kt·(I - I0)",
    {"kt [mNm/A]": kt * 1e3, "I0 [A]": I0_mot, "I_nom [A]": I_nom_mot, "ICHOP [A]": I_chop},
    {"T_at_Inom_mNm": r(T_nom * 1e3, 1), "T_at_ICHOP_mNm": r(T_chop * 1e3, 0)},
    "25 °C",
    "T(I_nom) = 94.4 mNm khớp 94.9 mNm (nominal torque) của nguồn S3 -> bộ dữ liệu gián tiếp nhất quán. ICHOP 20 A cho ≈ 324 mNm khởi động.",
)

# C-12 VM sense divider ------------------------------------------------------------------
k_div = TGT["R_div_bot"] / (TGT["R_div_top"] + TGT["R_div_bot"])
V_adc_at_max = TGT["VM_max"] * k_div
VM_fullscale = V_ADC_FS / k_div
record(
    "C-12",
    "Bộ chia đo VM cho ADC",
    "V_ADC = VM·R_bot/(R_top + R_bot)",
    {"R_top [kOhm]": TGT["R_div_top"] / 1e3, "R_bot [kOhm]": TGT["R_div_bot"] / 1e3, "ADC FS [V]": V_ADC_FS},
    {"V_ADC_at_26V": r(V_adc_at_max, 2), "VM_fullscale_V": r(VM_fullscale, 1)},
    "ADC 3.3 V",
    "100 kΩ/10 kΩ: đo tới 36.3 V (bao vùng TVS clamp), 26 V -> 2.36 V. Thêm 100 nF tại ADC.",
)

# C-13 SO -> ADC scaling --------------------------------------------------------------------
k_so = AV_typ * R_sense
I_adc_fs = (V_ADC_FS - VOFF_typ) / k_so
record(
    "C-13",
    "Thang đo SO (current sense) vào ADC MCU",
    "SO = AV·R_sense·I + VOFF ; I_FS = (V_ADC_FS - VOFF)/(AV·R_sense)",
    {"AV": AV_typ, "R_sense [mOhm]": R_sense * 1e3, "VOFF typ [V]": VOFF_typ, "AVDD (SO max) [V]": AVDD},
    {"SO_gain_V_per_A": r(k_so, 3), "I_ADC_fullscale_A": r(I_adc_fs, 1), "SO_at_ICHOP_V": r(k_so * I_chop + VOFF_typ, 2)},
    "SO chỉ hợp lệ trong pha drive (S1 p.16-17)",
    "0.1 V/A, đo tới ≈ 32 A. SO có thể lên tới AVDD (4.4-5.2 V) -> cần R nối tiếp 1 kΩ + clamp về 3.3 V trước ADC. Lấy mẫu ADC đồng bộ giữa pha ON của PWM.",
)

# C-14 Alternative: integrated bridge conduction loss -----------------------------------------
P_8874_at_6A = 6 ** 2 * RDS_8874
P_8874_at_10A = 10 ** 2 * RDS_8874
record(
    "C-14",
    "So sánh: tổn hao dẫn của H-bridge tích hợp (DRV8874) ở dòng mục tiêu",
    "P = I²·(RDS,HS + RDS,LS)",
    {"RDS HS+LS typ 25 °C [mOhm]": RDS_8874 * 1e3, "IOUT peak abs [A]": IOUT_8874},
    {"P_at_6A_W": r(P_8874_at_6A, 1), "P_at_10A_W_(vượt định mức)": r(P_8874_at_10A, 0)},
    "TJ = 25 °C (giá trị nóng còn cao hơn)",
    "H-bridge tích hợp class 6 A không đáp ứng 10 A continuous / 20 A chop -> loại cho baseline; giữ làm phương án nếu motor thật ≤ 3 A.",
)

# ---------------------------------------------------------------------------
summary = {
    "targets": TGT,
    "derived": {"RDS_hot_mOhm": r(RDS_hot * 1e3, 2)},
    "calcs": results,
}
(DOCS / "data" / "calc_results.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")


def fmt(v):
    if isinstance(v, dict):
        return "; ".join(f"{k}: {fmt(x)}" for k, x in v.items())
    if isinstance(v, list):
        return " / ".join(fmt(x) for x in v)
    return f"{v:g}" if isinstance(v, float) else str(v)


out = [
    "# Design Calculations — 01_DC_Motor_Controller",
    "",
    "> **Tự động sinh** bởi `scripts/calc_motor.py` từ `data/input_data.csv`. Không sửa tay file này — sửa input/TGT rồi chạy lại.",
    "> Trạng thái mọi kết quả: **Calculated (script, bậc 1)**. Chưa có mô phỏng SPICE, chưa có phép đo.",
    "",
    "## Quy ước",
    "",
    "- `IN-xx`: dữ liệu đầu vào trong `data/input_data.csv` (có nguồn, trang, điều kiện).",
    "- `TGT`: mục tiêu/lựa chọn thiết kế khai báo trong script (khối `TGT`).",
    "- Giả định chung: Ta = 40 °C, không quạt; RθJA hiệu dụng của FET = 40 °C/W (yêu cầu layout ≥ 1 in² đồng 2 oz/FET);"
    f" RDS(on),hot = RDS(on),max(25 °C) × 1.55 = {RDS_hot*1e3:.2f} mΩ (S2 Fig. 8 @125 °C, đọc từ đồ thị).",
    "- Dữ liệu motor (IN-31…IN-39) là **SRC-INDIRECT**: trích từ trang sản phẩm maxon qua search index, chưa mở trực tiếp được (CDN chặn) — phải xác nhận lại.",
    "",
    "## Design targets (TGT)",
    "",
    "| Tham số | Giá trị | Đơn vị | Ý nghĩa |",
    "|---|---|---|---|",
]
for k, v in TGT.items():
    unit, desc = TGT_DESC[k]
    out.append(f"| `{k}` | {fmt(v)} | {unit} | {desc} |")
out.append("")
for cid, c in results.items():
    out += [
        f"## {cid} — {c['title']}",
        "",
        f"- **Công thức:** {c['formula']}",
        f"- **Điều kiện:** {c['condition']}",
        f"- **Trạng thái:** {c['status']}",
        "",
        "| Đầu vào | Giá trị |",
        "|---|---|",
    ]
    for k, v in c["inputs"].items():
        out.append(f"| {k} | {fmt(v)} |")
    out += ["", "| Kết quả | Giá trị |", "|---|---|"]
    for k, v in c["outputs"].items():
        out.append(f"| {k} | {fmt(v)} |")
    out += ["", f"**Quyết định thiết kế:** {c['decision']}", ""]
(DOCS / "calculations.md").write_text("\n".join(out), encoding="utf-8")

# ---------------------------------------------------------------------------
# Figure: ripple and HS-FET loss vs PWM frequency (two panels, one axis each)
# ---------------------------------------------------------------------------
try:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
    fs = [f * 1e3 for f in range(10, 61, 1)]
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.9), dpi=200)
    s1, s2, ink, ink2, grid = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"
    ax = axes[0]
    for vm, col in ((TGT["VM_nom"], s1), (TGT["VM_pack_max"], s2)):
        ys = [vm / (4 * L_mot * f) for f in fs]
        ax.plot([f / 1e3 for f in fs], ys, color=col, lw=2)
        x_lab = 16 if vm > 15 else 24
        ax.text(x_lab + 0.8, vm / (4 * L_mot * x_lab * 1e3), f"{vm:g} V", color=ink, va="bottom", ha="left", fontsize=8)
    ax.axhline(dI_target, color=ink2, lw=1, ls="--")
    ax.text(11, dI_target + 0.3, f"mục tiêu {dI_target:.1f} A (30 % I_nom)", color=ink2, fontsize=7.5)
    ax.set_title("ΔIpp,max của motor tham chiếu (L = 24.5 µH)", fontsize=9, color=ink, loc="left")
    ax.set_xlabel("f_PWM (kHz)", color=ink2)
    ax.set_ylabel("ΔIpp (A)", color=ink2)
    ax.set_xlim(10, 66)
    ax.set_ylim(0, None)
    ax2 = axes[1]
    for vm, col in ((TGT["VM_pack_max"], s2), (TGT["VM_max"], "#00b894")):
        ys = [fet_losses(vm, TGT["I_cont"], f, vm / (4 * L_mot * f))["P_HS_switching_FET_W"] for f in fs]
        ax2.plot([f / 1e3 for f in fs], ys, color=col, lw=2)
        ax2.text(60.5, ys[-1], f"{vm:g} V", color=ink, va="center", fontsize=8)
    ax2.set_title("Tổn hao FET high-side switching @10 A", fontsize=9, color=ink, loc="left")
    ax2.set_xlabel("f_PWM (kHz)", color=ink2)
    ax2.set_ylabel("P (W)", color=ink2)
    ax2.set_xlim(10, 66)
    ax2.set_ylim(0, None)
    for a in axes:
        a.grid(True, color=grid, lw=0.6)
        a.set_axisbelow(True)
        for sp in ("top", "right"):
            a.spines[sp].set_visible(False)
        for sp in ("left", "bottom"):
            a.spines[sp].set_color("#bbbbbb")
        a.tick_params(colors=ink2, labelsize=8)
    fig.tight_layout()
    fig.savefig(DOCS / "images" / "fig_ripple_loss.png")
    print("figure written")
except ImportError:
    print("matplotlib not installed - figure skipped")

print(json.dumps({k: v["outputs"] for k, v in results.items()}, ensure_ascii=False, indent=1))
