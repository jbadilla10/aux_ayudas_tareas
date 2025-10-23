//Relleno dinámico de las comunas según la región seleccionada usando rutas
document.getElementById("seleccion-region").addEventListener("change", async (e) => {
    const regionId = e.target.value;
    const comunaSelect = document.getElementById("seleccion-comuna");
    comunaSelect.innerHTML = '<option value="">Seleccione una comuna</option>';

    if (regionId) {
        try {
            const response = await fetch(`/api/comunas/${regionId}`);
            const comunas = await response.json();

            comunas.forEach(comuna => {
                const option = document.createElement("option");
                option.value = comuna.id;
                option.textContent = comuna.nombre;
                comunaSelect.appendChild(option);
            });
        } catch (error) {
            console.error("Error al cargar comunas:", error);
        }
    }
});


