# Sistema Inteligente de Rutas para Transporte Público

## Descripción

Sistema inteligente de planificación de rutas para transporte público basado en **algoritmo de Dijkstra** combinado con **reglas de negocio dinámicas**. El sistema calcula la mejor ruta entre dos ciudades/estaciones considerando múltiples factores como:

- **Tiempo de viaje**
- **Accesibilidad de la ruta**
- **Congestión en hora pico**
- **Minimización de transbordos** (cambios de línea)

## Características Principales

- **Algoritmo de Dijkstra optimizado** - Encuentra la ruta más eficiente  
- **Base de conocimiento con reglas** - Aplica reglas de negocio dinámicas  
- **Contexto de consulta flexible** - Parámetros ajustables según necesidades  
- **Penalizaciones inteligentes** - Ajusta costos según condiciones del viaje  
- **Red de transporte configurable** - Fácil de adaptar a diferentes ciudades  

## Estructura del Código

### Clases Principales

- **`Segmento`**: Representa una conexión dirigida entre dos estaciones
  - `origen`, `destino`: Estaciones conectadas
  - `linea`: Identificador de la línea de transporte
  - `tiempo_min`: Tiempo de viaje en minutos
  - `accesible`: Indica si el segmento es accesible

- **`ContextoConsulta`**: Contexto dinámico para evaluar reglas
  - `hora_pico`: Boolean para indicar congestión
  - `requiere_accesibilidad`: Si la ruta debe ser accesible
  - `max_transbordos`: Máximo número de cambios de línea permitidos
  - `prioridad_tiempo`: Factor multiplicador del tiempo (0-1)

- **`BaseConocimiento`**: Sistema de reglas de negocio
  - Permite agregar múltiples reglas dinámicamente
  - Evalúa todas las reglas para calcular ajustes de costo

- **`PlanificadorRutas`**: Orquestador principal
  - Construye el grafo de estaciones
  - Calcula la mejor ruta usando Dijkstra + reglas

### Reglas Implementadas

1. **`regla_evitar_hora_pico()`** - Penaliza líneas congestionadas durante hora pico
2. **`regla_accesibilidad()`** - Penaliza fuertemente segmentos no accesibles si es requerido
3. **`regla_penalizar_transbordo()`** - Penaliza cambios de línea para preferir rutas directas

## Cómo Utilizar

### Requisitos

- Python 3.7+
- Sin dependencias externas (solo librerías estándar)

### Ejecución Básica

```bash
python app.py
```

El script se ejecutará con la configuración por defecto y mostrará la mejor ruta desde Medellín hasta La Estrella.

### Personalización

Para usar el sistema con otros parámetros, modifica la función `main()`:

```python
def main() -> None:
    # 1. Crear la red de transporte
    red = grafo_ciudades()

    # 2. Crear base de conocimiento y agregar reglas
    base = BaseConocimiento()
    base.agregar_regla(regla_evitar_hora_pico)
    base.agregar_regla(regla_accesibilidad)
    base.agregar_regla(regla_penalizar_transbordo)

    # 3. Crear planificador
    planificador = PlanificadorRutas(red, base)

    # 4. Configurar contexto (parámetros de búsqueda)
    contexto = ContextoConsulta(
        hora_pico=True,                    # ¿Es hora pico?
        requiere_accesibilidad=True,       # ¿Se requiere accesibilidad?
        max_transbordos=2,                 # Máximo de cambios de línea
        prioridad_tiempo=0.4,              # Factor de tiempo (0.4 = menos importante)
    )

    # 5. Buscar ruta
    origen = "Medellin"
    destino = "La Estrella"
    ruta, costo = planificador.mejor_ruta(origen, destino, contexto)
    
    # 6. Mostrar resultado
    imprimir_resultado(origen, destino, ruta, costo)
```

### Crear una Red Personalizada

Modifica la función `grafo_ciudades()` para agregar tus propias estaciones:

```python
def grafo_ciudades() -> List[Segmento]:
    return [
        Segmento("CiudadA", "CiudadB", "Linea_1", tiempo_min=20, accesible=True),
        Segmento("CiudadB", "CiudadC", "Linea_1", tiempo_min=15, accesible=False),
        # ... más segmentos
    ]
```

### Agregar Nuevas Reglas

```python
def regla_custom(segmento: Segmento, estado: EstadoRuta, ctx: ContextoConsulta) -> float:
    """Tu lógica aquí"""
    condicion = ctx.algunaParametro and segmento.linea == "CiertoValor"
    return 5.0 if condicion else 0.0

# En main():
base.agregar_regla(regla_custom)
```

## Ejemplo de Salida

```
Mejor ruta desde Medellin hasta La Estrella:
  Paso 1: Medellin -> Itagui (línea=Via_2, tiempo=13 min, accesible=True)
  Paso 2: Itagui -> Sabaneta (línea=Via_2, tiempo=7 min, accesible=True)
  Paso 3: Sabaneta -> La Estrella (línea=Via_2, tiempo=8 min, accesible=True)
Tiempo total bruto: 28.00 min
Costo total optimizado: 14.80
```

## Parámetros de Contexto Explicados

| Parámetro | Tipo | Rango | Descripción |
|-----------|------|-------|-------------|
| `hora_pico` | bool | True/False | Activa penalizaciones por congestión |
| `requiere_accesibilidad` | bool | True/False | Obliga a usar solo segmentos accesibles |
| `max_transbordos` | int | 0-10 | Límite máximo de cambios de línea |
| `prioridad_tiempo` | float | 0.0-1.0 | Peso del tiempo (menor = menos importante) |

## Notas Técnicas

- El algoritmo usa un **heap (cola de prioridad)** para eficiencia
- Las reglas se aplican como **penalizaciones aditivas** al costo base
- El sistema previene **ciclos infinitos** comparando estados con clave `(estacion, linea, transbordos)`
- Complejidad: O((V + E) log V) donde V es estaciones y E es segmentos
