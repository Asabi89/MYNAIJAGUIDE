// Browse-by-city customizes the grid based on timezone and a lightweight nearby banner.
(function () {
  var timezoneCountry = {
    "Africa/Lagos": "Nigeria",
    "Africa/Accra": "Ghana",
    "Africa/Nairobi": "Kenya",
    "Africa/Johannesburg": "South Africa",
    "Africa/Cairo": "Egypt",
    "Africa/Casablanca": "Morocco",
    "Africa/Algiers": "Algeria",
    "Africa/Douala": "Cameroon",
    "Africa/Kinshasa": "DR Congo",
    "Africa/Dar_es_Salaam": "Tanzania",
    "Africa/Kampala": "Uganda",
    "Africa/Addis_Ababa": "Ethiopia",
    "Africa/Khartoum": "Sudan",
    "Africa/Luanda": "Angola",
    "Africa/Maputo": "Mozambique",
    "Africa/Lusaka": "Zambia",
    "Africa/Harare": "Zimbabwe",
    "Africa/Windhoek": "Namibia",
    "Africa/Libreville": "Gabon",
    "Africa/Niamey": "Niger",
    "Africa/Dakar": "Senegal",
    "Africa/Bamako": "Mali",
    "Africa/Conakry": "Guinea",
    "Africa/Abidjan": "Ivory Coast",
    "Africa/Freetown": "Sierra Leone",
    "Africa/Monrovia": "Liberia",
    "Africa/Lome": "Togo",
    "Africa/Porto-Novo": "Benin",
    "Africa/Ouagadougou": "Burkina Faso",
    "Africa/Banjul": "Gambia",
    "Africa/Nouakchott": "Mauritania",
    "Africa/Tripoli": "Libya",
    "Africa/Tunis": "Tunisia",
    "Africa/Kigali": "Rwanda",
    "Africa/Bujumbura": "Burundi",
    "Africa/Mogadishu": "Somalia",
    "Africa/Juba": "South Sudan",
    "Africa/Asmara": "Eritrea",
    "Africa/Djibouti": "Djibouti",
    "Africa/Malabo": "Equatorial Guinea",
    "Africa/Brazzaville": "Congo",
    "Africa/Bangui": "Central African Republic",
    "Africa/Ndjamena": "Chad",
    "Europe/London": "United Kingdom",
    "Europe/Paris": "France",
    "Europe/Berlin": "Germany",
    "Europe/Madrid": "Spain",
    "Europe/Rome": "Italy",
    "Europe/Amsterdam": "Netherlands",
    "Europe/Brussels": "Belgium",
    "Europe/Zurich": "Switzerland",
    "Europe/Stockholm": "Sweden",
    "Europe/Oslo": "Norway",
    "Europe/Dublin": "Ireland",
    "Europe/Lisbon": "Portugal",
    "America/New_York": "United States",
    "America/Chicago": "United States",
    "America/Denver": "United States",
    "America/Los_Angeles": "United States",
    "America/Toronto": "Canada",
    "America/Vancouver": "Canada",
    "America/Mexico_City": "Mexico",
    "America/Sao_Paulo": "Brazil",
    "America/Argentina/Buenos_Aires": "Argentina",
    "Asia/Dubai": "United Arab Emirates",
    "Asia/Riyadh": "Saudi Arabia",
    "Asia/Kolkata": "India",
    "Asia/Shanghai": "China",
    "Asia/Tokyo": "Japan",
    "Asia/Seoul": "South Korea",
    "Asia/Singapore": "Singapore",
    "Asia/Kuala_Lumpur": "Malaysia",
    "Australia/Sydney": "Australia",
    "Pacific/Auckland": "New Zealand",
  };

  var detectedCountry = "Nigeria";
  try {
    var timezone = Intl.DateTimeFormat().resolvedOptions().timeZone;
    if (timezoneCountry[timezone]) {
      detectedCountry = timezoneCountry[timezone];
    }
  } catch (error) {
    // Keep the default when timezone lookup fails.
  }

  var countryLabel = document.getElementById("user-country");
  if (countryLabel) {
    countryLabel.textContent = detectedCountry;
  }

  var grid = document.getElementById("city-grid");
  if (!grid) {
    return;
  }

  if (detectedCountry !== "Nigeria") {
    fetch("/api/cities/?country=" + encodeURIComponent(detectedCountry))
      .then(function (response) {
        return response.json();
      })
      .then(function (data) {
        if (!data.cities || !data.cities.length) {
          grid.innerHTML = '<div class="col-span-full text-center py-8"><p class="text-muted text-sm">No businesses listed in ' + detectedCountry + " yet.</p></div>";
          return;
        }

        var html = "";
        data.cities.forEach(function (city) {
          var plural = city.business_count === 1 ? "" : "es";
          html += '<a href="/browse/?q=' + encodeURIComponent(city.city) + '" class="group card p-5 text-center hover:shadow-md hover:border-primary/20 transition-all duration-300" data-city="' + city.city.toLowerCase() + '">' +
            '<div style="width:44px;height:44px;margin:0 auto 12px;border-radius:12px;background:#f4f4f5;display:flex;align-items:center;justify-content:center;">' +
            '<svg style="width:20px;height:20px;color:#18181b;" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" d="M15 10.5a3 3 0 11-6 0 3 3 0 0 1 6 0z"/><path stroke-linecap="round" stroke-linejoin="round" d="M19.5 10.5c0 7.142-7.5 11.25-7.5 11.25S4.5 17.642 4.5 10.5a7.5 7.5 0 1 1 15 0z"/></svg>' +
            "</div>" +
            '<h3 class="font-heading font-semibold text-ink text-sm mb-0.5 group-hover:text-primary transition-colors duration-200">' + city.city + "</h3>" +
            '<p class="text-muted text-xs">' + city.business_count + " business" + plural + "</p>" +
            "</a>";
        });
        grid.innerHTML = html;
      })
      .catch(function () {});
  }

  if (!navigator.geolocation) {
    return;
  }

  navigator.geolocation.getCurrentPosition(
    function () {
      var cards = document.querySelectorAll("#city-grid [data-city]");
      if (!cards.length) {
        return;
      }

      var banner = document.getElementById("near-you-banner");
      var cityLabel = document.getElementById("near-you-city");
      var link = document.getElementById("near-you-link");
      var subtitle = document.getElementById("city-subtitle");
      var firstCard = cards[0];
      var displayName = firstCard.querySelector("h3").textContent;

      cityLabel.textContent = "Browse businesses in " + displayName;
      link.href = "/browse/?q=" + encodeURIComponent(displayName);
      banner.style.display = "block";
      subtitle.textContent = "Showing popular cities in " + detectedCountry + " - we detected you are nearby.";

      firstCard.style.borderColor = "#16a34a";
      firstCard.style.boxShadow = "0 0 0 2px rgba(22,163,74,0.2)";
    },
    function () {},
    { timeout: 5000, maximumAge: 300000 }
  );
})();
