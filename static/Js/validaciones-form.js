const validateSelect = (select) => !!select;

const validarSector = (sector) => {
    if (!sector || sector.trim() === "") return true;
    return sector.trim().length <= 100;
};

const validarNombre = (nombre) => {
    if (!nombre) return false;
    return nombre.trim().length >= 3 && nombre.trim().length <= 200;
};

const validarEmail = (email) => {
    if (!email) return false;
    let re = /^[\w.]+@[a-zA-Z_]+?\.[a-zA-Z]{2,3}$/;
    return email.length <= 100 && re.test(email);
};

const validarTelefono = (phone) => {
    if (!phone || phone.trim() === "") return true;
    let re = /^\+\d{3}\.\d{8}$/;
    return re.test(phone);
};

const validarContactosEIDs = (form) => {
    const seleccion = form["contacto"];
    if (!seleccion) return true;

    const seleccionadas = Array.from(seleccion.selectedOptions);
    for (let opcion of seleccionadas) {
        const idInput = form[`ID_${opcion.value}`];
        if (!idInput || idInput.value.trim().length < 4) {
            return false;
        }
    }
    return true;
};

const validarNumber = (numero) => {
    if (!numero) return false;
    const valor = Number(numero);
    return Number.isInteger(valor) && valor >= 1;
};

const validarFecha = (fecha) => {
    if (!fecha) return false;
    const fechaSeleccionada = new Date(fecha);
    const min = document.getElementById("fecha-entrega").min;
    const fechaMinima = new Date(min);
    return fechaSeleccionada >= fechaMinima;
};

const validarDescripcion = (desc) => true;

const validarFotos = () => {
    const fotos = document.querySelectorAll("input[type='file'][name='foto']");
    let cantidadConArchivo = 0;
    fotos.forEach(input => {
        if (input.files.length > 0) cantidadConArchivo++;
    });
    return cantidadConArchivo >= 1 && cantidadConArchivo <= 5;
};

// --------------------------
// Función principal de validación
// --------------------------
const validateForm = (event) => {
    event.preventDefault();

    let myForm = document.forms["Aviso"];
    let validationBox = document.getElementById("val-box");
    let validationMessageElem = document.getElementById("val-msg");
    let validationListElem = document.getElementById("val-list");

    // Obtener valores
    let region = myForm["seleccion-region"].value;
    let comuna = myForm["seleccion-comuna"].value;
    let sector = myForm["sector"].value;
    let email = myForm["email"].value;
    let phoneNumber = myForm["phone"].value;
    let name = myForm["nombre"].value;
    let tipo = myForm["tipo-mascota"].value;
    let cantidad = myForm["cantidad-mascotas"].value;
    let edad = myForm["edad-mascotas"].value;
    let formato = myForm["formato-edad"].value;
    let fecha = myForm["fecha-entrega"].value;
    let desc = myForm["descripcion"].value;

    // Validación
    let invalidInputs = [];
    const setInvalidInput = (inputName) => invalidInputs.push(inputName);

    if (!validateSelect(region)) setInvalidInput("Seleccione una región");
    if (!validateSelect(comuna)) setInvalidInput("Seleccione una comuna");
    if (!validarSector(sector)) setInvalidInput("El sector debe tener menos de 100 caracteres");
    if (!validarNombre(name)) setInvalidInput("Nombre");
    if (!validarEmail(email)) setInvalidInput("Email");
    if (!validarTelefono(phoneNumber)) setInvalidInput("Número de teléfono");
    if (!validarContactosEIDs(myForm)) setInvalidInput("IDs o URLs de contacto");
    if (!validateSelect(tipo)) setInvalidInput("Tipo de mascota");
    if (!validarNumber(cantidad)) setInvalidInput("Cantidad de mascotas");
    if (!validarNumber(edad)) setInvalidInput("Edad de las mascotas");
    if (!validateSelect(formato)) setInvalidInput("Unidad medida de edad");
    if (!validarFecha(fecha)) setInvalidInput("Fecha de entrega");
    if (!validarFotos()) setInvalidInput("Agregar fotos (mínimo 1 y máximo 5)");

    // Mostrar errores
    if (invalidInputs.length > 0) {
        validationMessageElem.innerText = "Los siguientes campos son inválidos:";
        validationListElem.textContent = "";
        invalidInputs.forEach(input => {
            let li = document.createElement("li");
            li.innerText = input;
            validationListElem.appendChild(li);
        });
        validationBox.style.backgroundColor = "#ffdddd";
        validationBox.style.borderLeftColor = "#f44336";
        validationBox.hidden = false;
        return;
    }

    // Confirmación de envío
    myForm.style.display = "none";
    validationMessageElem.innerText = "¿Está seguro que desea agregar este aviso de adopción?";
    validationListElem.textContent = "";

    let yesButton = document.createElement("button");
    yesButton.type = "button";
    yesButton.innerText = "Sí, estoy seguro";
    yesButton.style.marginRight = "10px";

    let noButton = document.createElement("button");
    noButton.type = "button";
    noButton.innerText = "No, volver al formulario";

    validationListElem.appendChild(yesButton);
    validationListElem.appendChild(noButton);
    validationBox.style.backgroundColor = "#ddffdd";
    validationBox.style.borderLeftColor = "#4CAF50";
    validationBox.hidden = false;

    noButton.addEventListener("click", () => {
        myForm.style.display = "block";
        validationBox.hidden = true;
    });

    yesButton.addEventListener("click", () => {
        let formData = new FormData(myForm);
        fetch(myForm.action, {
            method: "POST",
            body: formData
        }).then(response => {
            if (response.redirected) {
                window.location.href = response.url;
            } else {
                validationMessageElem.innerText = "Hemos recibido la información de adopción, muchas gracias!";
                validationListElem.textContent = "";

                let botonPortada = document.createElement("button");
                botonPortada.innerText = "Volver a la portada";
                botonPortada.addEventListener("click", () => {
                    window.location.href = "/";
                });
                validationListElem.appendChild(botonPortada);
            }
        });
    });
};

// Asociar botón de envío
document.getElementById("submit-btn").addEventListener("click", validateForm);
