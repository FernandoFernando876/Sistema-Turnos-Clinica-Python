# Sistema de gestión de turnos de una clínica

Proyecto académico de consola para la asignatura Estructura de Datos de la Universidad Estatal Amazónica. Administra pacientes y reservas ficticias durante los siete días de la semana, con Python, programación orientada a objetos, vectores y una matriz semanal de disponibilidad. No representa horarios ni datos oficiales de una clínica real.

## Características

- Registro de pacientes y turnos; un paciente existente puede tener varios turnos sin duplicar su ficha.
- Consulta por cédula, listado histórico, modificación y cancelación de turnos.
- Agenda semanal actualizada al registrar, mover y cancelar una reserva.
- Reporte calculado desde los datos actuales y desde la matriz.
- Validación de cédula ecuatoriana (10 dígitos y dígito verificador), edad, valor, día, horario y especialidad.
- Sin base de datos, interfaz gráfica ni dependencias externas. Los datos se conservan solo mientras el programa está en ejecución.

## Requisitos y ejecución

Se requiere Python 3.8 o posterior. No hay paquetes que instalar.

```text
python main.py
```

Para ejecutar las pruebas automatizadas:

```text
python -m unittest -v
```

## Organización de archivos

| Archivo | Función |
|---|---|
| `main.py` | Clases del dominio, vectores, matriz, validaciones y menú interactivo. |
| `test_sistema.py` | Nueve pruebas automatizadas de registro, consulta, errores, modificación, cancelación y reporte. |

## Uso del programa

El menú presenta las nueve opciones solicitadas: registrar paciente y turno; listar turnos; consultar por cédula; mostrar matriz; mostrar reporte; modificar; cancelar; consultar horarios disponibles y salir. Para registrar se elige una especialidad configurada, un día y una hora de la lista. Para cancelar, el sistema solicita confirmación. Las entradas numéricas de edad y valor durante el registro se vuelven a solicitar si no son válidas; los errores de validación en las demás operaciones se informan y el menú continúa.

Horarios ficticios iniciales —configurables en las constantes `HORARIOS` y `DIAS` de `main.py`—:

```text
08:00, 09:00, 10:00, 11:00, 14:00, 15:00
```

Especialidades ficticias: Medicina general (M), Pediatría (P), Odontología (O) y Cardiología (C). Ejemplo de registro para una demostración: cédula ficticia válida `0102030400`, nombre `Ana Ejemplo`, edad `30`, especialidad `Medicina general`, día `Lunes`, hora `08:00`, valor `25.00`, prioridad `no`. No se incluye información personal real.

## Datos y tipos

| Dato | Tipo | Ejemplo | Justificación |
|---|---|---|---|
| Cédula | `str` | `"0102030400"` | Conserva los diez dígitos y permite validar el formato y verificador. |
| Nombres y apellidos | `str` | `"Ana Ejemplo"` | Texto identificativo del paciente. |
| Edad | `int` | `30` | Cantidad entera, validada entre 0 y 120. |
| Identificador de turno | `int` | `1` | Identifica cada reserva. |
| Código de especialidad | `str` (un carácter) | `"M"` | Identificador corto junto al nombre de especialidad. |
| Especialidad, día y hora | `str` | `"Pediatría"`, `"Lunes"`, `"08:00"` | Descripción y etiquetas de la agenda. |
| Valor | `float` | `25.0` | Representa el valor monetario como número decimal. |
| Atención prioritaria | `bool` | `True` / `False` | Representa la respuesta sí/no. |
| Disponibilidad | `bool` | `True` = libre | Cada celda de la matriz indica si el horario está disponible. |
| Estado | `str` | `"Activo"` / `"Cancelado"` | Mantiene el estado y el historial de la reserva. |

La conversión numérica real ocurre al registrar y modificar: `float(valor)` guarda el importe con tipo decimal después de validarlo. En el menú, `int(...)` y `float(...)` convierten las entradas de texto a tipos numéricos y manejan entradas no convertibles.

## Estructuras de datos

- **Vector de pacientes (`__pacientes`)**: lista de objetos `Paciente`. Se recorre para localizar y reutilizar una ficha por cédula y para calcular el total de pacientes.
- **Vector de turnos (`__turnos`)**: lista de objetos `Turno`. Se recorre en consultas, listado, modificación, cancelación y reportes. Los cancelados permanecen para conservar el historial.
- **Matriz (`__matriz`)**: lista de siete listas booleanas; cada fila corresponde en orden a lunes–domingo y cada columna a un horario de `HORARIOS`. `True` significa libre y `False`, ocupado. Solo los turnos activos ocupan celdas. La misma matriz se consulta para mostrar disponibilidad y se cuenta para calcular horarios libres, ocupados y porcentaje de ocupación.

Las reservas no dependen solo de la matriz: el sistema verifica el estado activo de los turnos para impedir una colisión y mantiene ambas representaciones sincronizadas. Al mover un turno, comprueba el destino antes de cambiar nada; si está ocupado, conserva reserva y matriz originales.

### Comparación de estructuras

| Estructura | Función | Ventajas | Desventajas | Justificación |
|---|---|---|---|---|
| Vector/lista | Mantener los objetos pacientes y turnos. | Tamaño dinámico, recorrido sencillo y representa directamente las colecciones requeridas. | Búsqueda lineal; no está optimizado para grandes volúmenes. | Es el vector requerido por la guía y sirve a las operaciones reales de gestión. |
| Matriz/listas anidadas | Disponibilidad día × horario. | Visualiza y consulta de forma directa todas las combinaciones semanales. | Cambiar días u horarios requiere mantener la configuración alineada. | Representa explícitamente las siete filas y el estado de cada horario. |
| Objetos/clases | Agrupar atributos y comportamiento de pacientes/turnos/sistema. | Encapsula validación y operaciones relacionadas; facilita comprender responsabilidades. | Requiere definir clases y métodos adicionales frente a datos simples. | Modela los registros y separa datos personales, reservas y administración. |

## Clases y relación

```mermaid
classDiagram
    class Paciente {
      -str cedula
      -str nombres
      -int edad
      +get_cedula()
      +set_cedula(cedula)
      +get_nombres()
      +set_nombres(nombres)
      +get_edad()
      +set_edad(edad)
      +visualizar()
    }
    class Turno {
      -int identificador
      -Paciente paciente
      -str codigo_especialidad
      -str especialidad
      -str dia
      -str hora
      -float valor
      -bool prioritaria
      -str estado
      +visualizar()
    }
    class SistemaClinica {
      -list pacientes
      -list turnos
      -list matriz
      +registrar_turno(...)
      +consultar_por_cedula(cedula)
      +modificar_turno(...)
      +cancelar_turno(identificador)
      +horarios_disponibles(dia)
      +mostrar_matriz()
      +generar_reporte()
    }
    SistemaClinica "1" o-- "0..*" Paciente : vector
    SistemaClinica "1" o-- "0..*" Turno : vector
    Turno "*" --> "1" Paciente : referencia
```

`Paciente` guarda y valida su información personal mediante atributos privados con prefijo `__` y métodos getters/setters. `Turno` relaciona una reserva con el objeto paciente y ofrece su visualización y acceso/modificación controlados. `SistemaClinica` posee los vectores, la matriz y las operaciones; una reserva referencia al paciente en vez de copiar su información. Los métodos de modificación personal del paciente se utilizan al editar un turno.

## Validaciones y reglas

- La cédula debe tener diez dígitos, provincia ecuatoriana entre 01 y 24, tercer dígito permitido y dígito verificador correcto.
- Nombres y apellidos no pueden quedar vacíos. Edad es un entero entre 0 y 120.
- El valor debe ser numérico, finito y no negativo.
- Solo se aceptan los siete días, horarios y especialidades definidos en las constantes.
- Se rechaza una reserva en una celda ocupada. Una cédula existente reutiliza el objeto paciente.
- Los turnos cancelados conservan su registro y liberan la celda; no se pueden volver a cancelar ni modificar.
- Si la actualización personal intentara asignar la cédula de otro paciente, la operación se rechaza.

## Pruebas ejecutadas

Comando: `python -m unittest -v`. Resultado observado: **9 pruebas ejecutadas, todas aprobadas**. Los datos utilizados son ficticios.

| Número | Descripción | Datos de entrada | Resultado esperado | Resultado obtenido |
|---:|---|---|---|---|
| 1 | Registro correcto y reutilización del paciente | Cédula `0102030400`, turno lunes 08:00 y segundo turno martes 09:00 | Dos turnos, una ficha y las dos celdas ocupadas | Aprobado: las aserciones verificaron los tres resultados |
| 2 | Consulta de turnos por cédula | Cédula `0102030400` registrada | Encontrar el turno y nombre asociado | Aprobado: se encontró el turno de Ana Ejemplo |
| 3 | Intento de reservar horario ocupado | Otro paciente intenta lunes 08:00 | Rechazo sin agregar otro turno | Aprobado: excepción esperada y vector sin cambios |
| 4 | Edad no válida | Edad `-1` | Rechazo de la operación | Aprobado: se produjo el error de validación esperado |
| 5 | Valor de consulta incorrecto | Texto `"no-numérico"` y valor `-2.00` | Rechazar texto no numérico y cantidad negativa | Aprobado: ambas entradas se rechazaron |
| 6 | Modificar turno y datos personales | Mover lunes 08:00 a martes 10:00; actualizar nombre y edad | Liberar origen, ocupar destino y modificar la ficha | Aprobado: estado de matriz y datos verificados |
| 7 | Modificar hacia una celda ocupada | Mover a martes 09:00 ya reservado | Rechazar y preservar horario/matriz originales | Aprobado: reserva original permaneció intacta |
| 8 | Cancelar turno | Cancelar turno activo lunes 08:00 | Mantener historial, marcar cancelado y liberar horario | Aprobado: historial y disponibilidad verificados |
| 9 | Generar reporte | Un turno activo en una agenda de 42 celdas | Totales y ocupación calculados desde datos/matriz | Aprobado: 1 ocupado y 2.38% de ocupación |

## Uso de inteligencia artificial

- **Agente:** GitHub Copilot (asistente de programación).
- **Finalidad:** apoyar el análisis, diseño, implementación de clases y estructuras, validaciones, pruebas y documentación.
- **Instrucción principal:** desarrollar una aplicación académica de consola en Python que gestione pacientes y turnos semanales con vectores, matriz, POO, validaciones, pruebas y README.
- **Estimación de código generado por IA:** aproximadamente 95% de la primera versión de los archivos `main.py` y `test_sistema.py`; el porcentaje es una estimación, no una medición automática. Debe revisarse, comprenderse y adecuarse por el estudiante antes de entregar.
- **Verificación realizada:** compilación con `python -m py_compile main.py test_sistema.py` y ejecución de `python -m unittest -v`; las nueve pruebas automatizadas finalizaron correctamente. La tabla de casos refleja esas aserciones. La verificación no sustituye la revisión académica ni una prueba manual de cada interacción de consola.

## Lista de comprobación de la guía

| Requisito | Estado |
|---|---|
| Siete días y horarios configurables | Cumplido |
| Vectores reales de pacientes y turnos | Cumplido |
| Matriz 7 × horarios integrada a operaciones y reporte | Cumplido |
| Clases `Paciente`, `Turno` y `SistemaClinica` con encapsulamiento | Cumplido |
| Tipos de datos solicitados y conversión funcional | Cumplido |
| Nueve opciones del menú conectadas al sistema | Cumplido |
| Registro, consulta, edición, cancelación y disponibilidad | Cumplido |
| Reporte calculado desde vectores y matriz | Cumplido |
| Validaciones y recuperación de entradas incorrectas | Cumplido |
| Casos de prueba solicitados y operaciones de modificación/cancelación | Cumplido |
| Documentación de estructuras, clases y tipos de datos | Cumplido |
| README y estructura lista para publicar en GitHub | Cumplido |
| Verificación automatizada ejecutada | Cumplido |
