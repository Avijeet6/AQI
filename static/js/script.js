document.addEventListener('DOMContentLoaded', () => {
    const searchBtn = document.getElementById('search-btn');
    const cityInput = document.getElementById('city-input');
    const loader = document.getElementById('loader');
    const resultSection = document.getElementById('result-section');
    const errorMsg = document.getElementById('error-msg');

    // UI Elements
    const cityName = document.getElementById('city-name');
    const aqiValue = document.getElementById('aqi-value');
    const aqiCategory = document.getElementById('aqi-category');
    const aqiSuggestion = document.getElementById('aqi-suggestion');
    const dataSource = document.getElementById('data-source');
    const aqiCard = document.querySelector('.aqi-card');

    if (searchBtn) {
        searchBtn.addEventListener('click', fetchData);
    }

    if (cityInput) {
        cityInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') fetchData();
        });
    }

    async function fetchData() {
        const city = cityInput.value.trim();
        if (!city) {
            showError('Please enter a city name.');
            return;
        }

        // Reset UI
        errorMsg.style.display = 'none';
        resultSection.style.display = 'none';
        loader.style.display = 'block';

        try {
            const response = await fetch(`/api/aqi?city=${encodeURIComponent(city)}`);
            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || 'Failed to fetch data');
            }

            updateUI(data);

        } catch (error) {
            showError(error.message);
        } finally {
            loader.style.display = 'none';
        }
    }

    function updateUI(data) {
        cityName.textContent = data.city;
        aqiValue.textContent = data.aqi;
        aqiCategory.textContent = data.category;
        aqiSuggestion.textContent = data.suggestion;
        dataSource.textContent = `Source: ${data.source}`;

        // Reset color classes
        aqiValue.className = 'aqi-value';
        aqiCategory.className = '';
        aqiCard.className = 'aqi-card';

        // Apply dynamic styling based on category
        const catClass = getCategoryClass(data.category);
        aqiValue.classList.add(catClass);
        aqiCategory.classList.add(catClass);
        aqiCard.classList.add('border-' + catClass); // Optional: add border color to card

        resultSection.style.display = 'block';
    }

    function getCategoryClass(category) {
        switch (category) {
            case 'Good': return 'aqi-good';
            case 'Moderate': return 'aqi-moderate';
            case 'Unhealthy for Sensitive Groups': return 'aqi-sensitive';
            case 'Unhealthy': return 'aqi-unhealthy';
            case 'Very Unhealthy': return 'aqi-very-unhealthy';
            default: return 'aqi-hazardous';
        }
    }

    function showError(message) {
        errorMsg.textContent = message;
        errorMsg.style.display = 'block';
        loader.style.display = 'none';
    }
});
