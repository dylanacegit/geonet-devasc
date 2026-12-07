"use strict";
const $ = (id) => document.getElementById(id);
const demoMode = document.body.dataset.mode === "demo";
let map = null;
let marker = null;
function status(id, message, error = false) {
  $(id).textContent = message;
  $(id).dataset.error = String(error);
}
async function post(path, payload = {}) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 90000);
  try {
    const response = await fetch(path, {method:"POST", credentials:"same-origin",
      headers:{"Content-Type":"application/json", "X-CSRF-Token":document.querySelector('meta[name="csrf-token"]').content},
      body:JSON.stringify(payload), signal:controller.signal});
    const data = await response.json().catch(() => ({error:"The server returned an unreadable response."}));
    if (!response.ok) throw new Error(data.error || "The request failed.");
    return data;
  } catch (error) {
    if (error.name === "AbortError") throw new Error("The request timed out. Check the destination before retrying a notification.");
    if (error instanceof TypeError) throw new Error("Cannot reach the local server. Check that GeoNet is running.");
    throw error;
  } finally { clearTimeout(timer); }
}
function clearResult() {
  $("result-ip").textContent = "No address selected";
  $("ip-version").textContent = "Awaiting lookup";
  document.querySelectorAll("[data-field]").forEach(node => {node.textContent = "—";});
  $("notify-button").disabled = true;
  $("export-button").disabled = true;
  $("notify-preview").hidden = true;
  $("notify-preview").textContent = "";
  if (marker && map) {map.removeLayer(marker); marker = null;}
  status("notify-status", "");
  status("map-status", "Run a lookup to place a marker. IP location is not a verified physical address.");
}
if (window.L) {
  map = L.map("map").setView([15, 15], 2);
  L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom:19, attribution:'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
  }).on("tileerror", () => status("map-status", "Map tiles could not load. Available coordinates remain in the address details.", true)).addTo(map);
} else { status("map-status", "The mapping library could not load. Lookup details remain available.", true); }
$("lookup-form").addEventListener("submit", async event => {
  event.preventDefault(); clearResult();
  $("lookup-button").disabled = true; $("ip").disabled = true;
  status("lookup-status", "Looking up the public address…");
  try {
    const result = await post("/api/lookup", {ip:$("ip").value.trim()});
    $("result-ip").textContent = result.ip; $("ip-version").textContent = result.version;
    document.querySelectorAll("[data-field]").forEach(node => {node.textContent = result[node.dataset.field] ?? "Unavailable";});
    if (map && result.latitude !== null && result.longitude !== null) {
      const popup = document.createElement("span"); popup.textContent = `${result.ip} · Approximate location`;
      marker = L.marker([result.latitude, result.longitude]).addTo(map).bindPopup(popup);
      map.setView([result.latitude, result.longitude], 8);
      status("map-status", result.simulated ? "Synthetic demo coordinates; not the actual location of this IP." : "Coordinates supplied by ipapi.co. This is an approximate location.");
    } else status("map-status", map ? "The provider did not return complete coordinates; no marker is shown." : "Map unavailable. Refer to the coordinate values in the address details.");
    $("notify-button").disabled = $("notify-button").dataset.configured !== "true";
    $("export-button").disabled = false;
    status("lookup-status", `Lookup complete. Source: ${result.source}.`);
  } catch (error) { status("lookup-status", error.message, true); }
  finally { $("lookup-button").disabled = false; $("ip").disabled = false; }
});
$("notify-button").addEventListener("click", async () => {
  $("notify-button").disabled = true;
  $("lookup-button").disabled = true; $("ip").disabled = true;
  status("notify-status", demoMode ? "Preparing a local preview." : "Sending the displayed summary.");
  try {
    const result = await post("/api/notify");
    status("notify-status", result.simulated ? "Demo preview only. No message was sent." : "Summary sent to the configured Webex space.");
    if (result.simulated) { $("notify-preview").textContent = result.preview; $("notify-preview").hidden = false; }
  }
  catch (error) {status("notify-status", error.message, true);}
  finally { $("notify-button").disabled = false; $("lookup-button").disabled = false; $("ip").disabled = false; }
});
$("device-button").addEventListener("click", async () => {
  $("device-button").disabled = true;
  $("interfaces").replaceChildren();
  status("device-status", demoMode ? "Loading synthetic interface data." : "Connecting to the authorized sandbox.");
  try {
    const result = await post("/api/device");
    result.interfaces.forEach(item => {
      const row = document.createElement("tr");
      ["name","description","enabled","admin_status","oper_status"].forEach(key => {
        const cell = document.createElement("td"); cell.textContent = item[key] ?? "Unavailable"; row.appendChild(cell);
      }); $("interfaces").appendChild(row);
    });
    status("device-status", result.simulated ? `${result.interfaces.length} sample interfaces loaded. No NETCONF connection was made.` : `${result.interfaces.length} interfaces retrieved. NETCONF get; no configuration changes.`);
    if (!result.interfaces.length) status("device-status", "The device returned no interface entries for the supported model.");
  } catch (error) { status("device-status", error.message, true); }
  finally { $("device-button").disabled = false; }
});
$("export-button").addEventListener("click", () => { window.location.assign("/api/export"); });
