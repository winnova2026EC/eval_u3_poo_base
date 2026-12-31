public class ValidadorRecepcionMp {
    public static final double PESO_MINIMO_PERMITIDO = 0.0;

    /**
     * TODO 1: Implementar validacion defensiva con clausulas de guarda.
     * Reemplace las validaciones silenciosas de la Unidad 1 lanzando:
     * - DatosRecepcionInvalidosException si detalle, producto o balanza son null,
     *   si especie o nombre estan vacios, o si peso <= PESO_MINIMO_PERMITIDO.
     * - PesoFueraDeRangoException si el peso es menor que producto.getPesoMinimo()
     *   o mayor que producto.getPesoMaximo().
     */
    public void validar(RecepcionDetalle detalle) throws RecepcionMpException {
        // TODO 1: Implemente aqui las clausulas de guarda y excepciones especificas.
        if (detalle == null) {
            throw new DatosRecepcionInvalidosException("El detalle de recepcion no puede ser nulo.");
        }

        Producto producto = detalle.getProducto();
        if (producto == null) {
            throw new DatosRecepcionInvalidosException("El producto no puede ser nulo.");
        }

        if (detalle.getBalanza() == null) {
            throw new DatosRecepcionInvalidosException("La balanza no puede ser nula.");
        }

        if (producto.getEspecie() == null || producto.getEspecie().trim().isEmpty()) {
            throw new DatosRecepcionInvalidosException("La especie del producto no puede ser nula ni estar vacia.");
        }

        if (producto.getNombre() == null || producto.getNombre().trim().isEmpty()) {
            throw new DatosRecepcionInvalidosException("El nombre del producto no puede ser nulo ni estar vacio.");
        }

        double peso = detalle.getPeso();
        if (peso <= PESO_MINIMO_PERMITIDO) {
            throw new DatosRecepcionInvalidosException(
                "El peso debe ser mayor que " + PESO_MINIMO_PERMITIDO + "."
            );
        }

        if (peso < producto.getPesoMinimo()) {
            throw new PesoFueraDeRangoException(
                "El peso (" + peso + ") es menor que el peso minimo permitido para el producto (" + producto.getPesoMinimo() + ")."
            );
        }

        if (peso > producto.getPesoMaximo()) {
            throw new PesoFueraDeRangoException(
                "El peso (" + peso + ") es mayor que el peso maximo permitido para el producto (" + producto.getPesoMaximo() + ")."
            );
        }
    }
}
