public class ServicioRecepcionMp {
    private final ValidadorRecepcionMp validador;
    private final NotificadorRecepcion notificador;

    public ServicioRecepcionMp(ValidadorRecepcionMp validador, NotificadorRecepcion notificador) {
        this.validador = validador;
        this.notificador = notificador;
    }

    /**
     * TODO 2: Registrar el lote controlando excepciones especificas.
     * - Invocar validador.validar(detalle) dentro de un bloque try.
     * - Si es valido: agregar detalle a recepcion, notificar con notificador.notificar(...)
     *   y retornar true.
     * - Capturar por separado PesoFueraDeRangoException y DatosRecepcionInvalidosException
     *   (sin catch vacio ni catch generico Exception), informar en una linea y retornar false.
     */
    public boolean registrarLote(Recepcion recepcion, RecepcionDetalle detalle) {
        // TODO 2: Implemente aqui el control estructurado de excepciones y registro.
        try {
            validador.validar(detalle);
            recepcion.agregarDetalle(detalle);
            notificador.notificar(
                "Lote registrado: " + detalle.getProducto().getNombre() + " (" + detalle.getPeso() + " kg)."
            );
            return true;
        } catch (PesoFueraDeRangoException ex) {
            notificador.notificar("Error de rango al registrar lote: " + ex.getMessage());
            return false;
        } catch (DatosRecepcionInvalidosException ex) {
            notificador.notificar("Error de datos al registrar lote: " + ex.getMessage());
            return false;
        } catch (RecepcionMpException ex) {
            notificador.notificar("Error de negocio al registrar lote: " + ex.getMessage());
            return false;
        }
    }
}
