// ================= CHART =================
new Chart(document.getElementById("crimeChart"), {
  type: "bar",
  data: {
    labels: window.labels,
    datasets: [{
      label: "Crime Frequency",
      data: window.values,
      backgroundColor: [
        "#ff3b3b",
        "#38bdf8",
        "#22c55e",
        "#f59e0b",
        "#8b5cf6"
      ]
    }]
  }
});

// ================= RISK BADGE =================
const confidence = window.confidence;
const badge = document.getElementById("riskBadge");

if (badge) {
  if (confidence < 50) {
    badge.innerText = "LOW RISK";
  } else if (confidence < 80) {
    badge.innerText = "MEDIUM RISK";
  } else {
    badge.innerText = "HIGH RISK";
  }
}

// ================= FORM VALIDATION =================
const monthInput = document.getElementById("month");
const dayInput = document.getElementById("day");

function updateDayLimit() {
  let month = parseInt(monthInput.value);
  let maxDays = 31;

  if ([4, 6, 9, 11].includes(month)) {
    maxDays = 30;
  } else if (month === 2) {
    maxDays = 29;
  }

  dayInput.max = maxDays;

  if (parseInt(dayInput.value) > maxDays) {
    dayInput.value = maxDays;
  }
}

if (monthInput) {
  monthInput.addEventListener("input", updateDayLimit);
}

// ================= LIVE NEWS =================
const API_KEY = "PASTE_YOUR_API_KEY_HERE";

async function loadCrimeNews() {
  const slider = document.getElementById("newsSlider");

  try {
    const response = await fetch(
      `https://gnews.io/api/v4/search?q=Chicago crime&lang=en&country=us&max=10&apikey=${API_KEY}`
    );

    const data = await response.json();
    console.log(data);

    const articles = data.articles;

    if (!articles || articles.length === 0) {
      slider.innerHTML = `
        <div class="news-item">
          <h3 style="color:white;">No latest crime news available currently.</h3>
        </div>
      `;
      return;
    }

    let index = 0;

    function showNews() {
      const article = articles[index];

      slider.innerHTML = `
        <div class="news-item">
          <img src="${article.image || 'https://images.unsplash.com/photo-1504711434969-e33886168f5c?q=80&w=1200&auto=format&fit=crop'}" class="news-image">
          <h3>${article.title}</h3>
          <p>${article.description || "Chicago crime update"}</p>
        </div>
      `;

      index = (index + 1) % articles.length;
    }

    showNews();
    setInterval(showNews, 5000);

  } catch (error) {
    console.log(error);
    slider.innerHTML = `
      <div class="news-item">Failed to load live news.</div>
    `;
  }
}

loadCrimeNews();

// ================= MAP FUNCTIONS =================
function showHeatmap() {

    const msg =
        document.getElementById("mapMessage");

    msg.style.display = "block";

    msg.innerHTML =
        "Run crime analysis to view prediction map.";

    document.getElementById("crimeFrame").src =
        "/static/crime_hotspot_map.html?" +
        new Date().getTime();
}   

function showPredictionMap() {

    // prediction not available

    if (!window.predictionAvailable) {

        const msg =
            document.getElementById("mapMessage");

        msg.style.display = "block";

        msg.innerHTML =
            "⚠ First run crime analysis to view prediction map.";

        alert(
            "Please run crime analysis first."
        );

        return;
    }

    // show prediction map

    hideMapMessage();

    document.getElementById("crimeFrame").src =
        "/static/prediction_map.html?" +
        new Date().getTime();
}

function hideMapMessage() {
  const msg = document.getElementById("mapMessage");
  if (msg) {
    msg.style.display = "none";
  }
}

// ================= MAP CLICK AUTO PREDICTION =================
setTimeout(() => {
  const iframe = document.getElementById("crimeFrame");

  iframe.onload = function () {
    const iframeDocument = iframe.contentWindow.document;

    iframe.contentWindow.map.on("click", async function (e) {
      const latitude = e.latlng.lat;
      const longitude = e.latlng.lng;

      try {
        const response = await fetch("/map_predict", {
          method: "POST",
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify({
            latitude: latitude,
            longitude: longitude
          })
        });

        const data = await response.json();

        if (data.error) {
          alert(data.error);
          return;
        }

        iframe.src = "/static/prediction_map.html?" + new Date().getTime();

        const box = document.getElementById("mapPredictionBox");
        box.style.display = "block";

        document.getElementById("mapCrimeText").innerHTML =
          "Predicted Crime: " + data.crime;

        document.getElementById("mapConfidence").innerHTML =
          "Confidence: " + data.confidence + "%";

        document.getElementById("mapDistrict").innerHTML =
          "District: " + data.district;

      } catch (error) {
        console.log(error);
        alert("Prediction failed");
      }
    });
  };
}, 2000);

// ======================================================
// COMPLETE INPUT VALIDATION
// ======================================================

const form = document.getElementById("predictionForm");

const monthField = document.getElementById("month");
const dayField = document.getElementById("day");
const hourField = document.getElementById("hour");

const latitudeField = document.getElementById("latitude");
const longitudeField = document.getElementById("longitude");

const monthError = document.getElementById("monthError");
const dayError = document.getElementById("dayError");
const hourError = document.getElementById("hourError");

const latitudeError =
    document.getElementById("latitudeError");

const longitudeError =
    document.getElementById("longitudeError");

// ======================================================
// MONTH VALIDATION
// ======================================================

function validateMonth() {

    const value = parseInt(monthField.value);

    if (isNaN(value) || value < 1 || value > 12) {

        monthError.style.display = "block";

        monthField.style.border =
            "2px solid red";

        monthField.style.boxShadow =
            "0 0 10px red";

        return false;
    }

    monthError.style.display = "none";

    monthField.style.border =
        "1px solid #334155";

    monthField.style.boxShadow =
        "none";

    return true;
}

monthField.addEventListener(
    "input",
    validateMonth
);

// ======================================================
// DAY VALIDATION
// ======================================================

function validateDay() {

    const value = parseInt(dayField.value);

    const month = parseInt(monthField.value);

    let maxDays = 31;

    if ([4, 6, 9, 11].includes(month)) {
        maxDays = 30;
    }

    else if (month === 2) {
        maxDays = 29;
    }

    if (
        isNaN(value) ||
        value < 1 ||
        value > maxDays
    ) {

        dayError.style.display = "block";

        dayField.style.border =
            "2px solid red";

        dayField.style.boxShadow =
            "0 0 10px red";

        return false;
    }

    dayError.style.display = "none";

    dayField.style.border =
        "1px solid #334155";

    dayField.style.boxShadow =
        "none";

    return true;
}

dayField.addEventListener(
    "input",
    validateDay
);

// ======================================================
// HOUR VALIDATION
// ======================================================

function validateHour() {

    const value = parseInt(hourField.value);

    if (
        isNaN(value) ||
        value < 0 ||
        value > 23
    ) {

        hourError.style.display = "block";

        hourField.style.border =
            "2px solid red";

        hourField.style.boxShadow =
            "0 0 10px red";

        return false;
    }

    hourError.style.display = "none";

    hourField.style.border =
        "1px solid #334155";

    hourField.style.boxShadow =
        "none";

    return true;
}

hourField.addEventListener(
    "input",
    validateHour
);

// ======================================================
// LATITUDE VALIDATION
// ======================================================

function validateLatitude() {

    const value =
        parseFloat(latitudeField.value);

    if (
        isNaN(value) ||
        value < 41.6 ||
        value > 42.05
    ) {

        latitudeError.style.display = "block";

        latitudeField.style.border =
            "2px solid red";

        latitudeField.style.boxShadow =
            "0 0 10px red";

        return false;
    }

    latitudeError.style.display = "none";

    latitudeField.style.border =
        "1px solid #334155";

    latitudeField.style.boxShadow =
        "none";

    return true;
}

latitudeField.addEventListener(
    "input",
    validateLatitude
);

// ======================================================
// LONGITUDE VALIDATION
// ======================================================

function validateLongitude() {

    const value =
        parseFloat(longitudeField.value);

    if (
        isNaN(value) ||
        value < -87.94 ||
        value > -87.50
    ) {

        longitudeError.style.display = "block";

        longitudeField.style.border =
            "2px solid red";

        longitudeField.style.boxShadow =
            "0 0 10px red";

        return false;
    }

    longitudeError.style.display = "none";

    longitudeField.style.border =
        "1px solid #334155";

    longitudeField.style.boxShadow =
        "none";

    return true;
}

longitudeField.addEventListener(
    "input",
    validateLongitude
);

// ======================================================
// FINAL FORM SUBMIT VALIDATION
// ======================================================

form.addEventListener("submit", function(e) {

    const monthValid =
        validateMonth();

    const dayValid =
        validateDay();

    const hourValid =
        validateHour();

    const latitudeValid =
        validateLatitude();

    const longitudeValid =
        validateLongitude();

    if (
        !monthValid ||
        !dayValid ||
        !hourValid ||
        !latitudeValid ||
        !longitudeValid
    ) {

        e.preventDefault();

        alert(
            "Please correct invalid input values."
        );
    }
});