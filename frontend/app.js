const API_BASE = "http://localhost:8000/api/v1";

const map = L.map("map").setView([43.3, 5.37], 12);

L.tileLayer("https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png", {
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OSM</a>',
    subdomains: "abcd",
    maxZoom: 19,
}).addTo(map);

let markers = [];
let poiData = [];

function clearMarkers() {
    markers.forEach((m) => map.removeLayer(m));
    markers = [];
}

function addMarkers(pois) {
    const customIcon = L.divIcon({
        className: "custom-marker",
        html: '<div style="background:#e94560;width:12px;height:12px;border-radius:50%;border:2px solid white;"></div>',
        iconSize: [12, 12],
        iconAnchor: [6, 6],
    });

    pois.forEach((p) => {
        const marker = L.marker([p.latitude, p.longitude], { icon: customIcon })
            .addTo(map)
            .bindPopup(
                `<strong>${p.name}</strong><br/>${p.description || ""}<br/><em>${p.category}</em>`
            );
        markers.push(marker);
    });
}

function updateSidebar(pois) {
    const list = document.getElementById("poiList");
    document.getElementById("poiCount").textContent = `${pois.length} points`;

    list.innerHTML = pois
        .map(
            (p) =>
                `<li data-lat="${p.latitude}" data-lon="${p.longitude}">
                    <h4>${p.name}</h4>
                    <p>${p.description || ""}</p>
                    <span>${p.category}</span>
                </li>`
        )
        .join("");

    list.querySelectorAll("li").forEach((li) => {
        li.addEventListener("click", () => {
            const lat = parseFloat(li.dataset.lat);
            const lon = parseFloat(li.dataset.lon);
            map.setView([lat, lon], 15);
        });
    });
}

async function loadPOIs(category = "") {
    try {
        const url = category
            ? `${API_BASE}/pois?category=${encodeURIComponent(category)}&limit=200`
            : `${API_BASE}/pois?limit=200`;
        const resp = await fetch(url);
        const data = await resp.json();
        poiData = data;
        clearMarkers();
        addMarkers(data);
        updateSidebar(data);
    } catch (err) {
        document.getElementById("poiCount").textContent = "Erreur de connexion";
        console.error("API Error:", err);
    }
}

async function searchHere() {
    const center = map.getCenter();
    const url = `${API_BASE}/pois/search?lat=${center.lat}&lon=${center.lng}&radius_km=10`;

    try {
        const resp = await fetch(url);
        const data = await resp.json();
        poiData = data;
        clearMarkers();
        addMarkers(data);
        updateSidebar(data);
    } catch (err) {
        console.error("Search Error:", err);
    }
}

document.getElementById("category").addEventListener("change", (e) => {
    loadPOIs(e.target.value);
});

document.getElementById("btnSearch").addEventListener("click", searchHere);

document.getElementById("btnReset").addEventListener("click", () => {
    document.getElementById("category").value = "";
    loadPOIs();
});

loadPOIs();
