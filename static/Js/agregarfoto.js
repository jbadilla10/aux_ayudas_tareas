const agregarFoto = () => {
    const fotosContainer = document.getElementById("fotos-container");
    const botonAgregar = document.getElementById("agregar-foto");
    let contador = fotosContainer.querySelectorAll("input[type='file'][name='foto']").length;

    if (contador < 5) {
        const nuevoInput = document.createElement("input");
        nuevoInput.type = "file";
        nuevoInput.name = "foto";
        nuevoInput.accept = "image/*";
        fotosContainer.insertBefore(nuevoInput, botonAgregar);
    } else {
        alert("Máximo de fotos alcanzado");
    }
};

document.getElementById("agregar-foto").addEventListener("click", agregarFoto);
