const BACKEND_URL = "http://localhost:8000";

let isScanning = false;

function openFilePicker() {
    const input = document.getElementById("scanFile");
    input.click();

    input.onchange = () => {
        const file = input.files[0];
        document.getElementById("fileName").innerText =
            file ? "Selected: " + file.name : "";
    };
}

async function scanSelectedFile() {
    if (isScanning) return;

    const input = document.getElementById("scanFile");
    const file = input.files[0];

    if (!file) {
        alert("Please select an image file.");
        return;
    }

    isScanning = true;

    const formData = new FormData();
    formData.append("file", file);

    try {
        const response = await fetch(`${BACKEND_URL}/scan-file`, {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        document.getElementById("scanResultBox").style.display = "block";
        document.getElementById("scanStatus").innerText = data.status || "N/A";

        // Show detected objects
        if (data.masked_objects && data.masked_objects.length > 0) {
            document.getElementById("scanObjects").innerText =
                data.masked_objects.join(", ");
        } else {
            document.getElementById("scanObjects").innerText = "None";
        }

        // Show masked image
        if (data.masked_image) {
            document.getElementById("maskedPreview").src =
                "data:image/png;base64," + data.masked_image;
        }

    } catch {
        alert("File scan backend not running.");
    }

    isScanning = false;
}

function clearScan() {
    document.getElementById("scanFile").value = "";
    document.getElementById("fileName").innerText = "";
    document.getElementById("scanResultBox").style.display = "none";

    const preview = document.getElementById("maskedPreview");
    if (preview) preview.src = "";
}