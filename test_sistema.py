"""Pruebas automatizadas de las operaciones principales del sistema."""

import unittest

from main import HORARIOS, SistemaClinica


# Identificadores ficticios con dígito verificador válido para las pruebas.
CEDULA_PRUEBA = "0102030400"


def crear_sistema_con_turno():
    sistema = SistemaClinica()
    turno = sistema.registrar_turno(
        CEDULA_PRUEBA, "Ana Ejemplo", 30, "Medicina general",
        "Lunes", HORARIOS[0], 25.0, False
    )
    return sistema, turno


class PruebasSistemaClinica(unittest.TestCase):
    def test_registrar_turno_ocupa_matriz_y_reutiliza_paciente(self):
        sistema, turno = crear_sistema_con_turno()
        sistema.registrar_turno(
            CEDULA_PRUEBA, "Nombre ignorado", 99, "Pediatría",
            "Martes", HORARIOS[1], 30.0, True
        )
        self.assertEqual(turno.get_identificador(), 1)
        self.assertEqual(len(sistema.get_pacientes()), 1)
        self.assertEqual(len(sistema.get_turnos()), 2)
        self.assertFalse(sistema.get_matriz()[0][0])

    def test_consultar_turnos_por_cedula(self):
        sistema, _ = crear_sistema_con_turno()
        encontrados = sistema.consultar_por_cedula(CEDULA_PRUEBA)
        self.assertEqual(len(encontrados), 1)
        self.assertEqual(encontrados[0].get_paciente().get_nombres(), "Ana Ejemplo")

    def test_rechazar_horario_ocupado(self):
        sistema, _ = crear_sistema_con_turno()
        with self.assertRaisesRegex(ValueError, "ocupado"):
            sistema.registrar_turno(
                "0102030418", "Luis Ejemplo", 25, "Pediatría",
                "Lunes", HORARIOS[0], 20, False
            )
        self.assertEqual(len(sistema.get_turnos()), 1)

    def test_rechazar_edad_no_valida(self):
        with self.assertRaisesRegex(ValueError, "edad"):
            SistemaClinica().registrar_turno(
                CEDULA_PRUEBA, "Ana Ejemplo", -1, "Medicina general",
                "Lunes", HORARIOS[0], 25, False
            )

    def test_rechazar_valor_no_numerico_o_negativo(self):
        sistema = SistemaClinica()
        with self.assertRaises(ValueError):
            sistema.registrar_turno(
                CEDULA_PRUEBA, "Ana Ejemplo", 30, "Medicina general",
                "Lunes", HORARIOS[0], "no-numérico", False
            )
        with self.assertRaisesRegex(ValueError, "no negativo"):
            sistema.registrar_turno(
                CEDULA_PRUEBA, "Ana Ejemplo", 30, "Medicina general",
                "Lunes", HORARIOS[0], -2.0, False
            )

    def test_modificar_turno_mueve_reserva_y_actualiza_matriz(self):
        sistema, turno = crear_sistema_con_turno()
        sistema.modificar_turno(
            turno.get_identificador(), dia="Martes", hora=HORARIOS[2],
            nuevos_nombres="Ana Actualizada", nueva_edad=31
        )
        matriz = sistema.get_matriz()
        self.assertTrue(matriz[0][0])
        self.assertFalse(matriz[1][2])
        self.assertEqual(turno.get_dia(), "Martes")
        self.assertEqual(turno.get_paciente().get_nombres(), "Ana Actualizada")

    def test_rechazar_modificacion_a_horario_ocupado_sin_cambiar_original(self):
        sistema, primero = crear_sistema_con_turno()
        segundo = sistema.registrar_turno(
            "0102030418", "Luis Ejemplo", 25, "Pediatría",
            "Martes", HORARIOS[1], 20, False
        )
        with self.assertRaisesRegex(ValueError, "ocupado"):
            sistema.modificar_turno(primero.get_identificador(), dia="Martes", hora=HORARIOS[1])
        self.assertEqual(primero.get_dia(), "Lunes")
        self.assertFalse(sistema.get_matriz()[1][1])
        self.assertEqual(segundo.get_dia(), "Martes")

    def test_cancelar_conserva_historial_y_libera_matriz(self):
        sistema, turno = crear_sistema_con_turno()
        sistema.cancelar_turno(turno.get_identificador())
        self.assertEqual(len(sistema.get_turnos()), 1)
        self.assertEqual(turno.get_estado(), "Cancelado")
        self.assertTrue(sistema.get_matriz()[0][0])
        self.assertIn(HORARIOS[0], sistema.horarios_disponibles("lunes"))

    def test_reporte_calcula_resumen_desde_datos(self):
        sistema, _ = crear_sistema_con_turno()
        reporte = sistema.generar_reporte()
        self.assertIn("Pacientes registrados: 1", reporte)
        self.assertIn("Turnos activos: 1", reporte)
        self.assertIn("Horarios ocupados: 1", reporte)
        self.assertIn("Ocupación de agenda: 2.38%", reporte)


if __name__ == "__main__":
    unittest.main()
