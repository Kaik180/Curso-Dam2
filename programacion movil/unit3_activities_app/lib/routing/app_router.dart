import 'package:go_router/go_router.dart';
import 'package:unit3_activities_app/menu_screen.dart';
import 'package:unit3_activities_app/unit3/act01_contador.dart';
import 'package:unit3_activities_app/unit3/act02_align.dart';
import 'package:unit3_activities_app/unit3/act03_appbar.dart';
import 'package:unit3_activities_app/unit3/act04_color_fondo.dart';
import 'package:unit3_activities_app/unit3/act05_future_builder.dart';
import 'package:unit3_activities_app/unit3/act06_pantallas_endpoints/entrants_screen.dart';
import 'package:unit3_activities_app/unit3/act07_pantalla_uri/inicio_screen.dart';
import 'package:unit3_activities_app/unit3/act09_cambiar_color/principal_screen.dart';
import 'package:unit3_activities_app/unit3/act10_navegacion/navigation_bar_screen.dart';
import 'package:unit3_activities_app/unit3/act10_navegacion/navigation_rail_screen.dart';
import 'package:unit3_activities_app/unit3/act12_go_router_nombre/nombre_screen.dart';
import 'package:unit3_activities_app/unit3/act13_shell_route/act13_routes.dart';
import 'package:unit3_activities_app/unit4/act01_value_notifier/nombre_screens.dart';
import 'package:unit3_activities_app/unit4/act02_riverpod/riverpod_screens.dart';
import 'package:unit3_activities_app/unit4/act03_async_notifier/api_screens.dart';
import 'package:unit3_activities_app/unit4/act05_drift/componentes_screen.dart';

final GoRouter appRouter = GoRouter(
  initialLocation: "/",
  routes: [
    GoRoute(path: "/", builder: (context, state) => const MenuScreen()),

    // UNIT 03
    GoRoute(path: "/u3/act01", builder: (context, state) => const Act01Contador()),
    GoRoute(path: "/u3/act02", builder: (context, state) => const Act02Align()),
    GoRoute(path: "/u3/act03", builder: (context, state) => const Act03AppBar()),
    GoRoute(path: "/u3/act04", builder: (context, state) => const Act04ColorFondo()),
    GoRoute(path: "/u3/act05", builder: (context, state) => const Act05FutureBuilder()),
    GoRoute(path: "/u3/act06", builder: (context, state) => const EntrantsScreen()),
    GoRoute(path: "/u3/act07", builder: (context, state) => const InicioScreen()),
    GoRoute(path: "/u3/act09", builder: (context, state) => const PrincipalScreen()),
    GoRoute(path: "/u3/act10/bar", builder: (context, state) => const NavigationBarScreen()),
    GoRoute(path: "/u3/act10/rail", builder: (context, state) => const NavigationRailScreen()),
    // Actividad 12: ruta con parámetro /Screen/:nombre
    GoRoute(
      path: "/Screen/:nombre",
      builder: (context, state) {
        final String nombre = state.pathParameters['nombre'] ?? '';
        return NombreScreen(nombre: nombre);
      },
    ),
    // Actividad 13: ShellRoute + rutas con parámetro
    ...act13Routes,

    // UNIT 04
    GoRoute(path: "/u4/act01", builder: (context, state) => const NombreScreen1()),
    GoRoute(path: "/u4/act02", builder: (context, state) => const RiverpodScreen1()),
    GoRoute(path: "/u4/act03", builder: (context, state) => const ApiEndpointScreen()),
    GoRoute(path: "/u4/act05", builder: (context, state) => const ComponentesScreen()),
  ],
);
