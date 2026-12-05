document.querySelectorAll('.alert[data-auto-dismiss="true"]').forEach(function (alerta) {
    setTimeout(function () {
        if (alerta.isConnected) {
            bootstrap.Alert.getOrCreateInstance(alerta).close();
        }
    }, 5000);
});

document.addEventListener("shown.bs.collapse", function (evento) {
    if (evento.target.id === "painel-busca") {
        document.getElementById("busca").focus();
    }
});

document.addEventListener("htmx:configRequest", function (evento) {
    const campo = document.getElementById("busca");
    const origem = evento.detail.triggeringEvent;
    if (!campo || !origem) return;

    if (origem.type === "submit") {
        campo.dataset.aplicada = campo.value;
    } else if (origem.type === "change") {
        evento.detail.parameters.q = campo.dataset.aplicada;
    }
});