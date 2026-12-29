const modalEliminar = document.getElementById('modalEliminar');
modalEliminar.addEventListener('show.bs.modal', (event) => {
    const boton = event.relatedTarget;
    const form = document.getElementById('formEliminar');
    const texto = document.getElementById('nombreHeladoEliminar');
    form.action = boton.getAttribute('data-url');
    texto.textContent = boton.getAttribute('data-nombre');
});
