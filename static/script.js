// Page navigation
function goToInput() {
    document.getElementById("homePage").style.display = "none";
    document.getElementById("inputPage").style.display = "block";
}

function goToHome() {
    document.getElementById("inputPage").style.display = "none";
    document.getElementById("homePage").style.display = "block";
}

// Show spacing based on system type
function toggleSpacing() {
    let type = document.getElementById("systemType").value;

    if (type === "Unsymmetrical") {
        document.getElementById("symSpacing").style.display = "none";
        document.getElementById("unsymSpacing").style.display = "block";
    } else {
        document.getElementById("symSpacing").style.display = "block";
        document.getElementById("unsymSpacing").style.display = "none";
    }
}

// Show bundle spacing only if bundle > 1
function toggleBundle() {
    let count = document.getElementById("bundleCount").value;

    if (count == "1") {
        document.getElementById("bundleSpacingDiv").style.display = "none";
    } else {
        document.getElementById("bundleSpacingDiv").style.display = "block";
    }
}

function validatePower() {

    let power = parseFloat(document.getElementById("power").value);

    if (power <= 0 || isNaN(power)) {
        document.getElementById("powerAlert").style.display = "block";
    } else {
        document.getElementById("powerAlert").style.display = "none";
    }
}

function validateLength() {
    
    let raw = document.getElementById("length").value;
    let L = parseFloat(document.getElementById("length").value);

    let alertBox = document.getElementById("lengthAlert");
    let suggestBox = document.getElementById("modelSuggestion");

    // If empty input   
    if (raw.trim() === "") {
        alertBox.style.display = "none";
        suggestBox.style.display = "none";
        return;
    }

    if (L <= 0) {

        alertBox.innerText = "⚠ Length must be greater than 0";
        alertBox.style.display = "block";

        suggestBox.style.display = "none";
    }

    else {

        alertBox.style.display = "none";

        if (L < 80) {
            suggestBox.innerText = "💡 Suggested Model: Short Line";
        }

        else if (L <= 250) {
            suggestBox.innerText = "💡 Suggested Model: Nominal Pi";
        }

        else if (L > 250) {
            suggestBox.innerText = "💡 Suggested Model: Distributed";
        }

        suggestBox.style.display = "block";
    }
}

function validatePF() {

    let raw = document.getElementById("pf").value;
    let pf = parseFloat(raw);

    let alertBox = document.getElementById("pfAlert");

    // empty input
    if (raw.trim() === "") {
        alertBox.style.display = "none";
        return;
    }

    // invalid condition
    if (isNaN(pf) || pf <= 0 || pf > 1) {

        alertBox.innerText = "⚠ Power factor must satisfy 0 < PF ≤ 1";
        alertBox.style.display = "block";
    }

    else {
        alertBox.style.display = "none";
    }
}


function validateVoltage() {

    let raw = document.getElementById("voltage").value;
    let V = parseFloat(raw);
    let unit = document.getElementById("voltageUnit").value;

    let alertBox = document.getElementById("voltageAlert");
    let suggestBox = document.getElementById("voltageSuggest");

    // empty input
    if (raw.trim() === "") {
        alertBox.style.display = "none";
        suggestBox.style.display = "none";
        return;
    }

    // show suggestions
    suggestBox.innerText =
        "💡 Standard values: 11, 33, 66, 110, 132, 220, 400, 765 kV";
    suggestBox.style.display = "block";

    if (isNaN(V)) {
        alertBox.style.display = "none";
        return;
    }

    // convert to kV if entered in volts
    let VkV = (unit === "V") ? V / 1000 : V;

    // single combined warning
    if (VkV <= 0 || VkV > 765) {
        alertBox.innerText =
            "⚠ Voltage must satisfy 0 < V ≤ 765 kV";
        alertBox.style.display = "block";
    }

    else {
        alertBox.style.display = "none";
    }
}

function validateSpacing() {

    let raw = document.getElementById("spacing").value;
    let D = parseFloat(raw);

    let alertBox = document.getElementById("spacingAlert");

    // empty box
    if (raw.trim() === "") {
        alertBox.style.display = "none";
        return;
    }

    // invalid
    if (isNaN(D) || D <= 0) {
        alertBox.innerText =
            "⚠ Spacing must be greater than 0";
        alertBox.style.display = "block";
    }

    else {
        alertBox.style.display = "none";
    }
}

function validateUnsym(inputId, alertId, name) {

    let raw = document.getElementById(inputId).value;
    let value = parseFloat(raw);

    let alertBox = document.getElementById(alertId);

    // empty
    if (raw.trim() === "") {
        alertBox.style.display = "none";
        return;
    }

    // invalid
    if (isNaN(value) || value <= 0) {
        alertBox.innerText =
            "⚠ " + name + " must be greater than 0";
        alertBox.style.display = "block";
    }

    else {
        alertBox.style.display = "none";
    }
}

function validateDiameter() {

    let raw = document.getElementById("diameter").value;
    let d = parseFloat(raw);

    let alertBox = document.getElementById("diameterAlert");

    // empty
    if (raw.trim() === "") {
        alertBox.style.display = "none";
        return;
    }

    // invalid
    if (isNaN(d) || d <= 0) {
        alertBox.innerText =
            "⚠ Diameter must be greater than 0";
        alertBox.style.display = "block";
    }

    else {
        alertBox.style.display = "none";
    }
}

function validateResistance() {

    let raw = document.getElementById("resistance").value;
    let R = parseFloat(raw);

    let alertBox = document.getElementById("resistanceAlert");

    // empty
    if (raw.trim() === "") {
        alertBox.style.display = "none";
        return;
    }

    // invalid
    if (isNaN(R) || R < 0) {
        alertBox.innerText =
            "⚠ Resistance must be a positive value";
        alertBox.style.display = "block";
    }

    else {
        alertBox.style.display = "none";
    }
}