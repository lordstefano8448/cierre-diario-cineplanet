# ==============================================================================
# SISTEMA DE AUTOMATIZACIÓN DE CIERRE DIARIO - CINEPLANET
# Integrantes:
# - Módulo 1 (Taquilla): Jouberth
# - Módulo 2 (Dulcería): Josué
# - Módulo 3 (Ocupación y Reporte Gerencial): Samir Stefano Liberato Gómez
# ==============================================================================

# ------------------------------------------------------------------------------
# CONSTANTES (límites y reglas de negocio)
# ------------------------------------------------------------------------------
MAX_SALA = 30                    # número máximo de sala permitido
MAX_CAPACIDAD = 500              # butacas máximas por sala
MAX_PRECIO_ENTRADA = 100.0       # S/ máximo por entrada
MAX_PRECIO_PRODUCTO = 100.0      # S/ máximo por producto de dulcería
MAX_CANTIDAD = 1000              # unidades máximas por venta de dulcería
UMBRAL_BAJA_OCUPACION = 30       # % por debajo del cual se genera alerta
PRODUCTOS_VALIDOS = ["CANCHITA", "BEBIDA", "SNACK", "COMBO"]


# ------------------------------------------------------------------------------
# FUNCIONES AUXILIARES DE VALIDACIÓN (compartidas por los tres módulos)
# ------------------------------------------------------------------------------
def es_entero_texto(texto):
    # isascii() garantiza que sean dígitos estándar (0-9) y no símbolos como "²"
    return texto.isascii() and texto.isdigit()


def es_decimal_texto(texto):
    # Acepta enteros ("15") o decimales completos ("15.50"), bloqueando ".5" o "5."
    texto = texto.replace(",", ".")
    if "." in texto:
        partes = texto.split(".")
        return (
            len(partes) == 2
            and partes[0] != "" and es_entero_texto(partes[0])
            and partes[1] != "" and es_entero_texto(partes[1])
        )
    return texto != "" and es_entero_texto(texto)


def leer_entero(mensaje, minimo, maximo):
    while True:
        texto = input(mensaje).strip()
        if es_entero_texto(texto) and minimo <= int(texto) <= maximo:
            return int(texto)
        print(f"[ERROR] Ingrese un número entero entre {minimo} y {maximo}.")


def leer_precio(mensaje, maximo):
    while True:
        texto = input(mensaje).strip()
        if es_decimal_texto(texto):
            valor = round(float(texto.replace(",", ".")), 2)
            if 0 < valor <= maximo:
                return valor
        print(f"[ERROR] Ingrese un precio válido mayor a 0 y hasta S/ {maximo:.2f} (ej. 15 o 15.50).")


def leer_si_no(mensaje):
    while True:
        respuesta = input(mensaje).strip().upper().replace("Í", "I")
        if respuesta == "SI" or respuesta == "S":
            return "SI"
        if respuesta == "NO" or respuesta == "N":
            return "NO"
        print("[ERROR] Respuesta inválida. Escriba solo 'SI' o 'NO'.")


def es_bisiesto(anio):
    # Un año es bisiesto si es divisible entre 4, excepto los múltiplos de 100 no divisibles entre 400
    return anio % 4 == 0 and (anio % 100 != 0 or anio % 400 == 0)


def validar_fecha(mensaje):
    dias_por_mes = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    while True:
        fecha = input(mensaje).strip()
        partes = fecha.split("/")
        if (
            len(partes) == 3
            and len(partes[0]) == 2 and es_entero_texto(partes[0])
            and len(partes[1]) == 2 and es_entero_texto(partes[1])
            and len(partes[2]) == 4 and es_entero_texto(partes[2])
        ):
            dia = int(partes[0])
            mes = int(partes[1])
            anio = int(partes[2])
            if 1 <= mes <= 12 and 2020 <= anio <= 2030:
                maximo_dia = dias_por_mes[mes - 1]
                if mes == 2 and es_bisiesto(anio):
                    maximo_dia = 29
                if 1 <= dia <= maximo_dia:
                    return fecha
        print("[ERROR] Fecha inválida o inexistente. Use formato dd/mm/aaaa (ej. 05/12/2026).")


def hora_valida(hora):
    # Verifica formato HH:MM con horas entre 00-23 y minutos entre 00-59
    return (
        len(hora) == 5 and hora[2] == ":"
        and es_entero_texto(hora[:2]) and es_entero_texto(hora[3:])
        and int(hora[:2]) <= 23 and int(hora[3:]) <= 59
    )


def leer_funcion():
    while True:
        texto = input("\nIngrese la función (formato Nombre - HH:MM, ej. Batman - 18:00): ").strip()
        if "-" in texto:
            # rsplit("-", 1) separa por el último guion para permitir títulos con guion (ej. Spider-Man - 20:00)
            nombre, hora = texto.rsplit("-", 1)
            nombre = nombre.strip()
            hora = hora.strip()
            tiene_letra = False
            for caracter in nombre:
                if caracter.isalpha():
                    tiene_letra = True
            if tiene_letra and hora_valida(hora):
                return nombre.upper() + " - " + hora
        print("[ERROR] Use el formato 'Nombre - HH:MM' con hora de 00:00 a 23:59 (ej. Batman - 18:00).")


def leer_sala():
    while True:
        texto = input("Ingrese la sala (ej. 4 o Sala 4): ").strip().lower()
        if texto.startswith("sala"):
            texto = texto[4:].strip()
        if es_entero_texto(texto) and 1 <= int(texto) <= MAX_SALA:
            return "SALA " + str(int(texto))
        print(f"[ERROR] Ingrese un número de sala entre 1 y {MAX_SALA}.")


# ------------------------------------------------------------------------------
# MÓDULO 1: REGISTRO DE VENTAS DE TAQUILLA (Jouberth)
# ------------------------------------------------------------------------------
def registrar_taquilla(funciones, salas, capacidades, entradas, ingresos_taquilla, fecha_cierre):
    print("\n=======================================================")
    print("       MÓDULO 1: REGISTRO DE VENTAS DE TAQUILLA")
    print("=======================================================")

    if fecha_cierre == "":
        fecha_cierre = validar_fecha("Introduzca la fecha del cierre (dd/mm/aaaa): ")
    else:
        print(f"Fecha del cierre: {fecha_cierre}")

    continuar = "SI"
    while continuar == "SI":
        funcion = leer_funcion()
        sala = leer_sala()
        hora = funcion[-5:]

        # Regla de negocio: una sala no puede tener dos funciones a la misma hora
        conflicto = False
        for i in range(len(funciones)):
            if salas[i] == sala and funciones[i][-5:] == hora:
                conflicto = True
        if conflicto:
            print(f"[ERROR] La {sala} ya tiene una función registrada a las {hora}. Elija otra sala u otra hora.")
            continue

        # Regla de negocio: una sala mantiene siempre su misma capacidad en el día
        capacidad = 0
        for i in range(len(salas)):
            if salas[i] == sala:
                capacidad = capacidades[i]
        if capacidad > 0:
            print(f"La {sala} ya fue registrada con capacidad {capacidad}; se usará ese valor.")
        else:
            capacidad = leer_entero(f"Capacidad de la sala (1 a {MAX_CAPACIDAD}): ", 1, MAX_CAPACIDAD)

        ent_num = leer_entero(f"Entradas vendidas (0 a {capacidad}): ", 0, capacidad)
        precio = leer_precio("Precio por entrada (S/): ", MAX_PRECIO_ENTRADA)

        ingreso = round(ent_num * precio, 2)
        funciones.append(funcion)
        salas.append(sala)
        capacidades.append(capacidad)
        entradas.append(ent_num)
        ingresos_taquilla.append(ingreso)
        print(f"-> Registrado: {funcion} | {sala} | {ent_num} entradas | S/ {ingreso:.2f}")

        continuar = leer_si_no("¿Desea registrar otra función? (SI/NO): ")

    total_entradas = 0
    total_taquilla = 0.0
    for i in range(len(funciones)):
        total_entradas += entradas[i]
        total_taquilla += ingresos_taquilla[i]

    print("\n--- RESUMEN DEL MÓDULO 1 ---")
    print(f"Fecha: {fecha_cierre} | Funciones acumuladas en el día: {len(funciones)}")
    print(f"Entradas vendidas: {total_entradas} | Total taquilla: S/ {total_taquilla:.2f}")
    print("=======================================================")

    return fecha_cierre


# ------------------------------------------------------------------------------
# MÓDULO 2: REGISTRO DE VENTAS DE DULCERÍA (Josué)
# ------------------------------------------------------------------------------
def leer_producto():
    while True:
        producto = input("\nIngrese producto (Canchita, Bebida, Snack, Combo): ").strip().upper()
        if producto in PRODUCTOS_VALIDOS:
            return producto
        print("[ERROR] Producto no válido. Elija: Canchita, Bebida, Snack o Combo.")


def registrar_dulceria(productos, cantidades, precios_unitarios, ingresos_venta, fecha_cierre):
    print("\n=======================================================")
    print("       MÓDULO 2: REGISTRO DE VENTAS DE DULCERÍA")
    print("=======================================================")

    # Si aún no hay ventas, se confirma si hubo movimiento en dulcería
    if len(productos) == 0:
        hubo_ventas = leer_si_no("¿Hubo ventas de dulcería en el día? (SI/NO): ")
        if hubo_ventas == "NO":
            print("Se registra dulcería del día en S/ 0.00.")
            return fecha_cierre, True

    if fecha_cierre == "":
        fecha_cierre = validar_fecha("Ingrese la fecha de las ventas (dd/mm/aaaa): ")
    else:
        print(f"Fecha del cierre: {fecha_cierre} (las ventas se registran en esta fecha)")

    continuar = "SI"
    while continuar == "SI":
        producto = leer_producto()
        cantidad = leer_entero(f"Ingrese cantidad vendida (1 a {MAX_CANTIDAD}): ", 1, MAX_CANTIDAD)
        precio = leer_precio("Ingrese precio unitario (S/): ", MAX_PRECIO_PRODUCTO)

        ingreso = round(cantidad * precio, 2)
        productos.append(producto)
        cantidades.append(cantidad)
        precios_unitarios.append(precio)
        ingresos_venta.append(ingreso)
        print(f"-> Registrado: {cantidad} x {producto} = S/ {ingreso:.2f}")

        continuar = leer_si_no("¿Hay más ventas por registrar? (SI/NO): ")

    total_dulceria = 0.0
    for ingreso in ingresos_venta:
        total_dulceria += ingreso

    print("\n--- RESUMEN DEL MÓDULO 2 ---")
    print(f"Fecha: {fecha_cierre} | Ventas registradas: {len(productos)}")
    for nombre in PRODUCTOS_VALIDOS:
        unidades = 0
        recaudado = 0.0
        for i in range(len(productos)):
            if productos[i] == nombre:
                unidades += cantidades[i]
                recaudado += ingresos_venta[i]
        print(f"  {nombre:<9}: {unidades:>5} unidades | S/ {recaudado:.2f}")
    print(f"Total acumulado en dulcería: S/ {total_dulceria:.2f}")
    print("=======================================================")

    return fecha_cierre, True


# ------------------------------------------------------------------------------
# MÓDULO 3: OCUPACIÓN Y REPORTE GERENCIAL (Samir Liberato)
# ------------------------------------------------------------------------------
def modulo_3_reporte(funciones, salas, capacidades, entradas, ingresos_taquilla,
                     productos, cantidades, precios_unitarios, ingresos_venta,
                     fecha_cierre, dulceria_registrada):
    print("\n=======================================================")
    print("   MÓDULO 3: OCUPACIÓN DE SALAS Y REPORTE GERENCIAL")
    print("=======================================================")

    # Bucle de validación: exige tener datos de taquilla y dulcería antes de analizar
    while len(funciones) == 0 or not dulceria_registrada:
        print("\n[ALERTA] Faltan datos de taquilla o dulcería para generar el reporte.")
        if len(funciones) == 0:
            print("Complete primero la taquilla.")
            fecha_cierre = registrar_taquilla(funciones, salas, capacidades, entradas,
                                              ingresos_taquilla, fecha_cierre)
        if not dulceria_registrada:
            print("Complete ahora la dulcería.")
            fecha_cierre, dulceria_registrada = registrar_dulceria(
                productos, cantidades, precios_unitarios, ingresos_venta, fecha_cierre
            )

    total_dulceria = 0.0
    for ingreso in ingresos_venta:
        total_dulceria += ingreso
    total_dulceria = round(total_dulceria, 2)

    ver_detalle = leer_si_no("\n¿Desea mostrar el detalle función por función? (SI/NO): ")

    alertas_baja_asistencia = []
    total_taquilla = 0.0
    total_entradas = 0
    total_capacidad = 0
    mayor_ingreso = 0.0
    funcion_mas_rentable = ""
    menor_ingreso = 0.0
    funcion_menos_rentable = ""

    print(f"\nFecha del cierre: {fecha_cierre}")
    if ver_detalle == "SI":
        print("\n--- DETALLE POR FUNCIÓN ---")

    for i in range(len(funciones)):
        nombre_funcion = funciones[i]
        nombre_sala = salas[i]
        ocupacion = (entradas[i] / capacidades[i]) * 100
        etiqueta = f"{nombre_funcion} ({nombre_sala})"

        if ocupacion < UMBRAL_BAJA_OCUPACION:
            estado = f"ALERTA: Baja ocupación (< {UMBRAL_BAJA_OCUPACION}%)"
            alertas_baja_asistencia.append(f"{etiqueta} - {ocupacion:.1f}%")
        else:
            estado = "Ocupación normal"

        if funcion_mas_rentable == "" or ingresos_taquilla[i] > mayor_ingreso:
            mayor_ingreso = ingresos_taquilla[i]
            funcion_mas_rentable = etiqueta
        elif ingresos_taquilla[i] == mayor_ingreso:
            funcion_mas_rentable += " / " + etiqueta

        if funcion_menos_rentable == "" or ingresos_taquilla[i] < menor_ingreso:
            menor_ingreso = ingresos_taquilla[i]
            funcion_menos_rentable = etiqueta
        elif ingresos_taquilla[i] == menor_ingreso:
            funcion_menos_rentable += " / " + etiqueta

        total_taquilla += ingresos_taquilla[i]
        total_entradas += entradas[i]
        total_capacidad += capacidades[i]

        if ver_detalle == "SI":
            print(f"- {nombre_funcion} | {nombre_sala} | Entradas: {entradas[i]}/{capacidades[i]} "
                  f"| Ocupación: {ocupacion:.1f}% | Ingreso: S/ {ingresos_taquilla[i]:.2f} | [{estado}]")

    total_taquilla = round(total_taquilla, 2)
    ingreso_total_dia = round(total_taquilla + total_dulceria, 2)
    if ingreso_total_dia > 0:
        aporte_taquilla = (total_taquilla / ingreso_total_dia) * 100
        aporte_dulceria = (total_dulceria / ingreso_total_dia) * 100
    else:
        aporte_taquilla = 0.0
        aporte_dulceria = 0.0
    ocupacion_global = (total_entradas / total_capacidad) * 100

    # Producto de dulcería con mayor recaudación
    producto_lider = ""
    ingreso_lider = 0.0
    for nombre in PRODUCTOS_VALIDOS:
        recaudado = 0.0
        for i in range(len(productos)):
            if productos[i] == nombre:
                recaudado += ingresos_venta[i]
        if recaudado > ingreso_lider:
            ingreso_lider = recaudado
            producto_lider = nombre

    print("\n--- ALERTAS DE BAJA ASISTENCIA (< 30%) ---")
    if len(alertas_baja_asistencia) > 0:
        for alerta in alertas_baja_asistencia:
            print(" * " + alerta)
    else:
        print(" * Ninguna función presentó baja ocupación.")

    print("\n--- REPORTE GERENCIAL DEL CIERRE DIARIO ---")
    print(f"Fecha:                  {fecha_cierre}")
    print(f"Funciones analizadas:   {len(funciones)} | Ocupación global: {ocupacion_global:.1f}%")
    print(f"Total Taquilla:         S/ {total_taquilla:.2f} ({aporte_taquilla:.1f}% del total)")
    print(f"Total Dulcería:         S/ {total_dulceria:.2f} ({aporte_dulceria:.1f}% del total)")
    print(f"INGRESO TOTAL DEL CINE: S/ {ingreso_total_dia:.2f}")
    print(f"Función MÁS rentable:   {funcion_mas_rentable} -> S/ {mayor_ingreso:.2f}")
    print(f"Función MENOS rentable: {funcion_menos_rentable} -> S/ {menor_ingreso:.2f}")
    if producto_lider != "":
        print(f"Producto líder dulcería: {producto_lider} -> S/ {ingreso_lider:.2f}")

    print("\n--- CONCLUSIONES PARA LA GERENCIA ---")
    if ingreso_total_dia == 0:
        print(" * No hubo ingresos en el día.")
    elif total_dulceria > total_taquilla:
        print(" * La dulcería generó más ingresos que la taquilla en este cierre.")
    elif total_dulceria < total_taquilla:
        print(" * La taquilla generó más ingresos que la dulcería en este cierre.")
    else:
        print(" * Taquilla y dulcería aportaron exactamente lo mismo.")

    if len(alertas_baja_asistencia) > 0:
        print(f" * {len(alertas_baja_asistencia)} de {len(funciones)} funciones tuvieron baja ocupación: "
              "evaluar cambiar su horario, sala o lanzar promociones.")
    else:
        print(" * Todas las funciones alcanzaron al menos 30% de ocupación.")

    print(f" * Función de referencia para programación: {funcion_mas_rentable}.")
    if producto_lider != "":
        print(f" * Producto a impulsar o reponer primero: {producto_lider}.")
    print("=======================================================")

    return fecha_cierre, dulceria_registrada


# ------------------------------------------------------------------------------
# PROGRAMA PRINCIPAL (MENÚ DE INTEGRACIÓN)
# ------------------------------------------------------------------------------
def main():
    funciones = []
    salas = []
    capacidades = []
    entradas = []
    ingresos_taquilla = []
    productos = []
    cantidades = []
    precios_unitarios = []
    ingresos_venta = []

    # Agrupamos las listas paralelas para poder limpiarlas todas juntas al reiniciar el día
    todas_las_listas = [funciones, salas, capacidades, entradas, ingresos_taquilla,
                        productos, cantidades, precios_unitarios, ingresos_venta]
    fecha_cierre = ""
    dulceria_registrada = False

    while True:
        print("\n*******************************************************")
        print("       CIERRE DIARIO DE OPERACIONES - CINEPLANET")
        print("*******************************************************")
        print("1. Registrar ventas de Taquilla (Módulo 1)")
        print("2. Registrar ventas de Dulcería (Módulo 2)")
        print("3. Generar Reporte de Ocupación y Gerencia (Módulo 3)")
        print("4. Ejecutar Cierre Completo (Módulos 1 -> 2 -> 3)")
        print("5. Reiniciar los datos del día")
        print("6. Salir")

        opcion = input("\nSeleccione una opción (1-6): ").strip()

        if opcion == "1":
            fecha_cierre = registrar_taquilla(funciones, salas, capacidades, entradas,
                                              ingresos_taquilla, fecha_cierre)
        elif opcion == "2":
            fecha_cierre, dulceria_registrada = registrar_dulceria(
                productos, cantidades, precios_unitarios, ingresos_venta, fecha_cierre
            )
        elif opcion == "3":
            fecha_cierre, dulceria_registrada = modulo_3_reporte(
                funciones, salas, capacidades, entradas, ingresos_taquilla,
                productos, cantidades, precios_unitarios, ingresos_venta,
                fecha_cierre, dulceria_registrada
            )
        elif opcion == "4":
            if len(funciones) > 0 or dulceria_registrada:
                print("\n[AVISO] Ya hay datos registrados en este día.")
                if leer_si_no("¿Reiniciar los datos para un cierre nuevo? (SI/NO): ") == "NO":
                    continue
                for lista in todas_las_listas:
                    lista.clear()
                fecha_cierre = ""
                dulceria_registrada = False
            fecha_cierre = registrar_taquilla(funciones, salas, capacidades, entradas,
                                              ingresos_taquilla, fecha_cierre)
            fecha_cierre, dulceria_registrada = registrar_dulceria(
                productos, cantidades, precios_unitarios, ingresos_venta, fecha_cierre
            )
            fecha_cierre, dulceria_registrada = modulo_3_reporte(
                funciones, salas, capacidades, entradas, ingresos_taquilla,
                productos, cantidades, precios_unitarios, ingresos_venta,
                fecha_cierre, dulceria_registrada
            )
        elif opcion == "5":
            if leer_si_no("¿Seguro que desea borrar todos los datos del día? (SI/NO): ") == "SI":
                for lista in todas_las_listas:
                    lista.clear()
                fecha_cierre = ""
                dulceria_registrada = False
                print("Datos del día reiniciados.")
        elif opcion == "6":
            print("\nCerrando sistema de Cineplanet. ¡Hasta luego!")
            break
        else:
            print("\n[ERROR] Opción inválida. Ingrese un número del 1 al 6.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        # Evita mostrar un error técnico en rojo si el usuario cierra la consola con Ctrl + C
        print("\n\nPrograma interrumpido. ¡Hasta luego!")