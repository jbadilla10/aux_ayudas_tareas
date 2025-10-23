function agregarFoto(imgSrc, imgAlt) {
    const overlay = document.createElement("div");
    overlay.classList.add("overlay");

    const contenedor = document.createElement("div");
    contenedor.classList.add("contenedor-imagen");

    const imgGrande = document.createElement("img");
    imgGrande.src = imgSrc;
    imgGrande.alt = imgAlt;

    const botonCerrar = document.createElement("button");
    botonCerrar.innerText = "Cerrar";
    botonCerrar.classList.add("btn-cerrar");

    contenedor.appendChild(imgGrande);
    contenedor.appendChild(botonCerrar);
    overlay.appendChild(contenedor);
    document.body.appendChild(overlay);

    botonCerrar.addEventListener("click", () => {
        overlay.remove();
    });

}
const fotos = document.querySelectorAll(".foto-galeria img");
fotos.forEach(foto => {
    foto.addEventListener("click", () => {
        agregarFoto(foto.src, foto.alt);
    });
});
