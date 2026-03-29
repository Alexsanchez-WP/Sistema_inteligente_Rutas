"""
Sistema inteligente de rutas para transporte publico basado en reglas de negocio.

Este programa incluye:
1) Estructura de datos para red de transporte.
2) Sistema simple de reglas de negocio (base de conocimiento).
3) Algoritmo de ruta óptima (Dijkstra con costo ajustado por reglas).
"""

from dataclasses import dataclass
from heapq import heappop, heappush
from math import inf
from typing import Callable, Dict, List, Optional, Sequence, Tuple


@dataclass(frozen=True)
class Segmento:
    """Conexión dirigida entre dos estaciones."""

    origen: str
    destino: str
    linea: str
    tiempo_min: float
    accesible: bool = True


@dataclass
class ContextoConsulta:
    """Contexto dinámico usado por las reglas."""

    hora_pico: bool
    requiere_accesibilidad: bool
    max_transbordos: int
    prioridad_tiempo: float = 1.0


@dataclass
class EstadoRuta:
    """Estado parcial durante el cálculo de ruta."""

    estacion: str
    costo_acumulado: float
    transbordos: int
    linea_anterior: Optional[str]
    ruta: List[Segmento]


Regla = Callable[[Segmento, EstadoRuta, ContextoConsulta], float]


class BaseConocimiento:
    def __init__(self, reglas: Optional[Sequence[Regla]] = None) -> None:
        self.reglas: List[Regla] = list(reglas or [])

    def agregar_regla(self, regla: Regla) -> None:
        self.reglas.append(regla)

    def evaluar(self, segmento: Segmento, estado: EstadoRuta, ctx: ContextoConsulta) -> float:
        ajuste_total = 0.0
        for regla in self.reglas:
            ajuste = regla(segmento, estado, ctx)
            ajuste_total += ajuste
        return ajuste_total


class PlanificadorRutas:
    def __init__(self, segmentos: Sequence[Segmento], base_conocimiento: BaseConocimiento) -> None:
        self.base_conocimiento = base_conocimiento
        self.grafo: Dict[str, List[Segmento]] = {}
        for s in segmentos:
            self.grafo.setdefault(s.origen, []).append(s)

    def _costo_base(self, segmento: Segmento, ctx: ContextoConsulta) -> float:
        costo_tiempo = segmento.tiempo_min * ctx.prioridad_tiempo
        total = costo_tiempo
        return total

    def mejor_ruta(self, origen: str, destino: str, ctx: ContextoConsulta) -> Tuple[List[Segmento], float]:
        """
        Calcula la mejor ruta desde origen hasta destino,
        combinando costo base mas ajustes de reglas.
        """
        heap: List[Tuple[float, int, EstadoRuta]] = []
        contador = 0

        estado_inicial = EstadoRuta(
            estacion=origen,
            costo_acumulado=0.0,
            transbordos=0,
            linea_anterior=None,
            ruta=[],
        )
        heappush(heap, (0.0, contador, estado_inicial))

        mejor_costo_por_estado: Dict[Tuple[str, Optional[str], int], float] = {
            (origen, None, 0): 0.0
        }

        iteracion = 0

        while heap:
            print(heap)
            iteracion += 1
            costo_actual, _, estado = heappop(heap)
            if estado.estacion == destino:
                return estado.ruta, costo_actual

            if costo_actual > estado.costo_acumulado:
                continue

            vecinos = self.grafo.get(estado.estacion, [])

            for i, seg in enumerate(vecinos, start=1):
                nuevo_transbordo = estado.transbordos
                if estado.linea_anterior is not None and estado.linea_anterior != seg.linea:
                    nuevo_transbordo += 1

                if nuevo_transbordo > ctx.max_transbordos:
                    continue

                costo = self._costo_base(seg, ctx)
                ajuste = self.base_conocimiento.evaluar(seg, estado, ctx)
                nuevo_costo = costo_actual + costo + ajuste

                llave_estado = (seg.destino, seg.linea, nuevo_transbordo)
                mejor_previo = mejor_costo_por_estado.get(llave_estado, inf)

                if nuevo_costo >= mejor_previo:
                    continue

                mejor_costo_por_estado[llave_estado] = nuevo_costo
                contador += 1
                nuevo_estado = EstadoRuta(
                    estacion=seg.destino,
                    costo_acumulado=nuevo_costo,
                    transbordos=nuevo_transbordo,
                    linea_anterior=seg.linea,
                    ruta=estado.ruta + [seg],
                )
                heappush(heap, (nuevo_costo, contador, nuevo_estado))

        return [], inf


# Reglas de negocio

def regla_evitar_hora_pico(segmento: Segmento, _estado: EstadoRuta, ctx: ContextoConsulta) -> float:    
    """Penaliza líneas muy congestionadas durante hora pico."""
    vias_congestionadas = {"Via_1", "Via_3"}
    aplica = ctx.hora_pico and segmento.linea in vias_congestionadas
    valor = 4.0 if aplica else 0.0
    return valor


def regla_accesibilidad(segmento: Segmento, _estado: EstadoRuta, ctx: ContextoConsulta) -> float:
    """Impone penalización muy alta a segmentos no accesibles si el usuario lo requiere."""
    aplica = ctx.requiere_accesibilidad and not segmento.accesible
    valor = 1_000.0 if aplica else 0.0
    return valor


def regla_penalizar_transbordo(segmento: Segmento, estado: EstadoRuta, _ctx: ContextoConsulta) -> float:
    """Penaliza cambio de línea para preferir rutas directas cuando sea posible."""
    aplica = bool(
        estado.linea_anterior and estado.linea_anterior != segmento.linea)
    valor = 2.5 if aplica else 0.0
    return valor


# Grafo de ciudades

def grafo_ciudades() -> List[Segmento]:
    return [
        Segmento("Medellin", "Bello", "Via_1", tiempo_min=14, accesible=True),
        Segmento("Bello", "Copacabana", "Via_1", tiempo_min=10, accesible=True),
        Segmento("Copacabana", "Girardota", "Via_1", tiempo_min=11, accesible=True),
        Segmento("Medellin", "Itagui", "Via_2", tiempo_min=13, accesible=True),
        Segmento("Itagui", "Sabaneta", "Via_2", tiempo_min=7, accesible=True),
        Segmento("Sabaneta", "La Estrella", "Via_2", tiempo_min=8, accesible=True),
        Segmento("Medellin", "Rionegro", "Via_3", tiempo_min=45, accesible=True),
        Segmento("Rionegro", "Marinilla", "Via_3", tiempo_min=16, accesible=True),
        Segmento("Itagui", "Envigado", "Via_4", tiempo_min=9, accesible=True),
        Segmento("Envigado", "Medellin", "Via_4", tiempo_min=11, accesible=False),
        Segmento("Bello", "Medellin", "Via_1", tiempo_min=14, accesible=True),
        Segmento("Sabaneta", "Itagui", "Via_2", tiempo_min=7, accesible=True),
        Segmento("Rionegro", "Medellin", "Via_3", tiempo_min=45, accesible=True),
    ]


def imprimir_resultado(origen: str, destino: str, ruta: Sequence[Segmento], costo: float) -> None:
    if not ruta:
        print(f"No se encontró ruta desde {origen} hasta {destino}.")
        return

    print(f"Mejor ruta desde {origen} hasta {destino}:")
    tiempo_total = 0.0
    for i, paso in enumerate(ruta, start=1):
        tiempo_total += paso.tiempo_min
        print(
            f"  Paso {i}: {paso.origen} -> {paso.destino} "
            f"(línea={paso.linea}, tiempo={paso.tiempo_min} min, "
            f"accesible={paso.accesible})"
        )
    print(f"Tiempo total bruto: {tiempo_total:.2f} min")
    print(f"Costo total optimizado: {costo:.2f}")


def main() -> None:
    red = grafo_ciudades()

    base = BaseConocimiento()
    base.agregar_regla(regla_evitar_hora_pico)
    base.agregar_regla(regla_accesibilidad)
    base.agregar_regla(regla_penalizar_transbordo)

    planificador = PlanificadorRutas(red, base)

    contexto = ContextoConsulta(
        hora_pico=True,
        requiere_accesibilidad=True,
        max_transbordos=2,
        prioridad_tiempo=0.4,
    )

    origen = "Medellin"
    destino = "La Estrella"
    ruta, costo = planificador.mejor_ruta(origen, destino, contexto)
    imprimir_resultado(origen, destino, ruta, costo)


if __name__ == "__main__":
    main()
