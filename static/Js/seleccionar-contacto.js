// Selección dinámica de contactos 
const contactosSelect = document.getElementById("contacto");
const idsContainer = document.getElementById("ids-contacto");

contactosSelect.addEventListener("change", function () {
    idsContainer.innerHTML = ""; 
    // Crear inputs para cada contacto seleccionado con sus respectivas restricciones
    const seleccionadas = Array.from(this.selectedOptions);
    seleccionadas.forEach(opcion => {
        if (opcion.value) {
            const input = document.createElement("input");
            input.type = "text";
            input.name = "ID_" + opcion.value; 
            // Crear cajita para rellenar la ID del contacto
            input.placeholder = `ID/URL para ${opcion.text}`;
            input.required = true;
            input.minLength = 4;
            input.maxLength = 50;
            idsContainer.appendChild(input);
            idsContainer.appendChild(document.createElement("br"));
        }
    });
});
