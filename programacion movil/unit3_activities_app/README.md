# Actividades PMDM - Unidades 3 y 4

App de Flutter con las actividades de las unidades 3 y 4. Al abrirla aparece un menú con todas.

## Ejecutar

```
flutter pub get
flutter run
```

En web, para que los datos de Drift no se borren al cerrar:

```
flutter run -d web-server --web-port=5000
```

En Windows de escritorio hace falta tener activado el "Modo de desarrollador".

Si se cambia la tabla de Drift hay que regenerar el código:

```
dart run build_runner build --delete-conflicting-outputs
```

## Unidad 3

| Nº | Actividad | Código en `lib/unit3/` |
|---|---|---|
| 1 | Contador con restar y reset | `act01_contador.dart` |
| 2 | Texto en el body y `Align` | `act02_align.dart` |
| 3 | AppBar con sus elementos | `act03_appbar.dart` |
| 4 | Cambiar el color de fondo | `act04_color_fondo.dart` |
| 5 | FutureBuilder con la API healthys | `act05_future_builder.dart` |
| 6 | Una pantalla por endpoint | `act06_pantallas_endpoints/` |
| 7 | Una pantalla que recibe el URI | `act07_pantalla_uri/` |
| 8 | Refactorizar en carpetas | `utils/` y la organización de `lib/` |
| 9 | Elegir color y devolverlo con `pop` | `act09_cambiar_color/` |
| 10 | NavigationBar y NavigationRail | `act10_navegacion/` |
| 11 | Diálogo de número par | `act10_navegacion/screen_3.dart` |
| 12 | go_router con `/Screen/:nombre` | `act12_go_router_nombre/` |
| 13 | ShellRoute con cuatro pantallas | `act13_shell_route/` |

## Unidad 4

| Nº | Actividad | Código en `lib/unit4/` |
|---|---|---|
| 1 | ValueNotifier | `act01_value_notifier/` |
| 2 | Riverpod | `act02_riverpod/` |
| 3 | AsyncNotifier | `act03_async_notifier/` |
| 4 | Quickstart de Supabase | Pendiente |
| 5 | Drift: componentes de ordenador | `act05_drift/` |
| 6 | Ampliación: revista (opcional) | No realizada |

## Estructura

```
lib/
├── main.dart          Punto de entrada (ProviderScope y MaterialApp.router)
├── menu_screen.dart   Menú de actividades
├── routing/           Rutas de go_router
├── unit3/
└── unit4/
```
