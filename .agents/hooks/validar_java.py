import json
import os
import re
import sys
from pathlib import Path

MAX_LINEAS_METODO = 35

RE_CATCH_VACIO = re.compile(
    r"catch\s*\([^)]*\)\s*\{\s*(?:(?://[^\n]*|/\*[\s\S]*?\*/)\s*)*\}",
    re.MULTILINE,
)

RE_CATCH_GENERICO = re.compile(
    r"catch\s*\(\s*(?:final\s+)?(?:[\w.]*\.)?(Exception|Throwable)\b"
)

RE_DIP_NOTIFICADOR_CONSOLA = re.compile(r"\bnew\s+NotificadorConsola\s*\(")

TIPOS_PRIMITIVOS = r"(?:byte|short|int|long|float|double|boolean|char|var|String)"
RE_VAR_UNA_LETRA = re.compile(
    r"(?:^|[;\s{(])(?:final\s+)?(?:"
    + TIPOS_PRIMITIVOS
    + r"|[A-Z]\w*(?:<[^;{}]*>)?)(?:\s*\[\s*\])*\s+([a-zA-Z])\s*(?:=|;|,)"
)

RE_COMENTARIO_DECORATIVO = re.compile(
    r"^\s*(?://\s*[-=*#_~]{4,}\s*|/\*+\s*[-=*#_~]{4,}.*|(?:\*\s*)[-=*#_~]{4,}\s*)$"
)

RE_INICIO_METODO = re.compile(
    r"^\s*(?:public|protected|private)\s+(?:static\s+)?(?:final\s+)?[\w<>\[\], ?]+\s+(\w+)\s*\([^;]*\)\s*(?:throws\s+[\w,\s.]+)?\s*\{"
)


def numero_de_linea(contenido: str, posicion: int) -> int:
    return contenido.count("\n", 0, posicion) + 1


def es_linea_ejecutable(linea: str) -> bool:
    limpia = linea.strip()
    if not limpia:
        return False
    if limpia.startswith("//") or limpia.startswith("/*") or limpia.startswith("*"):
        return False
    if limpia in ("{", "}"):
        return False
    return True


def validar_metodos_extensos(lineas: list[str], ruta: str) -> list[str]:
    errores: list[str] = []
    indice = 0
    total = len(lineas)

    while indice < total:
        coincidencia = RE_INICIO_METODO.match(lineas[indice])
        if coincidencia:
            nombre_metodo = coincidencia.group(1)
            linea_inicio = indice + 1
            balance_llaves = lineas[indice].count("{") - lineas[indice].count("}")
            ejecutables = 0
            cursor = indice + 1

            while cursor < total and balance_llaves > 0:
                linea = lineas[cursor]
                balance_llaves += linea.count("{") - linea.count("}")
                if balance_llaves > 0 and es_linea_ejecutable(linea):
                    ejecutables += 1
                cursor += 1

            if ejecutables > MAX_LINEAS_METODO:
                errores.append(
                    f"{ruta}:{linea_inicio} [METODO_EXTENSO] El metodo '{nombre_metodo}' tiene "
                    f"{ejecutables} lineas ejecutables (maximo permitido: {MAX_LINEAS_METODO})."
                )
            indice = cursor
            continue
        indice += 1

    return errores


def validar_contenido_java(ruta: str, contenido: str) -> list[str]:
    lineas = contenido.splitlines()
    errores: list[str] = []

    for coincidencia in RE_CATCH_VACIO.finditer(contenido):
        linea = numero_de_linea(contenido, coincidencia.start())
        errores.append(
            f"{ruta}:{linea} [CATCH_VACIO] Se detecto un bloque catch sin instrucciones."
        )

    nombre_archivo = os.path.basename(ruta)
    es_servicio_mp = "ServicioRecepcionMp" in nombre_archivo or "class ServicioRecepcionMp" in contenido

    for num_linea, linea in enumerate(lineas, start=1):
        limpia = linea.strip()

        if "TODO" in linea:
            continue

        if RE_COMENTARIO_DECORATIVO.match(linea):
            errores.append(
                f"{ruta}:{num_linea} [COMENTARIO_DECORATIVO] Se detecto un separador o marco de comentario decorativo."
            )
            continue

        if limpia.startswith("//") or limpia.startswith("/*") or limpia.startswith("*"):
            continue

        coincidencia_catch = RE_CATCH_GENERICO.search(linea)
        if coincidencia_catch:
            tipo = coincidencia_catch.group(1)
            errores.append(
                f"{ruta}:{num_linea} [CATCH_GENERICO] Evite capturar '{tipo}' de forma generica; use excepciones de dominio."
            )

        if es_servicio_mp and RE_DIP_NOTIFICADOR_CONSOLA.search(linea):
            errores.append(
                f"{ruta}:{num_linea} [VIOLACION_DIP] No instancie 'new NotificadorConsola()' dentro de ServicioRecepcionMp; inyecte NotificadorRecepcion."
            )

        if "package " not in limpia and "import " not in limpia:
            coincidencia_var = RE_VAR_UNA_LETRA.search(linea)
            if coincidencia_var:
                nombre_var = coincidencia_var.group(1)
                errores.append(
                    f"{ruta}:{num_linea} [VARIABLE_UNA_LETRA] La variable '{nombre_var}' usa un nombre de una sola letra; utilice un nombre descriptivo."
                )

    errores.extend(validar_metodos_extensos(lineas, ruta))
    return errores


def reconstruir_contenido_edit(ruta: str, args: dict) -> str:
    contenido_actual = Path(ruta).read_text(encoding="utf-8") if os.path.isfile(ruta) else ""
    edits = args.get("Edits")
    if isinstance(edits, list) and edits:
        resultado = contenido_actual
        for edit in edits:
            if isinstance(edit, dict):
                target = edit.get("Target", "")
                replacement = edit.get("Replacement", "")
                if target:
                    resultado = resultado.replace(target, replacement)
        return resultado

    target = args.get("Target", "")
    replacement = args.get("Replacement", "")
    if target:
        return contenido_actual.replace(target, replacement)
    return contenido_actual


def emitir_decision(decision: str, reason: str | None = None) -> None:
    respuesta: dict[str, str] = {"decision": decision}
    if reason:
        respuesta["reason"] = reason
    print(json.dumps(respuesta, ensure_ascii=False))


def ejecutar_modo_hook(crudo: str) -> int:
    try:
        evento = json.loads(crudo)
    except json.JSONDecodeError:
        emitir_decision("allow")
        return 0

    tool_call = evento.get("toolCall") if isinstance(evento, dict) else None
    if not isinstance(tool_call, dict):
        emitir_decision("allow")
        return 0

    nombre_tool = str(tool_call.get("name", ""))
    args = tool_call.get("args")
    if not isinstance(args, dict):
        emitir_decision("allow")
        return 0

    ruta = args.get("Path")
    if not isinstance(ruta, str) or not ruta.lower().endswith(".java"):
        emitir_decision("allow")
        return 0

    if nombre_tool == "write_file":
        contenido = args.get("Content", "")
        if not isinstance(contenido, str):
            contenido = ""
    elif nombre_tool == "edit_file":
        contenido = reconstruir_contenido_edit(ruta, args)
    else:
        emitir_decision("allow")
        return 0

    errores = validar_contenido_java(ruta, contenido)
    if errores:
        motivo = "Validacion Java bloqueada:\n" + "\n".join(errores)
        emitir_decision("deny", motivo)
        return 0

    emitir_decision("allow")
    return 0


def ejecutar_modo_manual(ruta: str) -> int:
    if not ruta.lower().endswith(".java"):
        return 0

    if not os.path.isfile(ruta):
        print(f"Error: archivo no encontrado: {ruta}", file=sys.stderr)
        return 1

    contenido = Path(ruta).read_text(encoding="utf-8")
    errores = validar_contenido_java(ruta, contenido)
    if errores:
        for error in errores:
            print(error, file=sys.stderr)
        return 1

    print(f"OK: {ruta} cumple todas las reglas de validacion.")
    return 0


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1].strip():
        return ejecutar_modo_manual(sys.argv[1].strip())

    if not sys.stdin.isatty():
        crudo = sys.stdin.read().strip()
        if crudo:
            return ejecutar_modo_hook(crudo)

    print("Error: debe proporcionar la ruta del archivo o un evento JSON por stdin.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
