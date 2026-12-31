---
name: controlar-excepciones-mp
description: Revisa estáticamente y guía la refactorización del código Java del proyecto Recepción de Materia Prima (MP) para asegurar validaciones defensivas, manejo estructurado de excepciones de dominio, Clean Code y cumplimiento de los principios SOLID (SRP y DIP). Úsala cuando se solicite auditar, revisar, evaluar o refactorizar clases en src/.
---

# Controlar Excepciones MP

Esta Skill orienta la revisión estática y la mejora del código Java del proyecto de evaluación **Recepción de Materia Prima (MP)** (`src/`), garantizando validaciones defensivas, manejo explícito de excepciones de negocio, Clean Code y diseño SOLID.

## Objetivo de revisión

Comprobar en el código del proyecto:

- **Validaciones defensivas** mediante cláusulas de guarda en `ValidadorRecepcionMp`.
- **Excepciones específicas del dominio** (`DatosRecepcionInvalidosException`, `PesoFueraDeRangoException` y `RecepcionMpException`).
- **Principios SOLID**, especialmente SRP y DIP en `ServicioRecepcionMp`.
- **Clean Code**: legibilidad, nombres descriptivos, métodos cortos y ausencia de código innecesario.
- **Integridad de compilación** con `javac -encoding UTF-8 -d bin src/*.java`.

## Reglas de validación y manejo de excepciones

1. **Cláusulas de guarda defensivas**
   - Validar al inicio de los métodos (en especial `ValidadorRecepcionMp.validar(RecepcionDetalle detalle)`) evitando anidamientos innecesarios.
   - Comprobar que `detalle`, `detalle.getProducto()` y `detalle.getBalanza()` no sean `null`.
   - Comprobar que `especie` y `nombre` del `Producto` no sean `null` ni estén vacíos (`trim().isEmpty()`).
   - Comprobar que el peso sea estrictamente mayor que `PESO_MINIMO_PERMITIDO` y esté dentro de `[producto.getPesoMinimo(), producto.getPesoMaximo()]`.

2. **Excepciones específicas del dominio**
   - Lanzar `DatosRecepcionInvalidosException` para objetos nulos, textos nulos/vacíos o pesos `<= PESO_MINIMO_PERMITIDO`.
   - Lanzar `PesoFueraDeRangoException` para pesos menores que `producto.getPesoMinimo()` o mayores que `producto.getPesoMaximo()`.
   - En `ServicioRecepcionMp.registrarLote(Recepcion recepcion, RecepcionDetalle detalle)`, capturar por separado `PesoFueraDeRangoException` y `DatosRecepcionInvalidosException` (y `RecepcionMpException` solo si la firma de `validar(...)` lo exige), notificando mensajes claros mediante `NotificadorRecepcion`.

3. **Prácticas prohibidas**
   - No usar bloques `catch` vacíos.
   - No capturar `Exception` ni `Throwable` de forma genérica.
   - No silenciar ni ocultar errores sin informar o registrar el motivo de forma justificada.
   - No agregar un `RecepcionDetalle` a `Recepcion` antes de que la validación sea exitosa.

## Principios SOLID

- **SRP (Single Responsibility Principle):** Mantener responsabilidades separadas:
  - `ValidadorRecepcionMp`: validar reglas de negocio y lanzar excepciones específicas.
  - `ServicioRecepcionMp`: orquestar validación, registro en `Recepcion`, manejo de excepciones y notificación.
  - `NotificadorRecepcion` / `NotificadorConsola`: emitir notificaciones.
  - `Producto`, `Balanza`, `Barco`, `Digitador`, `RecepcionDetalle`, `Recepcion`: modelar los datos del dominio.
- **DIP (Dependency Inversion Principle):**
  - Mantener la inyección de dependencias por constructor en `ServicioRecepcionMp` (`ValidadorRecepcionMp` y `NotificadorRecepcion`).
  - No instanciar dependencias concretas (por ejemplo, `new NotificadorConsola()`) dentro de `ServicioRecepcionMp`.
  - Depender de la abstracción `NotificadorRecepcion` para notificar resultados y errores.

## Clean Code

- Utilizar nombres descriptivos para clases, constantes, variables y métodos (conservar `PESO_MINIMO_PERMITIDO`).
- Evitar variables de una sola letra.
- Mantener métodos pequeños, cohesivos y fáciles de leer.
- Evitar duplicación de código, comentarios decorativos y lógica innecesaria.

## Procedimiento de revisión

1. **Inspeccionar los archivos Java** en `src/`:
   - `ValidadorRecepcionMp.java`
   - `ServicioRecepcionMp.java`
   - `RecepcionMpException.java`, `DatosRecepcionInvalidosException.java`, `PesoFueraDeRangoException.java`
   - `Recepcion.java`, `RecepcionDetalle.java`, `Producto.java`, `Balanza.java`
   - `NotificadorRecepcion.java`, `NotificadorConsola.java`, `AppEvaluacionPooU3.java`
2. **Identificar incumplimientos** respecto a validaciones defensivas, excepciones específicas, SOLID (SRP/DIP) y Clean Code.
3. **Explicar los problemas encontrados** indicando archivo, causa e impacto.
4. **Proponer refactorizaciones concretas** y mínimas, alineadas con la estructura actual del proyecto.
5. **Verificar** que, si se aplican cambios autorizados, el código conserve su comportamiento esperado y compile correctamente con:
   ```powershell
   javac -encoding UTF-8 -d bin src/*.java
   ```

## Restricciones

- No eliminar comentarios `TODO` existentes (`TODO 1`, `TODO 2`, etc.).
- No modificar archivos automáticamente sin autorización explícita del usuario.
- No introducir dependencias externas ni modificar la estructura original del proyecto.
- No alterar firmas de métodos existentes ni ocultar errores mediante bloques `catch` vacíos.
