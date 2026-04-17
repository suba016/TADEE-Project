from flask import Flask, render_template, request
import math
import cmath
import os


app = Flask(__name__)

epsilon0 = 8.854e-12
rho = 0.7788  # GMR constant


# ------------------------------------
# 1. CONDUCTOR GEOMETRY
# -------------------------------

def get_layers(N):
    layer_map = {
        1: 1,
        7: 2,
        19: 3,
        37: 4,
        61: 5,
        91: 6
    }
    return layer_map.get(N, 0)
    
def get_conductor_diameter(strand_dia, N):
    """
    Uses fixed layer mapping 
    """
    k = get_layers(N)

    D_cond = strand_dia * (2*k - 1)

    return D_cond, k



def get_bundle_distances(n, db):
    """
    Returns list of mutual distances depending on bundle type
    """
    if n == 1:
        return []

    if n == 2:
        return [db]

    if n == 3:
        return [db, db]

    if n == 4:
        return [db, db, db*math.sqrt(2)]
    

# -------------------------------
# 2. BUNDLE GMR/SGMD
# ------------------------------


def get_bundle_radius(r, n, db):
    if n == 1:
        return r

    distances = get_bundle_distances(n, db)

    product = r
    for d in distances:
        product *= d

    return product ** (1 / n)


# -------------------------------
# 3. GMD (PHASE SPACING)
# -------------------------------
def get_gmd(system, spacing, dab, dbc, dca):
    if system == "Symmetrical":
        return spacing

    #FOR UNSYMMETRICAL, USE GMD FORMULA
    return (dab * dbc * dca) ** (1 / 3)


# -------------------------------
# 4. MAIN CALCULATION 
# -------------------------------
@app.route("/")
def home():
    return render_template("index.html")


@app.route("/calculate", methods=["POST"])
def calculate():

    # ---------------- INPUTS ----------------
    system = request.form["systemType"]
   
    diameter = float(request.form["diameter"])

    
    bundle_n = int(request.form.get("bundleCount", 1))
    db = float(request.form.get("bundleSpacing") or 1)

    spacing = float(request.form.get("spacing") or 1)

    dab = float(request.form.get("dab") or 1)
    dbc = float(request.form.get("dbc") or 1)
    dca = float(request.form.get("dca") or 1)


    # ---------------- STEP 1: CONDUCTOR ----------------
    
    strand_dia = diameter / 1000  # mm → m
    N = int(request.form["strands"])

    D_cond, k = get_conductor_diameter(strand_dia, N)

    r = D_cond / 2
    r_prime = 0.7788 * r

    # ---------------- STEP 2: BUNDLE ----------------
    Ds_eq = get_bundle_radius(r_prime, bundle_n, db)
    r_eq  = get_bundle_radius(r, bundle_n, db)


    # ---------------- STEP 3: GMD ----------------
    Dm = get_gmd(system, spacing, dab, dbc, dca)

    if Dm <= 0 or Ds_eq <= 0:
        return "Invalid geometry values"

    # ---------------- STEP 4: L & C ----------------
    L_per_m = 2e-7 * math.log(Dm / Ds_eq)
    L_per_km = L_per_m * 1000

    C_per_m = (2 * math.pi * epsilon0) / math.log(Dm / r_eq)
    C_per_km = C_per_m * 1000

    


    # ---------------- STEP 5: TOTAL LINE VALUES ----------------

    length = float(request.form["length"])   # km
    f = float(request.form.get("frequency") or 50)

    # resistance entered in ohm/km
    R_per_km = float(request.form["resistance"])

    # total values
    L_total = L_per_km * length
    C_total = C_per_km * length
    R_total = R_per_km * length

    # reactances
    X_L = 2 * math.pi * f * L_total

    if C_total > 0:
        X_C = 1 / (2 * math.pi * f * C_total)
    else:
        X_C = 0

    # series impedance
    Z_mag = math.sqrt(R_total**2 + X_L**2)



    #ABCD PARAMETERS

    model = request.form["lineModel"]

    Z = complex(R_total, X_L)

    omega = 2 * math.pi * f
    Y = complex(0, omega * C_total)

    # ABCD
    if model == "Short Line":
        A = 1
        B = Z
        C = 0
        D = 1

    elif model == "Nominal Pi":
        A = 1 + (Y * Z) / 2
        B = Z
        C = Y * (1 + (Y * Z) / 4)
        D = A

    else:   # Distributed
        gamma = cmath.sqrt(Y * Z)
        Zc = cmath.sqrt(Z / Y)

        A = cmath.cosh(gamma)
        B = Zc * cmath.sinh(gamma)
        C = (1 / Zc) * cmath.sinh(gamma)
        D = A



    #sending in voltage and current


    # ---------------- RECEIVING END VALUES ----------------

    power_value = float(request.form["power"])
    power_unit = request.form["powerUnit"]
    pf = float(request.form["pf"])
    pf_type = request.form["pfType"]

    voltage_value = float(request.form["voltage"])
    voltage_unit = request.form["voltageUnit"]

    # Convert Power to Watts
    if power_unit == "W":
        P = power_value
    elif power_unit == "kW":
        P = power_value * 1000
    else:   # MW
        P = power_value * 1e6

    # Convert Voltage to Volts
    if voltage_unit == "V":
        V_LL = voltage_value
    else:   # kV
        V_LL = voltage_value * 1000



    # RECEIVING END phase voltage
    Vr = V_LL / math.sqrt(3)

    # receiving current magnitude
    Ir_mag = P / (math.sqrt(3) * V_LL * pf)

    phi = math.acos(pf)

    # lagging / leading
    if pf_type == "Lagging":
        Ir = cmath.rect(Ir_mag, -phi)
    else:
        Ir = cmath.rect(Ir_mag, phi)

    Vr_complex = complex(Vr, 0)

    # ---------------- SENDING END ----------------

    Vs = A * Vr_complex + B * Ir
    Is = C * Vr_complex + D * Ir

    # Convert sending phase voltage to line voltage
    Vs_LL = abs(Vs) * math.sqrt(3)      # volts

    # Convert to kV for display
    Vs_kV = Vs_LL / 1000

    # Current magnitude
    Is_mag = abs(Is)
    Ir_mag = abs(Ir)



    Vr_LL = V_LL / 1000  # convert to kV for regulation calculation
    # 1 Voltage Regulation
    regulation = ((Vs_kV - Vr_LL) / Vr_LL) * 100

    # 2 Power Loss (W)
    P_loss = 3 * (Is_mag ** 2) * R_total
    P_loss_MW = P_loss / 1e6

    # 3 Efficiency
    P_out = P   # already watts
    efficiency = (P_out / (P_out + P_loss)) * 100

    # 4 Charging Current
    Ic = abs(C * Vr_complex)

    # 5 Surge Impedance
    Zs = math.sqrt(L_per_m / C_per_m)

    # 6 SIL
    SIL = (V_LL ** 2) / Zs      # watts
    SIL_MW = SIL / 1e6


    # ---------------- OUTPUT ----------------
    return render_template(
    "results.html",

    L_per_km="{:.6e}".format(L_per_km),
    C_per_km="{:.6e}".format(C_per_km),

    R_total="{:.6f}".format(R_total),
    X_L="{:.6f}".format(X_L),
    X_C="{:.6f}".format(X_C),
    Z_mag="{:.6f}".format(Z_mag),
    A=f"{A.real:.6f} + j{A.imag:.6f}",
    B=f"{B.real:.6f} + j{B.imag:.6f}",
    C=f"{C.real:.6f} + j{C.imag:.6f}",
    D=f"{D.real:.6f} + j{D.imag:.6f}",
    Vs_kV = "{:.6f}".format(Vs_kV),
    Is_mag = "{:.6f}".format(Is_mag),
    Ir_mag = "{:.6f}".format(Ir_mag),
    regulation="{:.6f}".format(regulation),
    P_loss_MW="{:.6f}".format(P_loss_MW),
    efficiency="{:.6f}".format(efficiency),
    Ic="{:.6f}".format(Ic),
    Zs="{:.6f}".format(Zs),
    SIL_MW="{:.6f}".format(SIL_MW)


)
    


if __name__ == "__main__":
    app.run(debug=True)


import os

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)