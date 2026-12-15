"""Sistema académico de gestión de turnos para una clínica ficticia."""

from math import isfinite
import unicodedata


# Horarios de ejemplo; pueden editarse sin cambiar la lógica de la agenda.
DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
HORARIOS = ["08:00", "09:00", "10:00", "11:00", "14:00", "15:00"]
ESPECIALIDADES = [
    ("M", "Medicina general"),
    ("P", "Pediatría"),
    ("O", "Odontología"),
    ("C", "Cardiología"),
]


def _normalizar(texto):
    """Compara texto ignorando mayúsculas y tildes."""
    texto = unicodedata.normalize("NFD", texto.strip().casefold())
    return "".join(caracter for caracter in texto if unicodedata.category(caracter) != "Mn")


def validar_cedula(cedula):
    """Valida formato y dígito verificador de una cédula ecuatoriana."""
    if not isinstance(cedula, str) or not cedula.isdigit() or len(cedula) != 10:
        raise ValueError("La cédula debe contener exactamente 10 dígitos.")
    provincia = int(cedula[:2])
    if not 1 <= provincia <= 24 or int(cedula[2]) > 5:
        raise ValueError("La cédula no tiene una provincia o tipo válido.")
    suma = 0
    for indice, caracter in enumerate(cedula[:9]):
        digito = int(caracter)
        if indice % 2 == 0:
            digito *= 2
            if digito > 9:
                digito -= 9
        suma += digito
    verificador = (10 - suma % 10) % 10
    if verificador != int(cedula[-1]):
        raise ValueError("El dígito verificador de la cédula no es válido.")


def _validar_persona(cedula, nombres, edad):
    validar_cedula(cedula)
    if not isinstance(nombres, str) or not nombres.strip():
        raise ValueError("Los nombres y apellidos son obligatorios.")
    if not isinstance(edad, int) or isinstance(edad, bool) or not 0 <= edad <= 120:
        raise ValueError("La edad debe ser un entero entre 0 y 120.")


def _validar_valor(valor):
    if not isinstance(valor, (int, float)) or isinstance(valor, bool):
        raise ValueError("El valor de la consulta debe ser numérico.")
    if not isfinite(valor) or valor < 0:
        raise ValueError("El valor de la consulta debe ser finito y no negativo.")


class Paciente:
    """Agrupa y valida los datos personales de un paciente."""

    def __init__(self, cedula, nombres, edad):
        self.set_cedula(cedula)
        self.set_nombres(nombres)
        self.set_edad(edad)

    def get_cedula(self):
        return self.__cedula

    def set_cedula(self, cedula):
        validar_cedula(cedula)
        self.__cedula = cedula

    def get_nombres(self):
        return self.__nombres

    def set_nombres(self, nombres):
        if not isinstance(nombres, str) or not nombres.strip():
            raise ValueError("Los nombres y apellidos son obligatorios.")
        self.__nombres = nombres.strip()

    def get_edad(self):
        return self.__edad

    def set_edad(self, edad):
        if not isinstance(edad, int) or isinstance(edad, bool) or not 0 <= edad <= 120:
            raise ValueError("La edad debe ser un entero entre 0 y 120.")
        self.__edad = edad

    def visualizar(self):
        return f"{self.get_cedula()} | {self.get_nombres()} | {self.get_edad()} años"


class Turno:
    """Representa una reserva asociada a un paciente."""

    def __init__(
        self, identificador, paciente, codigo_especialidad, especialidad, dia,
        hora, valor, prioritaria, estado="Activo"
    ):
        self.__identificador = identificador
        self.__paciente = paciente
        self.__codigo_especialidad = codigo_especialidad
        self.__especialidad = especialidad
        self.__dia = dia
        self.__hora = hora
        self.__valor = valor
        self.__prioritaria = prioritaria
        self.__estado = estado

    def get_identificador(self):
        return self.__identificador

    def get_paciente(self):
        return self.__paciente

    def get_codigo_especialidad(self):
        return self.__codigo_especialidad

    def get_especialidad(self):
        return self.__especialidad

    def set_especialidad(self, codigo, especialidad):
        self.__codigo_especialidad = codigo
        self.__especialidad = especialidad

    def get_dia(self):
        return self.__dia

    def get_hora(self):
        return self.__hora

    def set_horario(self, dia, hora):
        self.__dia = dia
        self.__hora = hora

    def get_valor(self):
        return self.__valor

    def set_valor(self, valor):
        self.__valor = valor

    def get_prioritaria(self):
        return self.__prioritaria

    def set_prioritaria(self, prioritaria):
        self.__prioritaria = prioritaria

    def get_estado(self):
        return self.__estado

    def set_estado(self, estado):
        self.__estado = estado

    def visualizar(self):
        paciente = self.get_paciente()
        return (
            f"#{self.get_identificador()} | Cédula: {paciente.get_cedula()} | "
            f"{paciente.get_nombres()} ({paciente.get_edad()} años) | "
            f"{self.get_codigo_especialidad()} - {self.get_especialidad()} | "
            f"{self.get_dia()} {self.get_hora()} | ${self.get_valor():.2f} | "
            f"Prioritaria: {'Sí' if self.get_prioritaria() else 'No'} | "
            f"Estado: {self.get_estado()}"
        )


class SistemaClinica:
    """Administra pacientes, turnos y la matriz semanal de disponibilidad."""

    def __init__(self):
        self.__pacientes = []  # Vector de objetos Paciente.
        self.__turnos = []  # Vector de objetos Turno, incluidos los cancelados.
        self.__matriz = [[True for _ in HORARIOS] for _ in DIAS]
        self.__siguiente_id = 1

    @staticmethod
    def _dia_canonico(dia):
        for dia_configurado in DIAS:
            if _normalizar(dia) == _normalizar(dia_configurado):
                return dia_configurado
        raise ValueError("Seleccione un día entre lunes y domingo.")

    @staticmethod
    def _horario_configurado(hora):
        hora = hora.strip()
        if hora not in HORARIOS:
            raise ValueError("La hora no pertenece a los horarios configurados.")
        return hora

    @staticmethod
    def _especialidad_configurada(especialidad):
        for codigo, nombre in ESPECIALIDADES:
            if _normalizar(especialidad) == _normalizar(nombre):
                return codigo, nombre
        raise ValueError("Seleccione una especialidad configurada.")

    def _indice_dia(self, dia):
        return DIAS.index(self._dia_canonico(dia))

    def _indice_hora(self, hora):
        return HORARIOS.index(self._horario_configurado(hora))

    def _buscar_paciente(self, cedula):
        for paciente in self.__pacientes:
            if paciente.get_cedula() == cedula:
                return paciente
        return None

    def _buscar_turno(self, identificador):
        for turno in self.__turnos:
            if turno.get_identificador() == identificador:
                return turno
        return None

    def _turno_activo_en(self, dia, hora, ignorar_id=None):
        for turno in self.__turnos:
            if (
                turno.get_estado() == "Activo"
                and turno.get_dia() == dia
                and turno.get_hora() == hora
                and turno.get_identificador() != ignorar_id
            ):
                return True
        return False

    def registrar_turno(
        self, cedula, nombres, edad, especialidad, dia, hora, valor, prioritaria
    ):
        """Registra un paciente si es nuevo y asigna un turno disponible."""
        _validar_persona(cedula, nombres, edad)
        _validar_valor(valor)
        if not isinstance(prioritaria, bool):
            raise ValueError("La atención prioritaria debe ser sí o no.")
        dia = self._dia_canonico(dia)
        hora = self._horario_configurado(hora)
        codigo, especialidad = self._especialidad_configurada(especialidad)
        fila, columna = self._indice_dia(dia), self._indice_hora(hora)
        if not self.__matriz[fila][columna]:
            raise ValueError("El horario seleccionado ya está ocupado.")

        paciente = self._buscar_paciente(cedula)
        paciente_nuevo = paciente is None
        if paciente_nuevo:
            paciente = Paciente(cedula, nombres, edad)

        turno = Turno(
            self.__siguiente_id, paciente, codigo, especialidad, dia, hora,
            float(valor), prioritaria
        )
        if paciente_nuevo:
            self.__pacientes.append(paciente)
        self.__turnos.append(turno)
        self.__siguiente_id += 1
        self.__matriz[fila][columna] = False
        return turno

    def get_pacientes(self):
        return self.__pacientes.copy()

    def get_turnos(self):
        return self.__turnos.copy()

    def consultar_por_cedula(self, cedula):
        validar_cedula(cedula)
        return [
            turno for turno in self.__turnos
            if turno.get_paciente().get_cedula() == cedula
        ]

    def consultar_por_id(self, identificador):
        if not isinstance(identificador, int) or isinstance(identificador, bool):
            raise ValueError("El identificador debe ser un número entero.")
        turno = self._buscar_turno(identificador)
        if turno is None:
            raise LookupError("No existe un turno con ese identificador.")
        return turno

    def horarios_disponibles(self, dia):
        fila = self.__matriz[self._indice_dia(dia)]
        return [hora for indice, hora in enumerate(HORARIOS) if fila[indice]]

    def get_matriz(self):
        return [fila.copy() for fila in self.__matriz]

    def modificar_turno(
        self, identificador, especialidad=None, dia=None, hora=None, valor=None,
        prioritaria=None, nuevos_nombres=None, nueva_edad=None, nueva_cedula=None
    ):
        turno = self.consultar_por_id(identificador)
        if turno.get_estado() != "Activo":
            raise ValueError("No se puede modificar un turno cancelado.")
        nuevo_dia = self._dia_canonico(dia) if dia is not None else turno.get_dia()
        nueva_hora = self._horario_configurado(hora) if hora is not None else turno.get_hora()
        fila_nueva = self._indice_dia(nuevo_dia)
        columna_nueva = self._indice_hora(nueva_hora)
        if self._turno_activo_en(nuevo_dia, nueva_hora, ignorar_id=identificador):
            raise ValueError("El nuevo horario seleccionado ya está ocupado.")

        codigo_nuevo, nombre_nuevo = (
            self._especialidad_configurada(especialidad)
            if especialidad is not None
            else (turno.get_codigo_especialidad(), turno.get_especialidad())
        )
        if valor is not None:
            _validar_valor(valor)
        if prioritaria is not None and not isinstance(prioritaria, bool):
            raise ValueError("La atención prioritaria debe ser sí o no.")

        paciente = turno.get_paciente()
        cedula_final = nueva_cedula if nueva_cedula is not None else paciente.get_cedula()
        nombres_finales = nuevos_nombres if nuevos_nombres is not None else paciente.get_nombres()
        edad_final = nueva_edad if nueva_edad is not None else paciente.get_edad()
        _validar_persona(cedula_final, nombres_finales, edad_final)
        otro_paciente = self._buscar_paciente(cedula_final)
        if otro_paciente is not None and otro_paciente is not paciente:
            raise ValueError("La cédula ya pertenece a otro paciente.")

        fila_anterior = self._indice_dia(turno.get_dia())
        columna_anterior = self._indice_hora(turno.get_hora())
        paciente.set_cedula(cedula_final)
        paciente.set_nombres(nombres_finales)
        paciente.set_edad(edad_final)
        turno.set_especialidad(codigo_nuevo, nombre_nuevo)
        turno.set_horario(nuevo_dia, nueva_hora)
        if valor is not None:
            turno.set_valor(float(valor))
        if prioritaria is not None:
            turno.set_prioritaria(prioritaria)
        self.__matriz[fila_anterior][columna_anterior] = True
        self.__matriz[fila_nueva][columna_nueva] = False
        return turno

    def cancelar_turno(self, identificador):
        turno = self.consultar_por_id(identificador)
        if turno.get_estado() == "Cancelado":
            raise ValueError("El turno ya está cancelado.")
        turno.set_estado("Cancelado")
        self.__matriz[self._indice_dia(turno.get_dia())][
            self._indice_hora(turno.get_hora())
        ] = True
        return turno

    def mostrar_matriz(self):
        anchura = max(10, max(len(hora) for hora in HORARIOS) + 2)
        lineas = ["Día".ljust(13) + "".join(hora.center(anchura) for hora in HORARIOS)]
        for indice_dia, dia in enumerate(DIAS):
            estados = [
                ("LIBRE" if disponible else "OCUPADO").center(anchura)
                for disponible in self.__matriz[indice_dia]
            ]
            lineas.append(dia.ljust(13) + "".join(estados))
        return "\n".join(lineas)

    def generar_reporte(self):
        activos = [turno for turno in self.__turnos if turno.get_estado() == "Activo"]
        cancelados = len(self.__turnos) - len(activos)
        por_dia = [
            (dia, sum(1 for turno in activos if turno.get_dia() == dia))
            for dia in DIAS
        ]
        por_especialidad = [
            (
                especialidad,
                sum(1 for turno in activos if turno.get_especialidad() == especialidad),
            )
            for _, especialidad in ESPECIALIDADES
        ]
        pacientes_prioritarios = []
        for turno in activos:
            if turno.get_prioritaria():
                cedula = turno.get_paciente().get_cedula()
                if cedula not in pacientes_prioritarios:
                    pacientes_prioritarios.append(cedula)
        ocupados = sum(1 for fila in self.__matriz for disponible in fila if not disponible)
        total_horarios = len(DIAS) * len(HORARIOS)
        disponibles = total_horarios - ocupados
        porcentaje = ocupados / total_horarios * 100 if total_horarios else 0
        lineas = [
            "REPORTE DE RESUMEN",
            f"Pacientes registrados: {len(self.__pacientes)}",
            f"Turnos registrados (incluye cancelados): {len(self.__turnos)}",
            f"Turnos activos: {len(activos)}",
            f"Turnos cancelados: {cancelados}",
            "Turnos activos por día:",
        ]
        lineas.extend(f"  {dia}: {cantidad}" for dia, cantidad in por_dia)
        lineas.append("Turnos activos por especialidad:")
        lineas.extend(f"  {nombre}: {cantidad}" for nombre, cantidad in por_especialidad)
        lineas.extend(
            [
                f"Pacientes con atención prioritaria: {len(pacientes_prioritarios)}",
                f"Horarios disponibles: {disponibles}",
                f"Horarios ocupados: {ocupados}",
                f"Ocupación de agenda: {porcentaje:.2f}%",
            ]
        )
        return "\n".join(lineas)


def _leer_entero(mensaje, minimo=None, maximo=None):
    while True:
        try:
            valor = int(input(mensaje).strip())
            if minimo is not None and valor < minimo:
                raise ValueError
            if maximo is not None and valor > maximo:
                raise ValueError
            return valor
        except ValueError:
            print("Ingrese un número entero válido dentro del rango permitido.")


def _leer_valor(mensaje):
    while True:
        try:
            valor = float(input(mensaje).strip())
            _validar_valor(valor)
            return valor
        except ValueError as error:
            print(f"Valor no válido: {error}")


def _leer_si_no(mensaje):
    while True:
        try:
            return _convertir_si_no(input(mensaje))
        except ValueError as error:
            print(error)


def _convertir_si_no(respuesta):
    respuesta = _normalizar(respuesta)
    if respuesta in ("si", "s"):
        return True
    if respuesta in ("no", "n"):
        return False
    raise ValueError("Responda sí o no.")


def _elegir_dia():
    print("Días: " + ", ".join(DIAS))
    return input("Día: ").strip()


def _mostrar_turnos(turnos):
    if not turnos:
        print("No se encontraron turnos.")
        return
    for turno in turnos:
        print(turno.visualizar())


def _registrar(sistema):
    print("\nREGISTRO DE PACIENTE Y TURNO")
    cedula = input("Cédula: ").strip()
    nombres = input("Nombres y apellidos: ").strip()
    edad = _leer_entero("Edad (0-120): ", 0, 120)
    print("Especialidades: " + ", ".join(nombre for _, nombre in ESPECIALIDADES))
    especialidad = input("Especialidad: ").strip()
    dia, hora = _elegir_dia(), input(f"Hora ({', '.join(HORARIOS)}): ").strip()
    valor = _leer_valor("Valor de la consulta: $")
    prioritaria = _leer_si_no("¿Atención prioritaria? (sí/no): ")
    turno = sistema.registrar_turno(
        cedula, nombres, edad, especialidad, dia, hora, valor, prioritaria
    )
    print("Turno registrado: " + turno.visualizar())


def _modificar(sistema):
    identificador = _leer_entero("Identificador del turno: ", 1)
    turno = sistema.consultar_por_id(identificador)
    if turno.get_estado() != "Activo":
        raise ValueError("No se puede modificar un turno cancelado.")
    print("Deje vacío un campo para conservar su valor actual.")
    paciente = turno.get_paciente()
    nombres = input(f"Nombres [{paciente.get_nombres()}]: ").strip() or None
    edad_texto = input(f"Edad [{paciente.get_edad()}]: ").strip()
    edad = int(edad_texto) if edad_texto else None
    cedula = input(f"Cédula [{paciente.get_cedula()}]: ").strip() or None
    especialidad = input(f"Especialidad [{turno.get_especialidad()}]: ").strip() or None
    dia = input(f"Día [{turno.get_dia()}]: ").strip() or None
    hora = input(f"Hora [{turno.get_hora()}]: ").strip() or None
    valor_texto = input(f"Valor [{turno.get_valor():.2f}]: ").strip()
    valor = float(valor_texto) if valor_texto else None
    prioritaria_texto = input(
        f"Prioritaria (sí/no) [{'sí' if turno.get_prioritaria() else 'no'}]: "
    ).strip()
    prioritaria = _convertir_si_no(prioritaria_texto) if prioritaria_texto else None
    sistema.modificar_turno(
        identificador, especialidad, dia, hora, valor, prioritaria,
        nombres, edad, cedula
    )
    print("Turno modificado correctamente.")


def ejecutar_menu():
    sistema = SistemaClinica()
    opciones = {
        "1": ("Registrar paciente y asignar turno", lambda: _registrar(sistema)),
        "2": ("Visualizar todos los turnos", lambda: _mostrar_turnos(sistema.get_turnos())),
        "3": ("Consultar turno por cédula", lambda: _mostrar_turnos(
            sistema.consultar_por_cedula(input("Cédula: ").strip())
        )),
        "4": ("Mostrar matriz semanal", lambda: print(sistema.mostrar_matriz())),
        "5": ("Mostrar reporte de resumen", lambda: print(sistema.generar_reporte())),
        "6": ("Modificar información de un turno", lambda: _modificar(sistema)),
        "7": ("Cancelar un turno", lambda: _cancelar_desde_menu(sistema)),
        "8": ("Consultar horarios disponibles", lambda: print(
            ", ".join(sistema.horarios_disponibles(_elegir_dia())) or "No hay horarios disponibles."
        )),
    }
    while True:
        print("\n=== SISTEMA DE TURNOS DE LA CLÍNICA ===")
        for numero, (titulo, _) in opciones.items():
            print(f"{numero}. {titulo}")
        print("9. Salir del sistema")
        opcion = input("Seleccione una opción: ").strip()
        if opcion == "9":
            print("Sistema finalizado.")
            break
        if opcion not in opciones:
            print("Opción incorrecta. Seleccione del 1 al 9.")
            continue
        try:
            opciones[opcion][1]()
        except (ValueError, LookupError) as error:
            print(f"No se pudo completar la operación: {error}")


def _cancelar_desde_menu(sistema):
    identificador = _leer_entero("Identificador del turno: ", 1)
    turno = sistema.consultar_por_id(identificador)
    if _leer_si_no(f"¿Confirma cancelar el turno #{identificador}? (sí/no): "):
        sistema.cancelar_turno(identificador)
        print("Turno cancelado; el horario quedó disponible.")
    else:
        print("Cancelación no realizada.")


if __name__ == "__main__":
    ejecutar_menu()
