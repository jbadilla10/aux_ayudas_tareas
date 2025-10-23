const cambioHora = () => {
    const fechaActual = document.getElementById("fecha-entrega");
    const fechaUsuario = new Date();
    fechaUsuario.setHours(fechaUsuario.getHours() + 3);
    const año = fechaUsuario.getFullYear();
    const mes = String(fechaUsuario.getMonth() + 1).padStart(2, "0");
    const dia = String(fechaUsuario.getDate()).padStart(2,"0");
    const horas = String(fechaUsuario.getHours()).padStart(2,"0");
    const minutos = String(fechaUsuario.getMinutes()).padStart(2,"0");
    const formato = `${año}-${mes}-${dia}T${horas}:${minutos}`;
    fechaActual.value = formato;
    fechaActual.min = formato;
    

};

document.addEventListener("DOMContentLoaded", cambioHora);
