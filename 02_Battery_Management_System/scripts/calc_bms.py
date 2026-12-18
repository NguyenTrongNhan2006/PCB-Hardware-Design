#!/usr/bin/env python3
"""Pre-schematic design calculations - 02_Battery_Management_System.

Single source for every number labelled "CALC" in the requirements spec and the
concept-review PDF. Inputs: docs/data/input_data.csv (datasheet values with
page references) + design targets (TGT) below.

Run:  python3 scripts/calc_bms.py   (from 02_Battery_Management_System/)
Outputs: docs/data/calc_results.json, docs/calculations.md, docs/images/fig_thresholds.png

Status of all results: "Calculated (script, first order)". No simulation or
measurement has been done yet.
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOCS = HERE.parent / "docs"
IN = {r["id"]: r for r in csv.DictReader((DOCS / "data" / "input_data.csv").open(encoding="utf-8"))}


def val(id_: str, field: str = "typ") -> float:
    raw = IN[id_][field].strip()
    if not raw:
        raise ValueError(f"{id_}.{field} empty")
    return float(raw.split("/")[0].replace("~", ""))


TGT = {
    "n_series": 4,
    "n_parallel": 2,
    "R_sense": 2e-3,          # Ohm, 1 %, >= 3 W metal element
    "R_sense_tol": 0.01,
    "I_dis_cont": 10.0,       # A pack continuous discharge (full capacity, no cooling)
    "I_dis_peak": 20.0,       # A for <= 2 s (motor controller stall chopping)
    "I_chg": 3.0,             # A pack CC charge current (external charger)
    "I_regen_max": 5.0,       # A pack charge current allowed from motor regen
    "V_charger_tol": 0.005,   # charger CV tolerance (ASM)
    "COV_target": 4.25,       # V
    "CUV_target": 2.53,       # V
    "OCC_mV": 20,
    "OCD1_mV": 60,
    "OCD2_mV": 80,
    "SCD_mV": 200,
    "R_PDSG": 47.0,           # Ohm predischarge resistor
    "R_C": 20.0,              # Ohm cell input resistor
    "imbalance_frac": 0.02,   # 2 % capacity imbalance to correct
    "Ta_max": 40.0,
    "T_start": 25.0,
}
TGT_DESC = {
    "n_series": ("-", "Số cell nối tiếp (4S)"),
    "n_parallel": ("-", "Số cell song song (2P)"),
    "R_sense": ("Ohm", "Shunt dòng pack (low-side, SRP/SRN)"),
    "R_sense_tol": ("-", "Dung sai shunt"),
    "I_dis_cont": ("A", "Dòng xả pack continuous mục tiêu"),
    "I_dis_peak": ("A", "Dòng xả đỉnh ≤ 2 s (stall motor controller)"),
    "I_chg": ("A", "Dòng sạc CC của charger ngoài"),
    "I_regen_max": ("A", "Dòng regen tối đa cho phép từ motor controller"),
    "V_charger_tol": ("-", "Dung sai điện áp CV của charger (ASM)"),
    "COV_target": ("V", "Ngưỡng COV mong muốn trước lượng tử hóa"),
    "CUV_target": ("V", "Ngưỡng CUV mong muốn trước lượng tử hóa"),
    "OCC_mV": ("mV", "Ngưỡng OCC trên shunt"),
    "OCD1_mV": ("mV", "Ngưỡng OCD1 trên shunt"),
    "OCD2_mV": ("mV", "Ngưỡng OCD2 trên shunt"),
    "SCD_mV": ("mV", "Ngưỡng SCD trên shunt"),
    "R_PDSG": ("Ohm", "Điện trở predischarge"),
    "R_C": ("Ohm", "Điện trở lọc ngõ vào cell (VCx)"),
    "imbalance_frac": ("-", "Mức mất cân bằng dung lượng cần cân bằng"),
    "Ta_max": ("°C", "Nhiệt độ môi trường max khi tính FET"),
    "T_start": ("°C", "Nhiệt độ cell ban đầu khi tính tự gia nhiệt"),
}

nS, nP = TGT["n_series"], TGT["n_parallel"]
Rs = TGT["R_sense"]
C_typ, C_min = val("IN-01") / 1e3, val("IN-01", "min") / 1e3
E_typ, E_min = val("IN-02"), val("IN-02", "min")
V_nom, V_chg, V_dis = val("IN-03"), val("IN-04"), val("IN-05")
I_chg_std, I_chg_max, I_dis_max = val("IN-06"), val("IN-07", "max"), val("IN-08", "max")
R_dc = val("IN-09") / 1e3
m_cell = val("IN-13")
step = val("IN-19") / 1e3
acc_ov = val("IN-20", "max") / 1e3
acc_uv = val("IN-22", "max") / 1e3
scd_acc = val("IN-25", "max") / 100
oc_acc_2056 = val("IN-29", "max")
oc_acc_56100 = val("IN-30", "max")
R_CB_min, R_CB_typ, R_CB_max = val("IN-33", "min"), val("IN-33"), val("IN-33", "max")
I_CB_abs = val("IN-34", "max") / 1e3
RthJA_afe = val("IN-37")
n_slots = val("IN-43")
I_norm, I_sleep, I_shut = val("IN-40") * 1e-6, val("IN-41") * 1e-6, val("IN-42") * 1e-6
RDS_hot = val("IN-45", "max") * 1e-3 * val("IN-46")
RthJA_fet = val("IN-48")
IDM = val("IN-49", "max")
C_load = val("IN-50") * 1e-6
I_load_chop = val("IN-52")
cp_min, cp_typ = val("IN-53", "min"), val("IN-53")
R_wire = val("IN-54") * 1e-3

results: dict[str, dict] = {}


def r(x, n=2):
    return float(f"{x:.{n}f}")


def record(cid, title, formula, inputs, outputs, condition, decision):
    results[cid] = dict(title=title, formula=formula, inputs=inputs, outputs=outputs, condition=condition,
                        decision=decision, status="Calculated (script)")


# C-01 Pack voltages
record("C-01", "Dải điện áp pack 4S",
       "V_pack = nS × V_cell",
       {"nS": nS, "V_chg [V]": V_chg, "V_nom [V]": V_nom, "V_dis [V]": V_dis},
       {"V_pack_max_V": r(nS * V_chg, 2), "V_pack_nom_V": r(nS * V_nom, 2), "V_pack_min_datasheet_V": r(nS * V_dis, 2)},
       "Cân bằng hoàn hảo, không tải",
       "Bus 10.0-16.8 V (nominal 14.4 V) -> motor controller phải vận hành từ 9 V (có sụt áp tải) đến 16.8 V; chọn MOSFET 60 V, AFE BAT 4.7-80 V.")

# C-02 Capacity / energy
record("C-02", "Dung lượng và năng lượng pack 4S2P",
       "C_pack = nP × C_cell ; E_pack = nS × nP × E_cell",
       {"C_cell typ/min [Ah]": [C_typ, C_min], "E_cell typ/min [Wh]": [E_typ, E_min], "nS × nP": nS * nP},
       {"C_pack_typ_Ah": r(nP * C_typ, 2), "C_pack_min_Ah": r(nP * C_min, 2),
        "E_pack_typ_Wh": r(nS * nP * E_typ, 1), "E_pack_min_Wh": r(nS * nP * E_min, 1)},
       "Theo điều kiện đo của B1 (23 °C, CC-CV 2.8 A, xả tới 2.5 V)",
       "Pack 5.6 Ah / 82 Wh (typ). Thời gian chạy ở 10 A ≈ 33 min (bỏ qua derating).")

# C-03 Per-cell current utilisation
per = {
    "I_cell_at_cont_A": r(TGT["I_dis_cont"] / nP, 2),
    "util_cont_vs_35A_pct": r(100 * TGT["I_dis_cont"] / nP / I_dis_max, 1),
    "I_cell_at_peak_A": r(TGT["I_dis_peak"] / nP, 2),
    "I_cell_chg_A": r(TGT["I_chg"] / nP, 2),
    "chg_vs_standard_pct": r(100 * TGT["I_chg"] / nP / I_chg_std, 1),
    "I_cell_at_OCC_nominal_A": r(TGT["OCC_mV"] / 1e3 / Rs / nP, 2),
    "OCC_vs_max_charge_pct": r(100 * TGT["OCC_mV"] / 1e3 / Rs / nP / I_chg_max, 1),
}
record("C-03", "Dòng trên mỗi cell so với giới hạn datasheet",
       "I_cell = I_pack / nP (giả định chia dòng đều giữa 2 cell song song)",
       {"nP": nP, "I_dis_max cell [A]": I_dis_max, "I_chg_std / max cell [A]": [I_chg_std, I_chg_max],
        "I_pack cont/peak/chg [A]": [TGT["I_dis_cont"], TGT["I_dis_peak"], TGT["I_chg"]]},
       per, "Chia dòng đều; thực tế lệch theo IR từng cell (cần ghép cặp cell)",
       "Xả continuous chỉ dùng 14 % định mức cell; sạc 3 A = 54 % dòng chuẩn; OCC 10 A pack (5 A/cell) < 8.4 A max -> có biên cho regen.")

# C-04 Self heating
heat = {}
for ip in (10.0, 15.0, 20.0):
    ic = ip / nP
    p = ic ** 2 * R_dc
    t = nP * C_typ / ip * 3600
    dT = p * t / (m_cell * cp_min)
    heat[f"{ip:g}A"] = {"P_cell_W": r(p, 2), "P_pack_W": r(p * nS * nP, 1), "t_full_discharge_min": r(t / 60, 1),
                        "dT_adiabatic_K": r(dT, 1), "T_end_degC": r(TGT["T_start"] + dT, 1)}
record("C-04", "Tự gia nhiệt của cell khi xả hết dung lượng (đoạn nhiệt, worst case)",
       "P = I_cell²·R_DC ; t = C_pack/I_pack ; ΔT = P·t/(m·c_p)",
       {"R_DC [mOhm]": R_dc * 1e3, "m [g]": m_cell, "c_p [J/gK] (ASM, min)": cp_min, "T_start [°C]": TGT["T_start"]},
       heat, "Đoạn nhiệt (không tản nhiệt), R_DC hằng số, c_p = 0.9 J/(g·K) (giả định)",
       "10 A: ΔT ≈ 24 K -> ~49 °C cuối xả, trong giới hạn 60 °C; 15 A: ≈ 37 K -> ~62 °C, vượt OTD 55 °C và giới hạn 60 °C của cell. Chọn I_dis_cont = 10 A (khớp 10 A của motor controller).")

# C-05 Sense resistor
rng = 0.2 / Rs
record("C-05", "Shunt dòng pack R_sense = 2 mΩ",
       "I_range = 200 mV / R ; P = I²·R",
       {"R_sense [mOhm]": Rs * 1e3, "SRP-SRN range [mV]": 200},
       {"I_measure_range_A": r(rng, 0), "P_at_10A_W": r(10 ** 2 * Rs, 2), "P_at_20A_W": r(20 ** 2 * Rs, 2),
        "V_at_3A_charge_mV": r(3 * Rs * 1e3, 1)},
       "Pack current; dòng ≤ 20 A kéo dài ≤ 2 s",
       "2 mΩ cho dải đo ±100 A (> SCD 100 A) và 6 mV ở dòng sạc 3 A; chọn 2 mΩ 1 %, ≥ 3 W, 4-terminal (Kelvin) footprint.")

# C-06 COV / CUV quantisation and margins
cov_code = round(TGT["COV_target"] / step)
cuv_code = round(TGT["CUV_target"] / step)
cov = cov_code * step
cuv = cuv_code * step
charger_cell_max = V_chg * (1 + TGT["V_charger_tol"])
record("C-06", "Lượng tử hóa ngưỡng COV/CUV và biên an toàn",
       "V_th = round(V_target / 50.6 mV) × 50.6 mV ; dải trip = V_th ± accuracy",
       {"step [mV]": step * 1e3, "accuracy COV/CUV [mV]": [acc_ov * 1e3, acc_uv * 1e3], "V_chg cell [V]": V_chg,
        "V_dis cell [V]": V_dis, "charger CV tol (ASM)": TGT["V_charger_tol"]},
       {"COV_code": cov_code, "COV_V": r(cov, 4), "COV_trip_band_V": [r(cov - acc_ov, 3), r(cov + acc_ov, 3)],
        "charger_CV_max_per_cell_V": r(charger_cell_max, 3), "COV_margin_to_charger_mV": r((cov - acc_ov - charger_cell_max) * 1e3, 1),
        "CUV_code": cuv_code, "CUV_V": r(cuv, 4), "CUV_trip_band_V": [r(cuv - acc_uv, 3), r(cuv + acc_uv, 3)],
        "CUV_margin_to_2.5V_mV": r((cuv - acc_uv - V_dis) * 1e3, 1),
        "pack_V_at_COV_V": r(nS * cov, 2), "pack_V_at_CUV_V": r(nS * cuv, 2)},
       "TA = -10..60 °C (dải accuracy của B2 p.21)",
       "COV = 4.2504 V (code 84), CUV = 2.5300 V (code 50). Biên COV-charger chỉ 14 mV -> charger phải đạt ±0.5 % và balancing phải giữ chênh lệch cell < 10 mV ở cuối sạc; nếu không, chuyển COV lên code 85 (4.301 V) - quyết định mở D-03.")

# C-07 Current protections mapping
def band(mv, acc_mv):
    lo = (mv - acc_mv) / 1e3 / (Rs * (1 + TGT["R_sense_tol"]))
    hi = (mv + acc_mv) / 1e3 / (Rs * (1 - TGT["R_sense_tol"]))
    return [r(lo, 1), r(hi, 1)]


cur = {
    "OCC_nom_A": r(TGT["OCC_mV"] / 1e3 / Rs, 1), "OCC_band_A": band(TGT["OCC_mV"], oc_acc_2056),
    "OCD1_nom_A": r(TGT["OCD1_mV"] / 1e3 / Rs, 1), "OCD1_band_A": band(TGT["OCD1_mV"], oc_acc_56100),
    "OCD2_nom_A": r(TGT["OCD2_mV"] / 1e3 / Rs, 1), "OCD2_band_A": band(TGT["OCD2_mV"], oc_acc_56100),
    "SCD_nom_A": r(TGT["SCD_mV"] / 1e3 / Rs, 0),
    "SCD_band_A": [r(TGT["SCD_mV"] * (1 - scd_acc) / 1e3 / (Rs * 1.01), 0), r(TGT["SCD_mV"] * (1 + scd_acc) / 1e3 / (Rs * 0.99), 0)],
}
checks = {
    "OCD1_min_gt_load_peak(21.7A)": cur["OCD1_band_A"][0] > 21.7,
    "OCD2_max_lt_SCD_min": cur["OCD2_band_A"][1] < cur["SCD_band_A"][0],
    "SCD_max_lt_IDM": cur["SCD_band_A"][1] < IDM,
    "OCC_min_gt_charger+regen": cur["OCC_band_A"][0] > max(TGT["I_chg"], TGT["I_regen_max"]),
    "OCC_max_lt_2x8.4A": cur["OCC_band_A"][1] < nP * I_chg_max,
}
cur["checks"] = checks
record("C-07", "Ngưỡng OCC/OCD1/OCD2/SCD quy ra dòng pack (gồm accuracy AFE và dung sai shunt 1 %)",
       "I = V_th / R_sense ; band = (V_th ± acc)/(R_sense × (1 ± tol))",
       {"R_sense [mOhm]": Rs * 1e3, "OCC/OCD1/OCD2/SCD [mV]": [TGT["OCC_mV"], TGT["OCD1_mV"], TGT["OCD2_mV"], TGT["SCD_mV"]],
        "acc 20-56 mV / 56-100 mV [mV]": [oc_acc_2056, oc_acc_56100], "acc SCD [%]": scd_acc * 100,
        "I_load_peak motor ctrl [A]": 21.7},
       cur, "TA = -40..85 °C cho SCD; accuracy OC theo B2 p.22",
       "Các ngưỡng xếp tầng không chồng lấn: tải 21.7 A < OCD1 (27-33 A, 100 ms) < OCD2 (37-43 A, 20 ms) < SCD (84-116 A, 60 µs) < IDM 400 A. OCC 8-12 A > sạc 3 A và regen 5 A.")

# C-08 Protection FETs
fet = {
    "VDS_needed_DC_peak_V": [5 * nS, 10 * nS],
    "VGS_drive_max_V": 13, "VGS_abs_max_V": 20,
}
for ip in (10.0, 20.0):
    p = ip ** 2 * RDS_hot
    fet[f"{ip:g}A_1FET"] = {"P_W": r(p, 2), "Tj_degC": r(TGT["Ta_max"] + p * RthJA_fet, 0)}
    p2 = (ip / 2) ** 2 * RDS_hot
    fet[f"{ip:g}A_2FET_parallel"] = {"P_each_W": r(p2, 2), "Tj_degC": r(TGT["Ta_max"] + p2 * RthJA_fet, 0)}
record("C-08", "MOSFET bảo vệ CHG/DSG (high-side, back-to-back)",
       "VDS ≥ 5-10 V/cell [B2 p.69] ; P = I²·RDS,hot ; Tj = Ta + P·RθJA",
       {"RDS,hot [mOhm]": r(RDS_hot * 1e3, 2), "RθJA [°C/W]": RthJA_fet, "Ta [°C]": TGT["Ta_max"], "V_FETON_HI max [V]": 13},
       fet, "Mỗi vị trí CHG/DSG 1 FET (option 2 song song); dòng qua cả 2 FET nối tiếp",
       "CSD18540Q5B (60 V, VGS ±20 V) đạt: 20-40 V cần thiết, 13 V gate < 20 V. 1 FET/vị trí: 0.34 W @10 A (Tj ≈ 54 °C), 1.36 W @20 A (≈ 95 °C, chỉ ≤ 2 s). Giữ footprint FET song song DNP.")

# C-09 Predischarge
R_loop = nS * R_dc / nP + 2 * RDS_hot + Rs + R_wire
Vmax = nS * V_chg
I_inrush = Vmax / R_loop
I_pd = Vmax / TGT["R_PDSG"]
tau = TGT["R_PDSG"] * C_load
E = 0.5 * C_load * Vmax ** 2
record("C-09", "Inrush khi bật DSG vào tụ bulk của motor controller và predischarge",
       "I_inrush ≈ V/R_loop ; I_PDSG = V/R_PDSG ; τ = R·C ; E_R = ½·C·V²",
       {"C_load [uF]": C_load * 1e6, "V_pack [V]": Vmax, "R_loop [mOhm]": r(R_loop * 1e3, 1), "R_PDSG [Ohm]": TGT["R_PDSG"]},
       {"I_inrush_no_predischarge_A": r(I_inrush, 0), "I_PDSG_peak_A": r(I_pd, 3), "P_PDSG_peak_W": r(Vmax * I_pd, 1),
        "tau_ms": r(tau * 1e3, 1), "t_95pct_ms": r(3 * tau * 1e3, 0), "E_resistor_J": r(E, 3)},
       "Tụ tải rỗng, pack đầy 16.8 V; bỏ qua ESL",
       "Không predischarge -> inrush ≈ 300 A, vượt SCD -> pack tự cắt. Dùng PDSG (PFET + 47 Ω pulse-rated) ≥ 100 ms trước khi bật DSG.")

# C-10 Balancing
def ibal(rcb, v=V_chg):
    return v / (2 * TGT["R_C"] + rcb)


rcb_pmax = 2 * TGT["R_C"]  # maximises I^2*R_CB
p_die_cell = ibal(rcb_pmax) ** 2 * rcb_pmax
duty = 1 - 3 / n_slots
ah = TGT["imbalance_frac"] * nP * C_typ
record("C-10", "Cân bằng thụ động bằng FET nội BQ76952",
       "I_bal = V_cell/(2·R_C + R_CB) ; P_die = I²·R_CB ; t = ΔQ/(I_bal·duty)",
       {"R_C [Ohm]": TGT["R_C"], "R_CB min/typ/max [Ohm]": [R_CB_min, R_CB_typ, R_CB_max], "V_cell [V]": V_chg,
        "I_CB abs max [mA]": I_CB_abs * 1e3, "slots/loop": n_slots},
       {"I_bal_min_mA": r(ibal(R_CB_max) * 1e3, 1), "I_bal_typ_mA": r(ibal(R_CB_typ) * 1e3, 1), "I_bal_max_mA": r(ibal(R_CB_min) * 1e3, 1),
        "P_R_C_max_mW": r(ibal(R_CB_min) ** 2 * TGT["R_C"] * 1e3, 0), "P_die_per_cell_worst_W": r(p_die_cell, 3),
        "dT_die_2cells_K": r(2 * p_die_cell * RthJA_afe, 1), "duty_est": r(duty, 2),
        "t_balance_2pct_h": r(ah / (ibal(R_CB_typ) * duty), 1)},
       "Cân bằng tối đa 2 cell không kề nhau cùng lúc (4S: cell 1+3 hoặc 2+4)",
       "R_C = 20 Ω -> 49-76 mA (< 100 mA abs max). R_C ≥ 1206 (0.25 W). ΔT die ≈ 15 K khi cân bằng 2 cell. Cân bằng 2 % dung lượng mất ≈ 2.1 h -> đủ cho prototype; external balancing không cần.")

# C-11 Quiescent drain
days = lambda i: nP * C_typ / i / 24  # noqa: E731
record("C-11", "Dòng tĩnh của AFE và thời gian xả pack",
       "t = C_pack / I_q",
       {"I_NORMAL [uA]": I_norm * 1e6, "I_SLEEP [uA]": I_sleep * 1e6, "I_SHUTDOWN [uA]": I_shut * 1e6, "C_pack [Ah]": nP * C_typ},
       {"t_NORMAL_days": r(days(I_norm), 0), "t_SLEEP_days": r(days(I_sleep), 0), "t_SHUTDOWN_years": r(days(I_shut) / 365, 0)},
       "Chỉ AFE; host MCU (devkit) cấp nguồn riêng qua USB",
       "AFE không phải nguồn xả chính; host MCU thì có -> prototype cấp nguồn devkit qua USB, không lấy từ REG1. Lưu kho: dùng SHUTDOWN (khi đó self-discharge của cell chiếm ưu thế, con số năm chỉ mang tính so sánh).")

summary = {"targets": TGT, "derived": {"RDS_hot_mOhm": r(RDS_hot * 1e3, 2), "COV_V": r(cov, 4), "CUV_V": r(cuv, 4)},
           "calcs": results}
(DOCS / "data" / "calc_results.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")


def fmt(v):
    if isinstance(v, dict):
        return "; ".join(f"{k}: {fmt(x)}" for k, x in v.items())
    if isinstance(v, list):
        return " / ".join(fmt(x) for x in v)
    if isinstance(v, bool):
        return "PASS" if v else "FAIL"
    return f"{v:g}" if isinstance(v, float) else str(v)


out = ["# Design Calculations — 02_Battery_Management_System", "",
       "> **Tự động sinh** bởi `scripts/calc_bms.py` từ `data/input_data.csv`. Không sửa tay — sửa input/TGT rồi chạy lại.",
       "> Trạng thái mọi kết quả: **Calculated (script, bậc 1)**. Chưa mô phỏng, chưa đo.", "",
       "## Quy ước", "",
       "- `IN-xx`: dữ liệu đầu vào trong `data/input_data.csv` (nguồn, trang, điều kiện).",
       f"- RDS(on),hot của CSD18540Q5B = 2.2 mΩ × 1.55 = {RDS_hot*1e3:.2f} mΩ (B4 Fig. 8 @125 °C).",
       "- Giả định quan trọng: c_p cell = 0.9 J/(g·K) (IN-53, không có nguồn nhà sản xuất), dung sai CV charger ±0.5 % (TGT), dòng chia đều giữa 2 cell song song.",
       "", "## Design targets (TGT)", "", "| Tham số | Giá trị | Đơn vị | Ý nghĩa |", "|---|---|---|---|"]
for k, v in TGT.items():
    u, d = TGT_DESC[k]
    out.append(f"| `{k}` | {fmt(v)} | {u} | {d} |")
out.append("")
for cid, c in results.items():
    out += [f"## {cid} — {c['title']}", "", f"- **Công thức:** {c['formula']}", f"- **Điều kiện:** {c['condition']}",
            f"- **Trạng thái:** {c['status']}", "", "| Đầu vào | Giá trị |", "|---|---|"]
    out += [f"| {k} | {fmt(v)} |" for k, v in c["inputs"].items()]
    out += ["", "| Kết quả | Giá trị |", "|---|---|"]
    out += [f"| {k} | {fmt(v)} |" for k, v in c["outputs"].items()]
    out += ["", f"**Quyết định thiết kế:** {c['decision']}", ""]
(DOCS / "calculations.md").write_text("\n".join(out), encoding="utf-8")

# Figure: cell-voltage limit ladder (datasheet vs proposed thresholds)
try:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
    ink, ink2, grid = "#191919", "#666666", "#e6e6e6"
    c_ds, c_prop = "#257de0", "#f47230"
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.6), dpi=200)
    panels = [
        ("Đầu trên: sạc / COV", (4140, 4340), [
            ("Charger CV 4.200 V ±0.5 % (ASM)", V_chg, V_chg * TGT["V_charger_tol"], c_ds),
            (f"COV code {cov_code}: {cov:.4f} V ±15 mV", cov, acc_ov, c_prop),
            (f"COV code {cov_code + 1} (phương án): {(cov_code + 1) * step:.4f} V", (cov_code + 1) * step, acc_ov, "#bbbbbb"),
        ]),
        ("Đầu dưới: CUV / cut-off", (2460, 2600), [
            ("Cut-off datasheet 2.500 V", V_dis, 0, c_ds),
            (f"CUV code {cuv_code}: {cuv:.4f} V ±15 mV", cuv, acc_uv, c_prop),
        ]),
    ]
    for ax, (title, xl, rows) in zip(axes, panels):
        for i, (name, v, a, col) in enumerate(rows):
            y = len(rows) - 1 - i
            if a:
                ax.barh(y, 2 * a * 1e3, left=(v - a) * 1e3, height=0.36, color=col, alpha=0.35, lw=0)
            ax.plot([v * 1e3], [y], marker="o", ms=7, color=col, mec="white", mew=1.5)
            ax.text(xl[0] + 2, y + 0.3, name, va="bottom", fontsize=7.5, color=ink)
        ax.set_xlim(*xl)
        ax.set_ylim(-0.5, len(rows) - 0.1)
        ax.set_yticks([])
        ax.set_title(title, fontsize=9, loc="left", color=ink)
        ax.set_xlabel("Điện áp cell (mV)", color=ink2)
        ax.grid(True, axis="x", color=grid, lw=0.6)
        ax.set_axisbelow(True)
        for sp in ("top", "right", "left"):
            ax.spines[sp].set_visible(False)
        ax.spines["bottom"].set_color("#bbbbbb")
        ax.tick_params(colors=ink2, labelsize=8)
    margin = (cov - acc_ov - charger_cell_max) * 1e3
    axes[0].annotate("", xy=((cov - acc_ov) * 1e3, 1.0), xytext=(charger_cell_max * 1e3, 1.0),
                     arrowprops=dict(arrowstyle="<->", color=ink, lw=1))
    axes[0].text((cov - acc_ov + charger_cell_max) / 2 * 1e3, 0.72, f"biên {margin:.0f} mV", ha="center", fontsize=7.5, color=ink)
    fig.tight_layout()
    fig.savefig(DOCS / "images" / "fig_thresholds.png")
except ImportError:
    print("matplotlib missing - figure skipped")

print(json.dumps({k: v["outputs"] for k, v in results.items()}, ensure_ascii=False, indent=1))
